"""Domain profiles (PLAN_v5 3): rules come from domains/<id>.json, not from config constants."""
import copy
import json

import pytest

from studio import assets, config, domain, verify
from studio.assets import AssetRecord
from studio.script import numbers, check_length, check_script, check_sources
from studio.sources.http import FetchError


def errs(data, draft=False, dom=None):
    return check_script(data, draft=draft, domain=dom)[0]


@pytest.fixture
def no_network(monkeypatch):
    """Any call to Europe PMC fails the test: proves a mode does not contact it."""
    def boom(*a, **k):
        raise AssertionError("Europe PMC was contacted")
    monkeypatch.setattr(verify.europepmc, "fulltext", boom)
    monkeypatch.setattr(verify, "abstract_for_doi", boom)


@pytest.fixture
def history_script(good_script):
    """The fixture rewritten as a history episode: sources a historian cites, quotes optional."""
    s = copy.deepcopy(good_script)
    s["meta"]["domain"] = "history"
    s["sources"] = [
        {"id": "letter", "citation": "Duméril, letter to the Société d'Acclimatation, 1865",
         "type": "manual_citation"},
        {"id": "archive", "citation": "Bulletin de la Société d'Acclimatation (1866), archived copy",
         "url": "https://example.org/bulletin-1866", "type": "web_archive"},
    ]
    for b in s["blocks"]:
        for i, c in enumerate(b["claims"]):
            c["source_id"] = "letter" if i % 2 == 0 else "archive"
            if not numbers(c["text"]):   # a number keeps its quote: require_quote_for_numbers
                c.pop("quote", None)
    return s


@pytest.mark.parametrize("name", ["science", "history", "essay"])
def test_every_profile_loads(name):
    d = domain.load_domain(name)
    assert d["id"] == name
    assert set(d["licensing"]["allowed"]) <= {"PD", "CC0", "CC BY", "Pexels"}
    # the stock licence only where stock pictures are allowed
    assert ("Pexels" in d["licensing"]["allowed"]) == ("pexels" in d["visual_policy"]["providers"])
    assert d["visual_policy"]["allow_generated_illustrations"] is False


def test_science_keeps_the_strict_rules():
    v = domain.load_domain("science")["verification"]
    assert v["mode"] == "strict_quote" and v["require_quote_match"] and v["require_claim_for_numbers"]
    assert set(v["providers"]) == {"europepmc", "doi"}


def test_unknown_domain_is_an_error(good_script):
    good_script["meta"]["domain"] = "astrology"
    assert any("astrology" in e and "known" in e for e in errs(good_script))


def test_inconsistent_profile_is_refused(tmp_path, monkeypatch):
    d = json.loads((domain.DOMAINS_DIR / "science.json").read_text())
    d["id"] = "lax"
    d["verification"]["require_quote_match"] = False
    (tmp_path / "lax.json").write_text(json.dumps(d))
    monkeypatch.setattr(domain, "DOMAINS_DIR", tmp_path)
    with pytest.raises(domain.DomainError, match="strict_quote"):
        domain.load_domain("lax")


def test_source_type_is_inferred():
    assert domain.source_type({"pmcid": "PMC1", "doi": "10.1/x"}) == "europepmc"
    assert domain.source_type({"doi": "10.1/x", "url": "https://x"}) == "doi"
    assert domain.source_type({"url": "https://x"}) == "url"
    assert domain.source_type({"citation": "A book"}) == "manual_citation"
    assert domain.source_type({"type": "web_archive", "url": "https://x"}) == "web_archive"


# --- the Stage 3 done criterion -------------------------------------------------------------------

def test_history_episode_validates_without_europe_pmc(history_script, no_network, tmp_path):
    assert errs(history_script) == []
    assert check_sources(history_script["sources"], domain.load_domain("history")) == []
    dom = domain.load_domain("history")
    rows, problems = verify.verify_script(history_script, dom, offline=False, ep_dir=tmp_path)
    assert problems == []
    assert rows and all(r["status"] == (verify.NOT_CHECKED if r["quote"] else verify.NO_QUOTE) for r in rows)
    assert any(r["status"] == verify.NO_QUOTE for r in rows)
    review = verify.write_review(rows, [], problems, tmp_path).read_text()
    assert "NEEDS_HUMAN (NO_QUOTE: " in review and "a person checks the source" in review


