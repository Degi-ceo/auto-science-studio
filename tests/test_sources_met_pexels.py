"""The Met and Pexels adapters (PR 3) on local fixtures: no request leaves the machine."""
import io
import json

import pytest
from PIL import Image

from conftest import FIXTURES
from studio import config
from studio.sources import met, pexels
from studio.sources.http import FetchError

MET_OBJECTS = json.loads((FIXTURES / "met_objects_tulip.json").read_text())


def _jpeg(w: int, h: int) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (w, h), "white").save(buf, "JPEG")
    return buf.getvalue()


class Resp:
    def __init__(self, content=b"", ctype="image/jpeg"):
        self.content, self.headers = content, {"content-type": ctype}


@pytest.fixture
def met_net(tmp_path, monkeypatch):
    """The Met API replaced by the fixtures and a counter; the cache in a temporary folder."""
    monkeypatch.setattr(config, "MET_CACHE", tmp_path / "met")
    calls = {"api": [], "files": [], "ranges": []}
    sizes = {"DT1567.jpg": (5000, 3800), "DP800.jpg": (1800, 2400)}

    def fake_get_json(url, params=None, **kw):
        calls["api"].append(url)
        if url.endswith("/search"):
            assert url == met.SEARCH and "/v1.1/" in url      # v1/search answers 410 since 2026-10-01
            assert params["hasImages"] == "true" and params["isPublicDomain"] == "true"
            assert params["offset"] == 0 and params["limit"] > 0
            return json.loads((FIXTURES / "met_search_tulip.json").read_text())
        oid = url.rsplit("/", 1)[1]
        return MET_OBJECTS.get(oid, {"message": "ObjectID not found"})

    def fake_get(url, headers=None, **kw):
        name = url.rsplit("/", 1)[1]
        if headers and "Range" in headers:
            calls["ranges"].append(url)
            return Resp(_jpeg(*sizes[name]))
        calls["files"].append(url)
        return Resp(_jpeg(*sizes.get(name, (40, 30))))
    monkeypatch.setattr(met, "get_json", fake_get_json)
    monkeypatch.setattr(met, "get", fake_get)
    return calls


def test_met_search_keeps_public_domain_objects_with_an_image(met_net):
    found = met.search("tulip", limit=10)
    assert [o.object_id for o in found] == [436121, 437056]       # 500001 not PD, 500002 has no image
    assert all(o.license == "CC0" for o in found)
    assert found[1].author == met.UNKNOWN_ARTIST


def test_met_object_parsing_rejects_what_is_not_open_access():
    with pytest.raises(FetchError, match="not public domain"):
        met.parse_object(MET_OBJECTS["500001"])
    with pytest.raises(FetchError, match="no primary image"):
        met.parse_object(MET_OBJECTS["500002"])
    with pytest.raises(FetchError, match="not public domain"):
        met.parse_object({**MET_OBJECTS["436121"], "isPublicDomain": "true"})   # only a JSON true counts


def test_met_lookup_takes_the_original_image(met_net):
    big = met.lookup(436121)
    assert big.image_url.endswith("/original/DT1567.jpg")           # never primaryImageSmall (~500 px)
    assert (big.title, big.author, big.date) == ("Still Life with Tulips", "A. Painter", "ca. 1640")
    assert big.page_url.endswith("/436121") and big.license == "CC0"
    assert not met_net["ranges"]


def test_met_download_scales_the_original_to_2400px_and_caches_the_result(met_net, tmp_path):
    from PIL import Image
    met.download(met.lookup(436121).image_url, tmp_path / "big.jpg")        # 5000 x 3800
    assert Image.open(tmp_path / "big.jpg").size == (2400, 1824)
    met.download(met.lookup(437056).image_url, tmp_path / "small.jpg")      # 1800 x 2400: as it is
    assert Image.open(tmp_path / "small.jpg").size == (1800, 2400)
    cached = list((config.MET_CACHE / "files").rglob("*.jpg"))
    assert len(cached) == 2 and max(max(Image.open(c).size) for c in cached) == 2400


def test_met_replies_sizes_and_files_come_from_the_disk_cache(met_net, tmp_path):
    met.lookup(436121)
    met.lookup(436121)
    assert len(met_net["api"]) == 1
    url = met.lookup(436121).image_url
    met.download(url, tmp_path / "a.jpg")
    met.download(url, tmp_path / "b.jpg")
    assert len(met_net["files"]) == 1 and (tmp_path / "b.jpg").read_bytes() == (tmp_path / "a.jpg").read_bytes()
    assert list((config.MET_CACHE / "objects").rglob("*.json"))


def test_met_unknown_object_is_an_error_and_not_cached(met_net):
    with pytest.raises(FetchError, match="not found"):
        met.lookup(999)
    with pytest.raises(FetchError):
        met.lookup(999)
    assert len(met_net["api"]) == 2


def test_met_downloads_only_from_met_hosts(met_net, tmp_path):
    with pytest.raises(FetchError, match="not a Met host"):
        met.download("https://example.org/x.jpg", tmp_path / "x.jpg")


