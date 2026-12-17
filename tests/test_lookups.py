"""OpenAlex, Crossref and Wikipedia lookups in verify, the primary/secondary rank, Wikipedia kept out of science,
and numbers said in words at the quote gate. No network: every reply is a fixture (conftest refuses real calls
and points the caches at an empty folder)."""
import copy

import pytest

from studio import config, domain, verify
from studio.script import check_sources, numbers_without_quote, spoken_numbers
from studio.sources import crossref, openalex, wikipedia
from studio.sources.http import FetchError

ARTICLE_TEXT = ("The share price had risen from the time the scheme was proposed, from £128 in January 1720, to £175 "
                "in February, £330 in March and following the scheme's acceptance £550 at the end of May.\n"
                "The price finally reached £1,000 in early August 1720.\nBy the end of September the stock had "
                "fallen to £150.")
WIKI_REPLY = {"query": {"pages": [{"title": "South Sea Company", "extract": ARTICLE_TEXT,
                                   "revisions": [{"revid": 1390391563, "timestamp": "2026-12-09T05:28:50Z"}],
                                   "fullurl": "https://en.wikipedia.org/wiki/South_Sea_Company"}]}}
OPENALEX_WORK = {"id": "W1", "abstract_inverted_index": {"The": [0], "first": [1], "bubble": [2], "1720.": [3]},
                 "locations": [{"is_oa": True, "pdf_url": None, "landing_page_url": "https://doi.org/10.3386/w15332"}]}
CROSSREF_WORK = {"title": ["New evidence on the first financial bubble"], "issued": {"date-parts": [[2013, 6]]},
                 "author": [{"family": "Frehen"}, {"family": "Goetzmann"}, {"family": "Rouwenhorst"}],
                 "abstract": "<jats:p>Stock prices in <jats:italic>1720</jats:italic> rose.</jats:p>"}


class Reply:
    def __init__(self, data, status=200):
        self.data, self.status_code, self.url = data, status, "https://fixture"

    def json(self):
        return self.data


@pytest.fixture
def contact(monkeypatch):
    monkeypatch.setattr(config, "CONTACT", "ops@example.org")


@pytest.fixture
def wiki(monkeypatch, contact):
    calls = []

    def fake(url, params=None, **k):
        calls.append(params["titles"])
        return copy.deepcopy(WIKI_REPLY)
    monkeypatch.setattr(wikipedia, "get_json", fake)
    return calls


# --- adapters -----------------------------------------------------------------------------------------------

def test_openalex_rebuilds_the_abstract_asks_politely_and_caches(monkeypatch, contact):
    seen = []

    def fake(url, params=None, **k):
        seen.append((url, params))
        return Reply(OPENALEX_WORK)
    monkeypatch.setattr(openalex, "get", fake)
    assert openalex.abstract("https://doi.org/10.3386/W15332") == "The first bubble 1720."
    assert seen == [("https://api.openalex.org/works/doi:10.3386/w15332", {"mailto": "ops@example.org"})]
    assert openalex.abstract("10.3386/w15332", offline=True) == "The first bubble 1720."   # from the cache
    assert len(seen) == 1
    assert openalex.abstract("10.1/uncached", offline=True) is None
    assert openalex.open_versions(OPENALEX_WORK) == ["https://doi.org/10.3386/w15332"]


def test_a_lookup_without_a_contact_does_not_go_out(monkeypatch):
    monkeypatch.setattr(config, "CONTACT", "")
    with pytest.raises(FetchError, match="STUDIO_CONTACT"):
        openalex.work("10.1/x")
    with pytest.raises(FetchError, match="STUDIO_CONTACT"):
        crossref.work("10.1/x")
    with pytest.raises(FetchError, match="STUDIO_CONTACT"):
        wikipedia.article("South Sea Company")


def test_crossref_metadata_years_abstract_and_unknown_dois(monkeypatch, contact):
    monkeypatch.setattr(crossref, "get", lambda url, **k: Reply({"message": CROSSREF_WORK}) if "jfineco" in url
                        else Reply({}, 404))
    w = crossref.work("10.1016/j.jfineco.2012.12.008")
    assert crossref.years(w) == {2013}
    assert crossref.abstract(w) == "Stock prices in 1720 rose."
    assert crossref.describe(w).startswith("Frehen, Goetzmann, Rouwenhorst (2013)")
    assert crossref.work("10.9999/none") == {}


