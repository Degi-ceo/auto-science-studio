"""Map the script's words onto the recorded voice (PLAN.md 4.3).

`align_words` is pure: it takes transcript words with times and returns a time for
every script word. `transcribe` is the only part that needs the speech model.
"""
import re
import hashlib
import json
from dataclasses import dataclass
from difflib import SequenceMatcher
import subprocess
from pathlib import Path

import numpy as np

from studio import config


class AlignError(Exception):
    pass


@dataclass
class Word:
    text: str       # as written in the script, with punctuation
    block_id: int
    start_ms: int = -1
    end_ms: int = -1
    matched: bool = False


def norm(token: str) -> str:
    return re.sub(r"[^a-z0-9]", "", token.lower().replace("’", "'"))


def script_words(script: dict) -> list[Word]:
    """Script narration as display words. Bare punctuation joins the previous word."""
    words: list[Word] = []
    for b in script["blocks"]:
        first_in_block = True
        for tok in b["narration"].replace("—", " — ").split():
            if not norm(tok):
                if not first_in_block:
                    words[-1].text += tok if tok != "—" else " —"
                continue
            words.append(Word(tok, b["id"]))
            first_in_block = False
    return words


def align_words(words: list[Word], spoken: list[dict]) -> float:
    """Fill start/end of every script word from transcript words. Returns coverage 0..1."""
    if not spoken:
        raise AlignError("the transcript is empty")
    a = [norm(w.text) for w in words]
    b = [norm(s["word"]) for s in spoken]
    sm = SequenceMatcher(None, a, b, autojunk=False)
    matched = 0
    gaps: list[tuple[int, int, int, int]] = []  # script i1,i2 / spoken j1,j2
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                s = spoken[j1 + k]
                w = words[i1 + k]
                w.start_ms, w.end_ms, w.matched = int(s["start"] * 1000), int(s["end"] * 1000), True
            matched += i2 - i1
        elif tag in ("replace", "delete"):
            gaps.append((i1, i2, j1, j2))

    total_end = int(spoken[-1]["end"] * 1000)
    for i1, i2, j1, j2 in gaps:
        # Time window: the spoken words that replaced these, else the hole between neighbours.
        if j2 > j1:
            lo, hi = int(spoken[j1]["start"] * 1000), int(spoken[j2 - 1]["end"] * 1000)
        else:
            lo = words[i1 - 1].end_ms if i1 > 0 else 0
            hi = words[i2].start_ms if i2 < len(words) and words[i2].matched else lo
            if i2 >= len(words):
                hi = max(lo, total_end)
        lo = max(lo, words[i1 - 1].end_ms if i1 > 0 else 0) if j2 <= j1 else lo
        hi = max(hi, lo)
        weights = [max(len(norm(words[k].text)), 1) for k in range(i1, i2)]
        span, acc = hi - lo, 0
        for k, wgt in zip(range(i1, i2), weights):
            words[k].start_ms = lo + span * acc // sum(weights)
            acc += wgt
            words[k].end_ms = lo + span * acc // sum(weights)

    # Times must never run backwards.
    prev = 0
    for w in words:
        w.start_ms = max(w.start_ms, prev)
        w.end_ms = max(w.end_ms, w.start_ms)
        prev = w.start_ms
    return matched / len(words)


def worst_gaps(words: list[Word], n: int = 3) -> list[str]:
    runs, cur = [], []
    for w in words:
        if w.matched:
            if cur:
                runs.append(cur)
            cur = []
        else:
            cur.append(w)
    if cur:
        runs.append(cur)
    runs.sort(key=len, reverse=True)
    return [f"block {r[0].block_id}: \"{' '.join(w.text for w in r)[:80]}\"" for r in runs[:n]]


def estimate_words(words: list[Word]) -> int:
    """Timing without a recording, about EST_WPM words per minute. Returns total duration."""
    per_char = 60000 / config.EST_WPM / 5.5
    t, block = 0, words[0].block_id if words else 0
    for w in words:
        if w.block_id != block:
            t += config.EST_BLOCK_PAUSE_MS
            block = w.block_id
        dur = int(max(160, len(norm(w.text)) * per_char))
        w.start_ms, w.end_ms = t, t + dur
        t += dur + 40
        if w.text[-1] in ".?!":
            t += 180
        elif w.text[-1] in ",;:—":
            t += 90
    return t + 400