# --- Pexels ---------------------------------------------------------------------------------------------

@pytest.fixture
def pexels_net(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "PEXELS_CACHE", tmp_path / "pexels")
    monkeypatch.setenv("PEXELS_API_KEY", "test-key-not-real")
    calls = {"api": [], "files": [], "auth": []}

    def fake_get_json(url, params=None, headers=None, **kw):
        calls["api"].append((url, params))
        calls["auth"].append(headers)
        name = "pexels_videos_tulips.json" if "/videos/" in url else "pexels_photos_tulips.json"
        return json.loads((FIXTURES / name).read_text())

    def fake_get(url, **kw):
        calls["files"].append(url)
        return Resp(b"\x00\x00mp4" if url.endswith(".mp4") else _jpeg(30, 40),
                    "video/mp4" if url.endswith(".mp4") else "image/jpeg")
    monkeypatch.setattr(pexels, "get_json", fake_get_json)
    monkeypatch.setattr(pexels, "get", fake_get)
    return calls


def test_pexels_needs_a_key(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "PEXELS_CACHE", tmp_path / "pexels")
    monkeypatch.delenv("PEXELS_API_KEY", raising=False)
    with pytest.raises(pexels.MissingKey, match=r"PEXELS_API_KEY.*\.env"):
        pexels.search_photos("tulips", "portrait")


def test_pexels_photo_search_parses_and_sends_the_key_in_a_header(pexels_net):
    found = pexels.search_photos("tulips", "portrait", limit=5)
    assert [p.item_id for p in found] == [1001]                       # 1002 has no original file
    p = found[0]
    assert (p.author, p.license, p.width, p.height) == ("Jan Example", "Pexels License", 3000, 4500)
    assert p.download_url.startswith("https://images.pexels.com/")
    assert pexels_net["auth"] == [{"Authorization": "test-key-not-real"}]
    assert pexels_net["api"][0][1]["orientation"] == "portrait"
    assert "test-key-not-real" not in json.dumps(pexels_net["api"])     # never in the URL or the params


def test_pexels_video_takes_the_hd_mp4_closest_to_the_frame(pexels_net):
    found = pexels.search_videos("tulips", "portrait")
    assert [v.item_id for v in found] == [2001]                        # 2002 has no HD file
    assert found[0].download_url.endswith("/hd1080.mp4") and (found[0].width, found[0].height) == (1080, 1920)
    files = json.loads((FIXTURES / "pexels_videos_tulips.json").read_text())["videos"][0]["video_files"]
    assert pexels.pick_video_file(files, (1920, 1080))["link"].endswith("/hd1080.mp4")
    assert pexels.pick_video_file(files, (720, 1280))["link"].endswith("/hd720.mp4")
    with pytest.raises(FetchError, match="no HD MP4"):
        pexels.pick_video_file([f for f in files if f["quality"] != "hd"], (1080, 1920))


def test_pexels_replies_and_files_are_cached(pexels_net, tmp_path):
    pexels.search_photos("tulips", "portrait")
    pexels.search_photos("tulips", "portrait")
    assert len(pexels_net["api"]) == 1
    item = pexels.search_photos("tulips", "portrait")[0]
    pexels.download(item, tmp_path / "a.jpg")
    pexels.download(item, tmp_path / "b.jpg")
    assert len(pexels_net["files"]) == 1
    keys = [p.read_text() for p in (config.PEXELS_CACHE / "api").rglob("*.json")]
    assert keys and not any("test-key-not-real" in k for k in keys)


def test_pexels_cache_is_no_way_around_a_missing_key(pexels_net, monkeypatch):
    pexels.search_photos("tulips", "portrait")
    monkeypatch.delenv("PEXELS_API_KEY")
    with pytest.raises(pexels.MissingKey):
        pexels.search_photos("tulips", "portrait")


def test_pexels_bad_orientation(pexels_net):
    with pytest.raises(FetchError, match="orientation"):
        pexels.search_photos("tulips", "vertical")


def test_pexels_licence_is_its_own_class():
    assert config.license_rank("Pexels License") == config.PEXELS_RANK
    assert config.license_class("Pexels License") == "Pexels"
    assert config.license_class("CC0") == "CC0"


