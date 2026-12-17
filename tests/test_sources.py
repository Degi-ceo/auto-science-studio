import json

import pytest

from conftest import FIXTURES
from studio import config
from studio.assets import credit_line
from studio.sources import europepmc, wikimedia
from studio.sources.http import FetchError


def pages():
    data = json.loads((FIXTURES / "commons_search_ambystoma.json").read_text())
    return list(data["query"]["pages"].values())


def test_parse_commons_page_strips_html():
    by_title = {p["title"]: wikimedia.parse_page(p) for p in pages()}
    f = by_title["File:Ambystoma mexicanum 1.jpg"]
    assert f.author == "Stan Shebs"
    assert f.license == "CC BY-SA 3.0" and f.license_rank == 2
    assert "<" not in f.author and f.download_url.startswith("https://")


def test_missing_file_raises():
    with pytest.raises(FetchError):
        wikimedia.parse_page({"title": "File:Nope.jpg", "missing": ""})


@pytest.mark.parametrize("name,rank", [
    ("CC0", 0), ("Public domain", 0), ("CC BY 4.0", 1), ("CC BY 2.0", 1), ("CC BY-SA 3.0", 2),
    ("CC BY-SA 2.5 nl", 2), ("CC BY-NC 2.0", None), ("CC BY-ND 4.0", None), ("GFDL", None), ("", None),
])
def test_license_policy(name, rank):
    assert config.license_rank(name) == rank


def test_unusable_file_is_rejected():
    f = wikimedia.parse_page(pages()[0])
    f.license, f.license_rank = "CC BY-NC 2.0", None
    with pytest.raises(FetchError):
        wikimedia.check_usable(f)


def test_credit_line_is_shortened():
    line = credit_line("A very long author name from somewhere far away, Norway, Europe", "CC BY-SA 2.0")
    assert len(line) <= 62 and line.endswith("/ CC BY-SA 2.0")


def test_europepmc_fulltext_to_text():
    text = europepmc.xml_to_text((FIXTURES / "europepmc_PMC12875611_fulltext.xml").read_text())
    assert "<" not in text and "axolotl" in text.lower()


def test_europepmc_rejects_closed_licence():
    with pytest.raises(FetchError):
        europepmc.parse_article({"pmcid": "PMC1", "license": "cc by-nc", "title": "x"})
    art = europepmc.parse_article({"pmcid": "PMC1", "license": "cc by", "title": "<i>X</i> y",
                                   "authorString": "Doe J, Roe R.", "journalTitle": "J", "pubYear": "2020"})
    assert art.title == "X y" and art.short_citation == "Doe J et al., J (2020)"


# --- thumbnails, disk cache, contact (PR 1) ---------------------------------------------------------

def _page(width, title="File:X.jpg"):
    meta = {"LicenseShortName": {"value": "CC0"}, "Artist": {"value": "A. Painter"}}
    info = {"width": width, "height": width // 2, "url": f"https://upload.wikimedia.org/o/{width}.jpg",
            "descriptionurl": "https://commons.wikimedia.org/wiki/" + title, "extmetadata": meta}
    if width > config.THUMB_WIDTH:
        info.update(thumburl=f"https://upload.wikimedia.org/thumb/{width}/1920px.jpg",
                    thumbwidth=1920, thumbheight=960)
    return {"title": title, "imageinfo": [info]}


@pytest.mark.parametrize("width,thumb", [(5000, True), (2401, True), (2400, False), (2200, False), (1500, False)])
def test_thumbnail_only_above_2400(width, thumb):
    f = wikimedia.parse_page(_page(width))
    assert ("/thumb/" in f.download_url) is thumb
    assert f.width == (1920 if thumb else width)


@pytest.fixture
def commons(tmp_path, monkeypatch):
    """Wikimedia with the network replaced by a counter; the cache in a temporary folder."""
    monkeypatch.setattr(config, "WIKIMEDIA_CACHE", tmp_path / "wikimedia")
    monkeypatch.setattr(config, "CONTACT", "ops@example.org")
    calls = {"api": [], "files": []}

    def fake_get_json(url, params=None, **kw):
        calls["api"].append(params)
        return {"query": {"pages": {"1": _page(5000, params.get("titles", "File:X.jpg"))}}}

    class Resp:
        headers = {"content-type": "image/jpeg"}
        content = b"\xff\xd8jpeg"

    def fake_get(url, **kw):
        calls["files"].append(url)
        return Resp()
    monkeypatch.setattr(wikimedia, "get_json", fake_get_json)
    monkeypatch.setattr(wikimedia, "get", fake_get)
    return calls