def test_science_rejects_sources_a_history_episode_may_use(history_script):
    history_script["meta"]["domain"] = "science"
    e = errs(history_script) + check_sources(history_script["sources"], domain.load_domain("science"))
    assert any("manual_citation source is not accepted in the science domain" in x for x in e)
    assert any("needs a verbatim quote" in x for x in e)


def test_science_quote_missing_from_full_text_blocks(good_script, monkeypatch):
    monkeypatch.setattr(verify.europepmc, "fulltext", lambda pmcid: "nothing relevant here")
    monkeypatch.setattr(verify, "abstract_for_doi", lambda doi: None)
    monkeypatch.setattr(verify.openalex, "abstract", lambda doi, offline=False: None)
    monkeypatch.setattr(verify.crossref, "work", lambda doi, offline=False: {"title": ["t"]})
    good_script["sources"][0]["pmcid"] = "PMC123"
    rows, problems = verify.verify_script(good_script, domain.load_domain("science"))
    assert any("quote is not in the text of" in p for p in problems)
    assert any(r["status"] == verify.NOT_FOUND for r in rows)


def test_numbers_need_claims_in_every_domain(history_script, no_network):
    history_script["blocks"][0]["narration"] += " It lived 4321 days."
    for name in ("science", "history", "essay"):
        _, problems = verify.verify_script(history_script, domain.load_domain(name), offline=True)
        assert any("'4321'" in p for p in problems), name


def test_history_quote_is_listed_not_fetched(history_script, no_network):
    history_script["blocks"][0]["claims"][0]["quote"] = "words from the letter"
    rows, _ = verify.verify_script(history_script, domain.load_domain("history"))
    assert rows[0]["status"] == verify.NOT_CHECKED


def test_editorial_blocks_may_stand_without_claims(history_script):
    history_script["meta"]["domain"] = "essay"
    history_script["blocks"][1]["claims"] = []
    history_script["blocks"][1].pop("no_claim_reason", None)
    assert errs(history_script) == []
    history_script["meta"]["domain"] = "history"
    assert any("no claims" in e for e in errs(history_script))


def test_local_pdf_needs_a_path_and_the_file(history_script, tmp_path, no_network):
    dom = domain.load_domain("history")
    history_script["sources"][0] = {"id": "letter", "citation": "Duméril, letter, 1865", "type": "local_pdf"}
    assert any("needs path" in e for e in check_sources(history_script["sources"], dom))
    history_script["sources"][0]["path"] = "sources/letter.pdf"
    assert check_sources(history_script["sources"], dom) == [] and errs(history_script) == []
    rows, problems = verify.verify_script(history_script, dom, ep_dir=tmp_path)
    assert any("local_pdf file is not in the episode folder" in p for p in problems)
    (tmp_path / "sources").mkdir()
    (tmp_path / "sources" / "letter.pdf").write_bytes(b"%PDF")
    assert verify.verify_script(history_script, dom, ep_dir=tmp_path)[1] == []


def test_limits_come_from_the_domain(good_script):
    dom = copy.deepcopy(domain.load_domain("science"))
    dom["limits"]["short_9x16"]["words"] = [10, 20]
    assert any("needs 10-20" in e for e in check_length(good_script["blocks"], dom, "short_9x16"))
    del dom["limits"]["short_9x16"]
    assert any("no limits for the short_9x16" in e for e in check_length(good_script["blocks"], dom, "short_9x16"))
    assert not hasattr(config, "SHORT_WORDS") and not hasattr(config, "SHORT_BLOCKS")


# --- licences ------------------------------------------------------------------------------------

def _rec(name):
    return AssetRecord(0, "commons_photo", "File:A.jpg", "assets/cast_a.jpg", 1, 1, "A", name, "", "", "A")


