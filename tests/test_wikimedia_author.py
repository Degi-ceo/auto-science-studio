from studio.sources.wikimedia import dedupe


def test_dedupe_repeated_author():
    assert dedupe("Unknown author Unknown author") == "Unknown author"
    assert dedupe("ZeWrestler") == "ZeWrestler"
    assert dedupe("Anna Anna Smith") == "Anna Anna Smith"
