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


def align(script: dict, wav: Path) -> tuple[list[Word], float]:
    words = script_words(script)
    coverage = align_words(words, transcript_cached(wav, script["meta"]["language"]))
    if coverage < config.MIN_ALIGN_COVERAGE:
        holes = "\n  ".join(worst_gaps(words))
        raise AlignError(
            f"only {coverage:.0%} of the script matches the recording "
            f"(need {config.MIN_ALIGN_COVERAGE:.0%}). Largest unmatched parts:\n  {holes}")
    return words, coverage
