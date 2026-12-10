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