def test_licence_classes():
    assert [config.license_class(n) for n in ("CC0", "Public domain", "CC BY 4.0", "CC BY-SA 3.0", "CC BY-NC")] \
        == ["CC0", "PD", "CC BY", "CC BY-SA", None]


def test_domain_allowed_set_is_enforced():
    with pytest.raises(FetchError, match="not allowed in this domain"):
        assets.check_license(_rec("CC BY 4.0"), False, frozenset({"PD", "CC0"}))
    assets.check_license(_rec("CC0"), False, frozenset({"PD", "CC0"}))


def test_episode_overrides_share_alike_default():
    dom = domain.load_domain("science")
    assert domain.licence_policy(dom, {}).allow_share_alike is False
    assert domain.licence_policy(dom, {"allow_share_alike": True}).allow_share_alike is True
    assert domain.licence_policy(dom, {}).allowed == frozenset({"PD", "CC0", "CC BY"})


# --- picture providers per domain (PR 3) --------------------------------------------------------------

def _cast(stype, target="12345"):
    return [{"id": "x", "kind": "footage" if stype.endswith("video") else "print",
             "source": {"type": stype, "target": target}}]


def test_visual_providers_per_domain():
    assert domain.load_domain("science")["visual_policy"]["providers"] == ["wikimedia", "europepmc", "doi", "manual"]
    assert "met" in domain.load_domain("history")["visual_policy"]["providers"]
    essay = domain.load_domain("essay")["visual_policy"]
    assert {"met", "pexels"} <= set(essay["providers"]) and essay["allow_stock_broll"] is True


@pytest.mark.parametrize("stype", ["pexels_photo", "pexels_video"])
def test_pexels_is_blocked_in_science_and_history_and_allowed_in_essay(stype):
    assert any("not allowed in the science domain" in e
               for e in domain.check_visual_sources(_cast(stype), domain.load_domain("science")))
    assert domain.check_visual_sources(_cast(stype), domain.load_domain("history"))
    assert domain.check_visual_sources(_cast(stype), domain.load_domain("essay")) == []


def test_met_is_for_history_and_essay_not_science():
    assert domain.check_visual_sources(_cast("met_object"), domain.load_domain("science"))
    for d in ("history", "essay"):
        assert domain.check_visual_sources(_cast("met_object"), domain.load_domain(d)) == []
    assert domain.check_visual_sources(_cast("commons_photo", "File:A.jpg"), domain.load_domain("science")) == []


def test_stock_needs_the_domain_to_allow_it(tmp_path, monkeypatch):
    essay = json.loads((domain.DOMAINS_DIR / "essay.json").read_text())
    essay["visual_policy"]["allow_stock_broll"] = False
    (tmp_path / "essay.json").write_text(json.dumps(essay))
    monkeypatch.setattr(domain, "DOMAINS_DIR", tmp_path)
    with pytest.raises(domain.DomainError, match="allow_stock_broll"):
        domain.load_domain("essay")


def test_offline_keeps_the_quote_checks_of_the_last_online_run(good_script, tmp_path, no_network):
    dom = domain.load_domain("science")
    rows, _ = verify.verify_script(good_script, dom, offline=True)
    assert {r["status"] for r in rows} == {verify.UNVERIFIED}
    for r in rows:                       # as an online run would have left them
        r["status"] = verify.OK_FULLTEXT
        r["check"], r["why"] = verify.machine_check(r["status"], {"text": r["claim"], "quote": r["quote"],
                                                                  "source_id": r["source"]}, None, None)
    review = verify.write_review(rows, [], [], tmp_path)

    kept, _ = verify.verify_script(good_script, dom, offline=True, review=review)
    assert {r["status"] for r in kept} == {verify.OK_FULLTEXT}

    changed = copy.deepcopy(good_script)
    claim = changed["blocks"][0]["claims"][0]
    claim["quote"] = claim["quote"] + " and more"
    again, _ = verify.verify_script(changed, dom, offline=True, review=review)
    first = [r for r in again if r["quote"] == claim["quote"]]
    assert first and all(r["status"] == verify.UNVERIFIED for r in first)
