import json
import re
from pathlib import Path
from src.config import INPUT_DIR, BUILD_DIR, WHISPER_MODEL, WHISPER_DEVICE


def _estimate_word_timings(blocks: list[dict]) -> dict:
    """Fallback estimator (~145 WPM) so Remotion can render silent previews without voiceover.mp3."""
    cursor_ms = 0
    timeline_blocks = []
    all_words = []

    for b in blocks:
        words = re.findall(r"[\w'’-]+", b["narration"])
        block_start = cursor_ms
        for w in words:
            dur = max(220, int(len(w) * 58 + 140))
            all_words.append({"word": w, "start_ms": cursor_ms, "end_ms": cursor_ms + dur})
            cursor_ms += dur + 45
        cursor_ms += 250  # natural breath pause between blocks
        timeline_blocks.append({
            **b,
            "start_ms": block_start,
            "end_ms": cursor_ms,
        })

    return {
        "has_voiceover": False,
        "total_duration_ms": cursor_ms,
        "blocks": timeline_blocks,
        "words": all_words,
    }


def align_audio_with_script(blocks: list[dict], asset_map: dict[int, str], video_format: str) -> Path:
    vo_path = INPUT_DIR / "voiceover.mp3"
    out_timeline = BUILD_DIR / "timeline.json"

    if not vo_path.exists():
        print("[ALIGN] input/voiceover.mp3 not found -> using WPM timing estimator for silent visual preview.")
        data = _estimate_word_timings(blocks)
        for tb in data["blocks"]:
            tb["asset_path"] = asset_map.get(tb["block_id"], "")
        data["format"] = video_format
        out_timeline.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return out_timeline

    print(f"[ALIGN] Running faster-whisper ({WHISPER_MODEL}) on {vo_path.name}...")
    from faster_whisper import WhisperModel
    model = WhisperModel(WHISPER_MODEL, device=WHISPER_DEVICE, compute_type="int8")
    segments, _ = model.transcribe(str(vo_path), word_timestamps=True)

    transcribed_words = []
    for seg in segments:
        if seg.words:
            for w in seg.words:
                transcribed_words.append({
                    "word": w.word.strip(),
                    "start_ms": int(w.start * 1000),
                    "end_ms": int(w.end * 1000),
                })

    if not transcribed_words:
        print("[WARN] No words detected in audio; falling back to estimator.")
        return align_audio_with_script_fallback(blocks, asset_map, video_format, out_timeline)

    # Map script blocks proportionally across aligned word stream
    total_script_words = sum(len(b["narration"].split()) for b in blocks)
    total_audio_words = len(transcribed_words)
    word_idx = 0
    timeline_blocks = []

    for i, b in enumerate(blocks):
        b_word_count = len(b["narration"].split())
        mapped_count = max(1, round((b_word_count / max(1, total_script_words)) * total_audio_words))
        start_w = transcribed_words[min(word_idx, total_audio_words - 1)]
        end_idx = min(word_idx + mapped_count - 1, total_audio_words - 1)
        if i == len(blocks) - 1:
            end_idx = total_audio_words - 1
        end_w = transcribed_words[end_idx]

        timeline_blocks.append({
            **b,
            "asset_path": asset_map.get(b["block_id"], ""),
            "start_ms": 0 if i == 0 else start_w["start_ms"],
            "end_ms": end_w["end_ms"] + 200,
        })
        word_idx = min(end_idx + 1, total_audio_words - 1)

    total_ms = timeline_blocks[-1]["end_ms"]
    payload = {
        "format": video_format,
        "has_voiceover": True,
        "total_duration_ms": total_ms,
        "blocks": timeline_blocks,
        "words": transcribed_words,
    }
    out_timeline.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"[OK] Aligned {len(timeline_blocks)} blocks ({total_ms / 1000:.1f}s) -> {out_timeline}")
    return out_timeline


def align_audio_with_script_fallback(blocks, asset_map, video_format, out_timeline):
    data = _estimate_word_timings(blocks)
    for tb in data["blocks"]:
        tb["asset_path"] = asset_map.get(tb["block_id"], "")
    data["format"] = video_format
    out_timeline.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return out_timeline
