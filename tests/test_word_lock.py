from studio import word_lock
from studio.align import Word


def words():
    out, t = [], 0
    for b, text in ((1, "Thomson tested the cable."), (2, "The cable failed and Thomson left.")):
        for tok in text.split():
            out.append(Word(tok, b, t, t + 250, True))
            t += 300
    return out


def test_anchor_resolves_to_the_same_word_with_nth():
    ws = words()
    assert word_lock.anchor_for(ws, 0) == "1:thomson"
    later = [i for i, w in enumerate(ws) if w.text.startswith("Thomson")][1]
    assert word_lock.anchor_for(ws, later) == "2:thomson"
    second_cable = [i for i, w in enumerate(ws) if w.block_id == 2 and w.text == "cable"][0]
    assert word_lock.anchor_for(ws, second_cable) == "2:cable"


CAST = {"ship": {"id": "ship", "kind": "print", "caption": "Great Eastern laying the cable"},
        "thomson": {"id": "thomson", "kind": "print", "caption": "William Thomson, 1860s"},
        "name": {"id": "name", "kind": "label", "text": "Whitehouse"}}
CAM = [{"at_ms": 0, "dur_ms": 0, "cut": True, "x": 960, "y": 540, "scale": 1.0}]


def test_a_name_brings_its_picture_or_a_push_on_it():
    opts = word_lock.options("name", "William Thomson", CAST, ["ship"], CAM, 1000)
    assert opts[0] == {"do": "enter", "on": "thomson"}
    opts = word_lock.options("name", "William Thomson", CAST, ["thomson", "ship"], CAM, 1000)
    assert opts[0]["do"] == "push" and opts[0]["on"] == "thomson"


def test_a_date_is_stamped_then_labelled_on_the_picture():
    opts = word_lock.options("number", "1865", CAST, ["ship"], CAM, 1000)
    assert opts[0] == {"do": "stamp", "on": "ship", "text": "1865"}
    assert opts[1] == {"do": "label", "on": "ship", "text": "1865"}


def test_moves_pull_back_first_when_the_camera_is_close():
    close = CAM + [{"at_ms": 500, "dur_ms": 600, "cut": False, "x": 900, "y": 500, "scale": 1.4}]
    assert word_lock.moves(CAST, ["ship"], CAM, 2000)[0]["do"] == "push"
    assert word_lock.moves(CAST, ["ship"], close, 2000)[0]["do"] == "pull"