def test_query_asks_for_a_standard_1920px_thumbnail(commons):
    wikimedia.lookup("File:X.jpg")
    assert commons["api"][0]["iiurlwidth"] == 1920


def test_lookup_and_search_are_served_from_the_disk_cache(commons):
    a = wikimedia.lookup("File:X.jpg")
    b = wikimedia.lookup("File:X.jpg")
    assert a == b and len(commons["api"]) == 1
    wikimedia.search("axolotl")
    wikimedia.search("axolotl")
    assert len(commons["api"]) == 2
    assert list((config.WIKIMEDIA_CACHE / "api").rglob("*.json"))


def test_download_is_served_from_the_disk_cache(commons, tmp_path):
    f = wikimedia.lookup("File:X.jpg")
    wikimedia.download(f, tmp_path / "a.jpg")
    wikimedia.download(f, tmp_path / "b.jpg")
    assert len(commons["files"]) == 1
    assert (tmp_path / "b.jpg").read_bytes() == b"\xff\xd8jpeg"


def test_missing_file_reply_is_not_cached(commons, monkeypatch):
    monkeypatch.setattr(wikimedia, "get_json",
                        lambda url, params=None, **kw: {"query": {"pages": {"-1": {"title": "File:N.jpg", "missing": ""}}}})
    with pytest.raises(FetchError):
        wikimedia.lookup("File:N.jpg")
    assert not (config.WIKIMEDIA_CACHE / "api").exists()


def test_no_contact_no_live_request_but_cache_still_works(commons, monkeypatch):
    wikimedia.lookup("File:X.jpg")
    monkeypatch.setattr(config, "CONTACT", "")
    assert wikimedia.lookup("File:X.jpg").title == "File:X.jpg"         # cache hit
    with pytest.raises(FetchError, match="STUDIO_CONTACT"):
        wikimedia.lookup("File:Other.jpg")
    assert len(commons["api"]) == 1


def test_a_small_original_is_fetched_as_the_largest_standard_thumbnail_below_it(tmp_path, monkeypatch):
    """upload.wikimedia.org answers originals with 429 for this cloud: a 2036 px original comes as the 1920 px
    standard thumbnail (removed by mistake in PR 1, restored)."""
    monkeypatch.setattr(config, "WIKIMEDIA_CACHE", tmp_path / "wikimedia")
    monkeypatch.setattr(config, "CONTACT", "ops@example.org")
    asked = []

    def fake_get_json(url, params=None, **kw):
        asked.append(params["iiurlwidth"])
        page = _page(2036)
        info = page["imageinfo"][0]
        if params["iiurlwidth"] < 2036 and params["iiurlwidth"] != 2000:
            w = params["iiurlwidth"]
            info.update(thumburl=f"https://upload.wikimedia.org/thumb/x/{w}px-X.jpg", thumbwidth=w,
                        thumbheight=w // 2)
        else:   # the API hands back the original itself
            info.update(thumburl=info["url"], thumbwidth=2036, thumbheight=1018)
        return {"query": {"pages": {"1": page}}}
    monkeypatch.setattr(wikimedia, "get_json", fake_get_json)
    f = wikimedia.lookup("File:X.jpg")
    assert asked == [1920]
    assert "/thumb/" in f.download_url and f.width == 1920


def test_an_unscaled_thumbnail_is_not_taken_for_a_thumbnail(tmp_path, monkeypatch):
    """Commons answers a non-standard width with the original marked utm_content=thumbnail_unscaled (seen
    2026-12-16): that URL is an original, so the next standard width is asked for."""
    monkeypatch.setattr(config, "WIKIMEDIA_CACHE", tmp_path / "wikimedia")
    monkeypatch.setattr(config, "CONTACT", "ops@example.org")
    asked = []

    def fake_get_json(url, params=None, **kw):
        w = params["iiurlwidth"]
        asked.append(w)
        page = _page(2842)
        info = page["imageinfo"][0]
        info["url"] = "https://upload.wikimedia.org/x/X.jpg?utm_content=original"
        if w == 1920:
            info.update(thumburl="https://upload.wikimedia.org/x/X.jpg?utm_content=thumbnail_unscaled",
                        thumbwidth=1920, thumbheight=960)
        else:
            info.update(thumburl=f"https://upload.wikimedia.org/thumb/x/{w}px-X.jpg", thumbwidth=w, thumbheight=w // 2)
        return {"query": {"pages": {"1": page}}}
    monkeypatch.setattr(wikimedia, "get_json", fake_get_json)
    f = wikimedia.lookup("File:X.jpg")
    assert asked == [1920, 1280] and f.download_url.endswith("1280px-X.jpg") and f.width == 1280
