"""The Internet Archive adapter on local fixtures: no request leaves the machine."""
import json
from pathlib import Path

import pytest

from conftest import FIXTURES
from studio import assets, config, domain, storyboard
from studio.sources import archive
from studio.sources.http import FetchError

ITEMS = json.loads((FIXTURES / "archive_items.json").read_text())
SEARCH = json.loads((FIXTURES / "archive_search_stock_exchange.json").read_text())


class Resp:
    def __init__(self, content=b"", ctype="video/mp4", url=""):
        self.content, self.headers, self.url = content, {"content-type": ctype}, url


@pytest.fixture
def ia_net(tmp_path, monkeypatch):
    """The Archive replaced by the fixtures and a counter; the cache in a temporary folder."""
    monkeypatch.setattr(config, "ARCHIVE_CACHE", tmp_path / "archive")
    calls = {"search": [], "metadata": [], "files": []}

    def fake_get_json(url, params=None, **kw):
        if url == archive.SEARCH:
            calls["search"].append(params["q"])
            assert "mediatype:(movies)" in params["q"] and "licenseurl:" in params["q"]
            assert ("collection:(prelinger OR universal_newsreels OR FedFlix)" in params["q"]) != ("ANY" in calls)
            assert params["output"] == "json"
            return SEARCH
        ident = url.rsplit("/", 1)[1]
        calls["metadata"].append(ident)
        return ITEMS.get(ident, {})

    def fake_get(url, **kw):
        calls["files"].append(url)
        ident = url.split("/")[4]
        return Resp(b"\x00\x00\x00\x18ftypmp42", url=f"https://dn720000.ca.archive.org/0/items/{ident}/x.mp4")
    monkeypatch.setattr(archive, "get_json", fake_get_json)
    monkeypatch.setattr(archive, "get", fake_get)
    return calls


# --- licences ---------------------------------------------------------------------------------------------

@pytest.mark.parametrize("url, name", [
    ("http://creativecommons.org/licenses/publicdomain/", "Public Domain"),
    ("https://creativecommons.org/publicdomain/mark/1.0/", "Public Domain"),
    ("http://creativecommons.org/publicdomain/zero/1.0/", "CC0"),
    ("http://creativecommons.org/licenses/by/3.0/us/", "CC BY 3.0"),
    ("https://creativecommons.org/licenses/by/4.0/", "CC BY 4.0"),
])
def test_open_licences_pass_with_a_name_the_policy_knows(url, name):
    assert archive.licence_of(url) == name
    assert config.license_rank(name) in (0, 1)


@pytest.mark.parametrize("url", [
    "https://creativecommons.org/licenses/by-nc/4.0/",
    "https://creativecommons.org/licenses/by-nc-sa/4.0/",
    "https://creativecommons.org/licenses/by-nd/3.0/",
    "https://creativecommons.org/licenses/by-nc-nd/2.0/",
    "https://creativecommons.org/licenses/by-sa/4.0/",
    "",
    None,
    "https://example.org/my-own-licence",
])
def test_non_commercial_no_derivatives_share_alike_and_no_licence_are_refused(url):
    with pytest.raises(FetchError):
        archive.licence_of(url)


def test_share_alike_passes_only_with_the_override():
    assert archive.licence_of("https://creativecommons.org/licenses/by-sa/4.0/", allow_share_alike=True) == "CC BY-SA 4.0"
    with pytest.raises(FetchError, match="non-commercial"):
        archive.licence_of("https://creativecommons.org/licenses/by-nc-sa/4.0/", allow_share_alike=True)


# --- the file ---------------------------------------------------------------------------------------------

def test_the_file_is_720_to_1080_high_mp4_and_never_over_150_mb():
    f = archive.pick_file(ITEMS["cc_by_film"]["files"])
    assert f["name"] == "cc_by_film_1080.mp4"          # not the 2160p file, not the Ogg at 1080
    files = [x for x in ITEMS["cc_by_film"]["files"] if "1080" not in x["name"]]
    assert archive.pick_file(files)["name"] == "cc_by_film_720.mp4"


def test_below_720_the_largest_derivative_is_taken_and_the_mpeg_original_never():
    f = archive.pick_file(ITEMS["WhatMake1952"]["files"])
    assert f["name"] == "WhatMake1952.mp4"             # 480p MP4 over the 304p Ogg; the 321 MB MPEG2 is no option


def test_an_item_whose_files_are_all_too_large_is_refused():
    with pytest.raises(FetchError, match="over 150 MB"):
        archive.pick_file(ITEMS["huge_film"]["files"])


# --- lookup and search ------------------------------------------------------------------------------------

def test_lookup_reads_licence_credit_and_file(ia_net):
    it = archive.lookup("WhatMake1952")
    assert (it.title, it.author, it.date, it.license) == ("What Makes Us Tick", "Sutherland (John) Productions",
                                                          "1952", "Public Domain")
    assert it.download_url == "https://archive.org/download/WhatMake1952/WhatMake1952.mp4"
    assert it.page_url == "https://archive.org/details/WhatMake1952"
    assert it.collections == ("prelinger",) and it.trusted
    assert (it.height, round(it.duration_s)) == (480, 695)
    archive.lookup("WhatMake1952")
    assert ia_net["metadata"] == ["WhatMake1952"]       # the second lookup comes from the cache


