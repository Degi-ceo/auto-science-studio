import pytest

from studio import watch
from studio.watch import cuts_from_scores, parse_ebur128, parse_scores, shot_lengths


def test_parse_scores_and_shots():
    log = ("[Parsed_metadata_1 @ 0x1] frame:0    pts:0       pts_time:0\n"
           "[Parsed_metadata_1 @ 0x1] lavfi.scene_score=0.000000\n"
           "[Parsed_metadata_1 @ 0x1] frame:1    pts:210     pts_time:7.0\n"
           "[Parsed_metadata_1 @ 0x1] lavfi.scene_score=0.512000\n")
    assert parse_scores(log) == [(0.0, 0.0), (7.0, 0.512)]
    cuts = [7.0, 15.25]
    assert shot_lengths(cuts, 20.0) == [(0.0, 7.0), (7.0, 15.25), (15.25, 20.0)]


def test_a_lone_spike_between_similar_grey_shots_is_a_cut():
    # hindenburg_1937: mast -> Empire State scored 0.252, the frames around it 0.03 and 0.055
    assert cuts_from_scores([(1.0, 0.03), (1.04, 0.252), (1.08, 0.055)]) == [1.04]
    assert cuts_from_scores([(1.0, 0.03), (1.04, 0.62), (1.08, 0.2)]) == [1.04]      # a hard cut always counts


def test_a_pan_or_flicker_raising_several_frames_is_not_a_cut():
    assert cuts_from_scores([(1.0, 0.12), (1.04, 0.25), (1.08, 0.11)]) == []
    assert cuts_from_scores([(1.0, 0.02), (1.04, 0.15), (1.08, 0.02)]) == []         # under the spike level


def test_parse_ebur128_summary():
    log = ("[Parsed_ebur128_0 @ 0x1] t: 1 M: -20 S: -20 I: -30.0 LUFS\n"
           "[Parsed_ebur128_0 @ 0x1] Summary:\n\n  Integrated loudness:\n    I:         -15.3 LUFS\n"
           "    Threshold: -25.6 LUFS\n\n  True peak:\n    Peak:       -0.4 dBFS\n")
    assert parse_ebur128(log) == (-15.3, -0.4)
    assert parse_ebur128("no summary") == (None, None)


def test_parse_gaps_handles_silence_running_to_the_end():
    from studio.watch import parse_gaps
    log = ("[blackdetect @ 0x1] black_start:3.2 black_end:4.1 black_duration:0.9\\n"
           "[silencedetect @ 0x2] silence_start: 1.5\\n[silencedetect @ 0x2] silence_end: 4.0 | silence_duration: 2.5\\n"
           "[silencedetect @ 0x2] silence_start: 20.25\\n")
    black, silent = parse_gaps(log, 24.0)
    assert black == [(3.2, 4.1)]
    assert silent == [(1.5, 4.0), (20.25, 24.0)]


def _marker_video(path, rate):
    """Every frame is a flat grey whose level encodes its frame number (mod 30), losslessly."""
    import subprocess
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                    f"color=c=black:s=320x320:r={rate}:d=4,format=gray,geq=lum='16+7*mod(N\\,30)'",
                    "-c:v", "ffv1", str(path)], check=True)


def _frame_numbers(files):
    from PIL import Image
    return [round((Image.open(f).convert("L").getpixel((150, 150)) - 16) / 7) for f in files]


@pytest.mark.parametrize("rate,expected", [
    ("30", [0, 15, 0, 15, 0, 15, 0, 15]),        # 0.0, 0.5, 1.0 ... s at 30 fps: frames 0, 15, 30, 45 ...
    ("25", [0, 13, 25, 8, 20, 3, 15, 28]),       # first frame at or after each half second (mod 30)
])
def test_each_tile_shows_the_frame_of_its_printed_time(tmp_path, rate, expected):
    video = tmp_path / "markers.mkv"
    _marker_video(video, rate)
    files = watch._frames(video, 2.0, tmp_path)
    assert _frame_numbers(files) == expected


def _quiet_draft(folder, normalized):
    import json
    import subprocess
    video = folder / "final_short_9x16_draft.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x568:r=30:d=4",
                    "-f", "lavfi", "-i", "anoisesrc=c=pink:a=0.002:d=4", "-shortest",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(video)], check=True)
    video.with_suffix(".json").write_text(json.dumps({"normalized": normalized}), encoding="utf-8")
    return video


def test_a_silent_draft_is_not_failed_for_its_loudness(tmp_path):
    report, failures = watch.watch(_quiet_draft(tmp_path, normalized=False))
    assert not [f for f in failures if "loudness" in f or "silence" in f]
    assert "loudness and silence checks skipped" in report.read_text()


def test_a_normalized_film_is_still_held_to_the_loudness_target(tmp_path):
    _, failures = watch.watch(_quiet_draft(tmp_path, normalized=True))
    assert any("loudness" in f for f in failures)
