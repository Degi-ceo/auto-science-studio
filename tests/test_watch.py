from studio.watch import parse_cuts, parse_ebur128, shot_lengths


def test_parse_cuts_and_shots():
    log = ("[Parsed_showinfo_1 @ 0x1] n:   0 pts:  210 pts_time:7.0 duration:1\n"
           "[Parsed_showinfo_1 @ 0x1] n:   1 pts:  450 pts_time:15.25 duration:1\n")
    cuts = parse_cuts(log)
    assert cuts == [7.0, 15.25]
    assert shot_lengths(cuts, 20.0) == [(0.0, 7.0), (7.0, 15.25), (15.25, 20.0)]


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