@pytest.mark.parametrize("ident, why", [("noncommercial_film", "non-commercial"), ("noderivs_film", "no-derivatives"),
                                        ("sharealike_film", "share-alike"), ("unlicensed_film", "no licence"),
                                        ("huge_film", "over 150 MB"), ("missing_item", "not found"),
                                        ("youtube-ows-SomeProtest-Ab12", "re-upload"),
                                        ("yt-5s.com-review-480p", "re-upload")])
def test_lookup_refuses_items_that_fail_the_checks(ia_net, ident, why):
    with pytest.raises(FetchError, match=why):
        archive.lookup(ident)


def test_search_keeps_only_items_that_pass(ia_net):
    found = archive.search("stock exchange", limit=10)
    assert [i.identifier for i in found] == ["WhatMake1952", "cc_by_film"]
    assert archive.search("stock exchange", limit=10, allow_share_alike=True)[-1].identifier == "sharealike_film"


def test_a_decade_narrows_the_search_and_falls_back_when_nothing_passes(ia_net, monkeypatch):
    q = archive.search_query("stock exchange 1920s")
    assert "year:[1920 TO 1929]" in q and "title:(stock exchange)" in q
    assert "year:" not in archive.search_query("stock exchange 1920s", use_years=False)
    assert "year:[1929 TO 1929]" in archive.search_query("crash 1929")
    archive.search("stock exchange 1920s", limit=2)
    assert len(ia_net["search"]) == 1                   # the decade search found two that pass: no second search
    empty = {"response": {"docs": []}}
    real = archive.get_json
    monkeypatch.setattr(archive, "get_json",
                        lambda url, params=None, **kw: empty if "year:" in (params or {}).get("q", "") else real(url, params))
    assert [i.identifier for i in archive.search("stock exchange 1920s", limit=2)] == ["WhatMake1952", "cc_by_film"]


def test_search_stays_in_the_curated_collections_unless_asked(ia_net):
    assert "collection:(prelinger OR universal_newsreels OR FedFlix)" in archive.search_query("newsreel")
    assert "collection:" not in archive.search_query("newsreel", any_collection=True)
    ia_net["ANY"] = True
    found = archive.search("stock exchange", limit=10, any_collection=True)
    assert [(i.identifier, i.trusted) for i in found] == [("WhatMake1952", True), ("cc_by_film", False)]


def test_only_films_are_searched(ia_net):
    with pytest.raises(FetchError, match="only films"):
        archive.search("stock exchange", media_type="texts")


# --- download ---------------------------------------------------------------------------------------------

def test_download_goes_through_the_cache_and_checks_the_redirect_host(ia_net, tmp_path, monkeypatch):
    url = "https://archive.org/download/WhatMake1952/WhatMake1952.mp4"
    archive.download(url, tmp_path / "a.mp4")
    archive.download(url, tmp_path / "b.mp4")
    assert ia_net["files"] == [url] and (tmp_path / "b.mp4").read_bytes().startswith(b"\x00\x00\x00\x18ftyp")
    with pytest.raises(FetchError, match="not an Internet Archive host"):
        archive.download("https://example.com/film.mp4", tmp_path / "c.mp4")
    monkeypatch.setattr(archive, "get", lambda url, **kw: Resp(b"x", url="https://evil.example.net/x.mp4"))
    with pytest.raises(FetchError, match="not an Internet Archive host"):
        archive.download("https://archive.org/download/other/other.mp4", tmp_path / "d.mp4")
    monkeypatch.setattr(archive, "get", lambda url, **kw: Resp(b"<html>", ctype="text/html",
                                                               url="https://ia800000.us.archive.org/x"))
    with pytest.raises(FetchError, match="did not return a video"):
        archive.download("https://archive.org/download/third/third.mp4", tmp_path / "e.mp4")


# --- the pipeline around it -------------------------------------------------------------------------------

def test_archive_video_is_footage_from_the_archive_provider():
    assert domain.VISUAL_PROVIDER["archive_video"] == "archive"
    assert "archive_video" in storyboard.VIDEO_SOURCES


@pytest.mark.parametrize("name, allowed", [("history", True), ("essay", True), ("science", False)])
def test_archive_films_are_for_history_and_essays_not_science(name, allowed):
    d = domain.load_domain(name)
    cast = [{"id": "film", "kind": "footage", "source": {"type": "archive_video", "target": "WhatMake1952"}}]
    assert (domain.check_visual_sources(cast, d) == []) is allowed


def test_assets_fetch_an_archive_film_as_silent_h264_cut_to_the_segments(ia_net, tmp_path, monkeypatch):
    seen = {}

    def fake_transcode(src, dest, limit_s=None):
        seen["limit"], seen["src"] = limit_s, src.name
        dest.write_bytes(b"mp4")
        return 640, 480, 37000
    monkeypatch.setattr(assets, "transcode_video", fake_transcode)
    ep = tmp_path / "ep"
    (ep / "assets").mkdir(parents=True)
    v = {"type": "archive_video", "target": "WhatMake1952", "segments": [{"start": 30, "end": 36}]}
    rec = assets.fetch_visual(0, v, ep, "cast_film", {}, allowed=frozenset({"PD", "CC0", "CC BY"}))
    assert seen == {"limit": 37, "src": "cast_film_raw.mp4"}
    assert (rec.type, rec.license, rec.duration_ms, rec.path) == ("archive_video", "Public Domain", 37000,
                                                                  "assets/cast_film.mp4")
    assert rec.source_url == "https://archive.org/details/WhatMake1952" and "Internet Archive" in rec.credit
    assert not (ep / "assets" / "cast_film_raw.mp4").exists()