def test_wikipedia_reads_one_article_from_its_url_and_caches_it(wiki):
    title = wikipedia.title_from_url("https://en.wikipedia.org/wiki/South_Sea_Company")
    art = wikipedia.article(title)
    assert art["title"] == "South Sea Company" and art["revid"] == 1390391563 and "£550" in art["text"]
    assert wikipedia.article(title, offline=True)["text"] == art["text"] and wiki == ["South Sea Company"]
    with pytest.raises(FetchError, match="only en.wikipedia.org"):
        wikipedia.title_from_url("https://de.wikipedia.org/wiki/South_Sea_Company")


# --- verify: rank, Wikipedia, DOIs ----------------------------------------------------------------------------

WIKI_SOURCE = {"id": "wiki", "citation": "South Sea Company, English Wikipedia", "type": "wikipedia",
               "url": "https://en.wikipedia.org/wiki/South_Sea_Company"}


def essay(blocks, sources):
    return {"meta": {"domain": "essay"}, "sources": sources, "blocks": blocks}


def test_a_quote_found_in_wikipedia_is_auto_ok_secondary(wiki):
    blocks = [{"id": 1, "narration": "By the end of September, about 150 pounds.", "claims": [
        {"text": "By the end of September South Sea stock had fallen to 150 pounds.", "source_id": "wiki",
         "quote": "By the end of September the stock had fallen to £150."}]}]
    rows, problems = verify.verify_script(essay(blocks, [WIKI_SOURCE]), domain.load_domain("essay"))
    assert problems == []
    assert (rows[0]["status"], rows[0]["check"], rows[0]["why"]) == (
        verify.OK_ARTICLE, verify.AUTO_OK, "secondary: QUOTE_IN_ARTICLE")


def test_a_quote_missing_from_the_article_blocks(wiki):
    blocks = [{"id": 1, "narration": "It fell.", "claims": [
        {"text": "The stock fell.", "source_id": "wiki", "quote": "the stock collapsed to nothing overnight"}]}]
    rows, problems = verify.verify_script(essay(blocks, [WIKI_SOURCE]), domain.load_domain("essay"))
    assert rows[0]["status"] == verify.NOT_FOUND and rows[0]["check"] == verify.NEEDS_HUMAN
    assert any("quote is not in the text of 'wiki'" in p for p in problems)


def test_offline_without_the_cached_article_needs_a_human():
    blocks = [{"id": 1, "narration": "It fell.", "claims": [
        {"text": "The stock fell.", "source_id": "wiki", "quote": "the stock had fallen"}]}]
    rows, _ = verify.verify_script(essay(blocks, [WIKI_SOURCE]), domain.load_domain("essay"), offline=True)
    assert rows[0]["status"] == verify.NOT_CHECKED and rows[0]["check"] == verify.NEEDS_HUMAN


def test_a_doi_abstract_from_openalex_is_auto_ok_primary_and_crossref_checks_the_year(monkeypatch):
    monkeypatch.setattr(verify.openalex, "abstract", lambda doi, offline=False: "The first bubble 1720.")
    monkeypatch.setattr(verify.crossref, "work", lambda doi, offline=False: CROSSREF_WORK)
    src = {"id": "frehen", "citation": "Frehen, Goetzmann & Rouwenhorst (2013), J. Financial Economics",
           "doi": "10.1016/j.jfineco.2012.12.008"}
    blocks = [{"id": 1, "narration": "The first bubble.", "claims": [
        {"text": "It was the first bubble.", "source_id": "frehen", "quote": "The first bubble"}]}]
    rows, problems = verify.verify_script(essay(blocks, [src]), domain.load_domain("essay"))
    assert problems == [] and rows[0]["why"] == "primary: QUOTE_IN_ABSTRACT"
    wrong = dict(src, citation="Frehen, Goetzmann & Rouwenhorst (2009)")
    rows, _ = verify.verify_script(essay(blocks, [wrong]), domain.load_domain("essay"))
    assert rows[0]["check"] == verify.NEEDS_HUMAN and "the citation's year (2009)" in rows[0]["why"]


