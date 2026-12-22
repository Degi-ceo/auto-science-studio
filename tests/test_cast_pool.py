"""The cast pool (studio/cast_pool.py): entities from the script, searches per provider, unshown people."""
from studio import cast_pool

BLOCKS = [{"narration": "Cyrus Field had a plan. The Great Eastern was the only ship big enough."},
          {"narration": "Then Cyrus Field went to London. Field met William Thomson there."},
          {"narration": "Cyrus Field never gave up. Cyrus Field tried again in 1865."}]


def test_names_are_guessed_from_the_narration_when_the_script_has_no_list():
    names = cast_pool.guess_names(BLOCKS)
    assert names[0] == "Cyrus Field" and "Great Eastern" in names and "William Thomson" in names
    ents = cast_pool.entities({"blocks": BLOCKS})
    assert all(e.guessed and e.kind == "name" for e in ents)


def test_the_scripts_lists_win():
    doc = {"blocks": BLOCKS, "people": [{"name": "Cyrus Field", "years": "1819-1892"}],
           "objects": [{"name": "Great Eastern", "query": "Great Eastern steamship 1858"}]}
    ents = cast_pool.entities(doc)
    assert [(e.name, e.kind, e.query) for e in ents] == [("Cyrus Field", "person", "Cyrus Field 1819-1892"),
                                                        ("Great Eastern", "object", "Great Eastern steamship 1858")]


def test_search_uses_only_the_domains_providers_and_no_films_for_portraits(monkeypatch):
    calls = []
    for name in ("met", "wikimedia", "archive"):
        monkeypatch.setitem(cast_pool.SEARCHERS, name, lambda q, n, name=name: calls.append((name, q)) or
                            [{"source": {"type": name, "target": q}, "provider": name}])
    ents = cast_pool.entities({"blocks": BLOCKS, "people": [{"name": "Cyrus Field"}],
                               "objects": [{"name": "Great Eastern"}]})
    cast_pool.search(ents, ["wikimedia", "archive", "europepmc"], 2, offline=False)
    assert ("archive", "Cyrus Field") not in calls and ("archive", "Great Eastern") in calls
    assert not any(c[0] == "met" for c in calls)
    assert cast_pool.search(ents, ["met"], 2, offline=True) == []


def test_a_person_named_again_and_again_and_never_shown():
    board = {"cast": [{"id": "ship", "kind": "print", "caption": "Great Eastern, 1866",
                       "source": {"type": "commons_photo", "target": "File:Great Eastern.jpg"}}]}
    warns = cast_pool.unshown(BLOCKS, board)
    assert any("'Cyrus Field' is named 5 times" in w for w in warns)
    board["cast"].append({"id": "name", "kind": "label", "text": "CYRUS FIELD"})   # a name is not a portrait
    assert any("'Cyrus Field' is on screen only as words" in w for w in cast_pool.unshown(BLOCKS, board))
    board["cast"].append({"id": "field", "kind": "cutout", "caption": "Cyrus Field",
                          "source": {"type": "commons_photo", "target": "File:Cyrus West Field.jpg"}})
    assert cast_pool.unshown(BLOCKS, board) == []


def test_a_title_names_a_person_only_with_the_whole_name_and_no_other_given_name():
    assert cast_pool.names_person("File:Sir William Thomson, Baron Kelvin.jpg", "William Thomson")
    assert not cast_pool.names_person("File:Robert William Thomson - ILN 1873.png", "William Thomson")
    assert cast_pool.names_thing("The Cable Fleet Leaving Ireland, July 1858", "Ireland")
    assert not cast_pool.names_thing("Specimen of the Atlantic Cable", "Ireland")


def test_one_word_names_skip_months_and_names_already_covered():
    blocks = [{"narration": "In August the ship left Valentia. Near Valentia, William Thomson waited."}]
    assert cast_pool.single_names(blocks, ["William Thomson"]) == ["Valentia"]