def test_dotenv_fills_only_what_is_not_set(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text("# comment\nSTUDIO_T1=one\nSTUDIO_T2='two'\nSTUDIO_T3=three\n")
    monkeypatch.setenv("STUDIO_T3", "already")
    monkeypatch.delenv("STUDIO_T1", raising=False)
    monkeypatch.delenv("STUDIO_T2", raising=False)
    config.load_dotenv(env)
    import os
    assert (os.environ["STUDIO_T1"], os.environ["STUDIO_T2"], os.environ["STUDIO_T3"]) == ("one", "two", "already")
    monkeypatch.delenv("STUDIO_T1")
    monkeypatch.delenv("STUDIO_T2")


# --- through the asset pipeline -------------------------------------------------------------------------

from studio import assets  # noqa: E402

ESSAY = frozenset({"PD", "CC0", "CC BY", "Pexels"})


def test_a_met_object_becomes_a_cc0_print(met_net, tmp_path):
    cast = [{"id": "still", "kind": "print", "caption": "Still life",
             "source": {"type": "met_object", "target": "436121"}}]
    rec = assets.fetch_cast(cast, tmp_path, allowed=frozenset({"PD", "CC0", "CC BY"}))["still"]
    assert (rec.type, rec.license, rec.author) == ("met_object", "CC0", "A. Painter")
    assert "The Met" in rec.credit and rec.source_url.endswith("/436121")
    assert (tmp_path / rec.path).exists() and not list((tmp_path / "assets").glob("*_raw*"))


def test_a_missing_pexels_key_stops_the_fetch_before_any_download(tmp_path, monkeypatch):
    monkeypatch.delenv("PEXELS_API_KEY", raising=False)
    seen = []
    monkeypatch.setattr(assets, "fetch_visual", lambda *a, **k: seen.append(a))
    cast = [{"id": "a", "kind": "print", "caption": "x", "source": {"type": "commons_photo", "target": "File:A.jpg"}},
            {"id": "b", "kind": "print", "caption": "y", "source": {"type": "pexels_photo", "target": "1001"}}]
    with pytest.raises(assets.AssetError, match=r"PEXELS_API_KEY.*\.env"):
        assets.fetch_cast(cast, tmp_path, allowed=ESSAY)
    assert seen == []


def test_a_pexels_photo_needs_a_domain_that_takes_the_pexels_licence(pexels_net, tmp_path, monkeypatch):
    monkeypatch.setattr(pexels, "_api", lambda path, params=None: json.loads(
        (FIXTURES / "pexels_photos_tulips.json").read_text())["photos"][0])
    cast = [{"id": "p", "kind": "print", "caption": "Tulips", "source": {"type": "pexels_photo", "target": "1001"}}]
    rec = assets.fetch_cast(cast, tmp_path, allowed=ESSAY)["p"]
    assert (rec.type, rec.license, rec.author) == ("pexels_photo", "Pexels License", "Jan Example")
    with pytest.raises(assets.AssetError, match=r"Pexels License.*not allowed in this domain"):
        assets.fetch_cast(cast, tmp_path, allowed=frozenset({"PD", "CC0", "CC BY"}))   # cached, still checked


def test_a_pexels_video_is_chosen_for_the_frame_and_transcoded(pexels_net, tmp_path, monkeypatch):
    monkeypatch.setattr(pexels, "_api", lambda path, params=None: json.loads(
        (FIXTURES / "pexels_videos_tulips.json").read_text())["videos"][0])
    done = []

    def fake_transcode(src, dest):
        done.append(src.read_bytes())
        dest.write_bytes(b"h264")
        return 1080, 1920, 12000
    monkeypatch.setattr(assets, "transcode_video", fake_transcode)
    cast = [{"id": "v", "kind": "footage", "caption": "Tulip field", "segments": [{"start": 1, "end": 4, "at": "1:x"}],
             "source": {"type": "pexels_video", "target": "2001"}}]
    rec = assets.fetch_cast(cast, tmp_path, allowed=ESSAY, fmt="short_9x16")["v"]
    assert pexels_net["files"] == ["https://videos.pexels.com/video-files/2001/hd1080.mp4"]
    assert (rec.width, rec.height, rec.duration_ms, rec.path) == (1080, 1920, 12000, "assets/cast_v.mp4")
    meta = json.loads((tmp_path / "assets" / "_meta.json").read_text())
    assert any(k.endswith("|1080x1920") for k in meta)


def test_without_a_domain_the_pexels_licence_is_refused():
    rec = assets.AssetRecord(0, "pexels_photo", "1001", "assets/x.jpg", 1, 1, "A", "Pexels License", "", "", "")
    with pytest.raises(FetchError, match="not CC0"):
        assets.check_license(rec, False, None)


def test_find_assets_lists_met_and_pexels_with_a_source_to_paste(met_net, pexels_net, monkeypatch, capsys):
    from studio import find_assets
    monkeypatch.setattr("sys.argv", ["find_assets", "tulip", "--source", "met", "--n", "2"])
    find_assets.main()
    out = capsys.readouterr().out
    assert '"type": "met_object", "target": "436121"' in out and "CC0" in out
    monkeypatch.setattr("sys.argv", ["find_assets", "tulips", "--source", "pexels", "--video"])
    find_assets.main()
    out = capsys.readouterr().out
    assert '"type": "pexels_video", "target": "2001"' in out and "1080x1920" in out
    monkeypatch.delenv("PEXELS_API_KEY")
    monkeypatch.setattr("sys.argv", ["find_assets", "tulips", "--source", "pexels"])
    with pytest.raises(SystemExit, match="PEXELS_API_KEY"):
        find_assets.main()