def test_a_doi_crossref_does_not_know_blocks(monkeypatch):
    monkeypatch.setattr(verify.openalex, "abstract", lambda doi, offline=False: None)
    monkeypatch.setattr(verify.crossref, "work", lambda doi, offline=False: {})
    src = {"id": "ghost", "citation": "Nobody (2020)", "doi": "10.9999/ghost"}
    blocks = [{"id": 1, "narration": "x.", "claims": [{"text": "x", "source_id": "ghost", "quote": "x"}]}]
    _, problems = verify.verify_script(essay(blocks, [src]), domain.load_domain("essay"))
    assert problems == ["source ghost: DOI 10.9999/ghost is not registered at Crossref"]


def test_science_takes_no_wikipedia():
    sci = domain.load_domain("science")
    assert "wikipedia" not in sci["verification"]["providers"] + sci["verification"]["lookups"]
    as_url = dict(WIKI_SOURCE, type="url")       # relabelled, it is still Wikipedia
    for s in (WIKI_SOURCE, as_url):
        assert any("Wikipedia is a secondary source, not accepted in the science domain" in e
                   for e in check_sources([s], sci))
    assert check_sources([WIKI_SOURCE], domain.load_domain("essay")) == []
    assert any("cannot be a primary source" in e
               for e in check_sources([dict(WIKI_SOURCE, tier="primary")], domain.load_domain("history")))


def test_a_strict_domain_listing_wikipedia_does_not_load(tmp_path, monkeypatch):
    import json
    sci = json.loads((domain.DOMAINS_DIR / "science.json").read_text())
    sci["verification"]["lookups"].append("wikipedia")
    (tmp_path / "science.json").write_text(json.dumps(sci))
    monkeypatch.setattr(domain, "DOMAINS_DIR", tmp_path)
    with pytest.raises(domain.DomainError, match="Wikipedia is secondary"):
        domain.load_domain("science")


def test_the_rank_of_a_source():
    assert domain.source_tier(WIKI_SOURCE) == "secondary"
    assert domain.source_tier({"id": "p", "doi": "10.1/x"}) == "primary"
    assert domain.source_type({"url": "https://en.wikipedia.org/wiki/Tulip_mania"}) == "wikipedia"
    assert verify.machine_check(verify.OK_FULLTEXT, {"text": "x", "source_id": "p", "quote": "x"},
                                {"doi": "10.1/x"}, None) == (verify.AUTO_OK, "primary: QUOTE_IN_FULLTEXT")


# --- numbers said in words -----------------------------------------------------------------------------------

@pytest.mark.parametrize("text,said", [
    ("That summer it touched a thousand.", {"1000"}),
    ("Two and a half thousand florins of goods", {"2500"}),
    ("two hundred and fifty-three riders", {"253"}),
    ("half a million people", {"500000"}),
    ("3 million", {"3000000"}),
    ("a dozen eggs, a tenfold rise", {"12", "10"}),
    ("thousands of investors", {"~1000"}),
    ("one of the six riders, in 1720", set()),
])
def test_spoken_numbers(text, said):
    assert spoken_numbers(text) == said


def test_a_thousand_in_words_cannot_slip_past_the_quote_gate():
    src = [{"id": "w", "citation": "x", "type": "url", "url": "https://example.org"}]
    view = essay([{"id": 1, "narration": "That summer it touched a thousand.", "claims": [
        {"text": "The stock reached 1000 pounds in August 1720.", "source_id": "w"}]}], src)
    assert numbers_without_quote(view) == [
        "block 1: number '1000' (said in words) in the narration rests on a claim without a quote (on w); add the "
        "source's own words that carry it as the claim's quote (prompts/research.md)"]
    view["blocks"][0]["claims"][0]["quote"] = "The price finally reached £1,000 in early August 1720"
    assert numbers_without_quote(view) == []
    view["blocks"][0]["claims"] = []
    assert "has no claim behind it" in numbers_without_quote(view)[0]
    thousands = essay([{"id": 1, "narration": "Thousands of people bought in.", "claims": [
        {"text": "About 8000 people subscribed.", "source_id": "w", "quote": "some 8,000 subscribers"}]}], src)
    assert numbers_without_quote(thousands) == []