def transcribe(wav: Path, language: str) -> list[dict]:
    from faster_whisper import WhisperModel

    model = WhisperModel(config.WHISPER_MODEL, device="cpu", compute_type="int8")
    # Decode with ffmpeg ourselves: faster-whisper's PyAV decoder breaks across av versions.
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(wav), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
        check=True, capture_output=True).stdout
    samples = np.frombuffer(raw, dtype=np.float32)
    segments, _ = model.transcribe(samples, word_timestamps=True, language=language,
                                   condition_on_previous_text=False)
    out = []
    for seg in segments:
        for w in seg.words or []:
            if norm(w.word):
                out.append({"word": w.word.strip(), "start": w.start, "end": w.end})
    return out


def transcript_cached(wav: Path, language: str) -> list[dict]:
    """Whisper's words for this exact recording. The transcript depends only on the audio, the model and the
    language, so it is kept next to the recording and reused; script edits are matched against it again."""
    digest = hashlib.sha256(wav.read_bytes()).hexdigest()
    key = f"{digest}|{config.WHISPER_MODEL}|{language}"
    cache = wav.with_name(wav.stem + "_transcript.json")
    if cache.exists():
        data = json.loads(cache.read_text(encoding="utf-8"))
        if data.get("key") == key:
            return data["words"]
    spoken = transcribe(wav, language)
    cache.write_text(json.dumps({"key": key, "words": spoken}, ensure_ascii=False), encoding="utf-8")
    return spoken


SILENCE_RMS = 0.01        # about -40 dBFS on the normalised voice
SILENCE_MIN_MS = 250
SNAP_WINDOW_MS = 1000
SENTENCE_END = (".", "?", "!", ",", ";", ":", "—")


def silences(wav: Path, frame_ms: int = 10) -> list[tuple[int, int]]:
    """Pauses in a recording: (start, end) in ms of every stretch quieter than SILENCE_RMS for SILENCE_MIN_MS."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         check=True, capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    n = 16 * frame_ms
    frames = x[: len(x) // n * n].reshape(-1, n)
    quiet = np.sqrt((frames ** 2).mean(axis=1)) < SILENCE_RMS
    out, start = [], None
    for i, q in enumerate(np.append(quiet, False)):
        if q and start is None:
            start = i
        elif not q and start is not None:
            if (i - start) * frame_ms >= SILENCE_MIN_MS:
                out.append((start * frame_ms, i * frame_ms))
            start = None
    return out


def snap_to_pauses(words: list[Word], pauses: list[tuple[int, int]]) -> int:
    """Whisper sometimes starts the word after a pause inside the pause, or before it. A word that follows
    the end of a sentence or clause starts where a pause ends, when one ends within SNAP_WINDOW_MS of
    Whisper's time; the nearest word-pause pairs are taken first, each word and pause once. Returns how many words moved."""
    candidates = []  # (distance, word index, pause end)
    for i in range(1, len(words)):
        prev, w = words[i - 1], words[i]
        if not prev.text.rstrip("\"'”’)").endswith(SENTENCE_END):
            continue
        for a, b in pauses:
            d = abs(b - w.start_ms)
            if a >= prev.start_ms and d <= SNAP_WINDOW_MS and (i + 1 >= len(words) or b < words[i + 1].end_ms):
                candidates.append((d, i, b))
    chosen: dict[int, int] = {}  # word index -> pause end; nearest pairs first, each used once
    used: set[int] = set()
    for d, i, b in sorted(candidates):
        if i not in chosen and b not in used:
            chosen[i] = b
            used.add(b)
    moved = 0
    for i, b in chosen.items():
        w = words[i]
        if b != w.start_ms:
            length = max(w.end_ms - w.start_ms, 80)
            w.start_ms, w.end_ms = b, max(w.end_ms, b + min(length, 400))
            moved += 1
    prev = 0
    for w in words:  # times never run backwards
        w.start_ms = max(w.start_ms, prev)
        w.end_ms = max(w.end_ms, w.start_ms)
        prev = w.start_ms
    return moved


def align(script: dict, wav: Path) -> tuple[list[Word], float]:
    words = script_words(script)
    coverage = align_words(words, transcript_cached(wav, script["meta"]["language"]))
    snap_to_pauses(words, silences(wav))
    if coverage < config.MIN_ALIGN_COVERAGE:
        holes = "\n  ".join(worst_gaps(words))
        raise AlignError(
            f"only {coverage:.0%} of the script matches the recording "
            f"(need {config.MIN_ALIGN_COVERAGE:.0%}). Largest unmatched parts:\n  {holes}")
    return words, coverage
