"""Animatic: one frame per beat with the plan written under it, for approval before a full render.

Each card shows the frame, the beat's time and spoken words, the viewer's question, the picture's job,
the cut and its reason, and every action with the one meaning it has in the vocabulary.
"""
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from studio.align import Word
from studio.storyboard import CUT_REASONS, JOBS, VOCAB

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
TEXT_H = 560
ROWS = 2
CARD = {"portrait": (420, 747, 4), "landscape": (640, 360, 3)}  # card width, picture height, cards per row
SETTLE_MS = 350  # the frame is taken this long before the beat ends, once its actions have played


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(FONT_DIR / name), size)


def frame_times(tl: dict) -> list[int]:
    """The moment to show for each beat: near its end, so its changes are visible."""
    return [max(b["start_ms"], b["end_ms"] - SETTLE_MS) for b in tl["beats"]]


def spoken(words: list[Word], a: int, b: int) -> str:
    return " ".join(w.text for w in words if a <= w.start_ms < b)


def _card_size(img: Image.Image) -> tuple[int, int, int]:
    return CARD["landscape" if img.width > img.height else "portrait"]


def palette(world: dict) -> dict:
    """The card is a note on the world's paper: its print border, paper ink, stamp and accent."""
    return {"paper": world["print"]["border_color"], "ink": world["print"]["ink"],
            "soft": world["print"]["ink_soft"], "cut": world["stamp"], "meaning": world["accent"],
            "sheet": next(iter(world["sets"].values()))["surface_edge"]}


def card(img: Image.Image, beat: dict, board_beat: dict, words: list[Word], colors: dict) -> Image.Image:
    CELL_W, IMG_H, _ = _card_size(img)  # the frame keeps its shape: 9:16 or 16:9
    out = Image.new("RGB", (CELL_W, IMG_H + TEXT_H), colors["paper"])
    out.paste(img.resize((CELL_W, IMG_H)), (0, 0))
    d = ImageDraw.Draw(out)
    y = IMG_H + 12
    head = f"{beat['start_ms'] / 1000:.1f}-{beat['end_ms'] / 1000:.1f}s  {beat['id']}"
    d.text((12, y), head, font=_font(20, True), fill=colors["ink"])
    y += 30
    if beat["cut"]:
        d.text((12, y), f"CUT: {CUT_REASONS[beat['cut']]}", font=_font(16, True), fill=colors["cut"])
        y += 24
    for line in textwrap.wrap(f"“{spoken(words, beat['start_ms'], beat['end_ms'])}”", 44)[:4]:
        d.text((12, y), line, font=_font(16), fill=colors["ink"])
        y += 21
    y += 6
    d.text((12, y), f"Q: {beat['question']}", font=_font(16, True), fill=colors["ink"])
    y += 23
    d.text((12, y), f"job: {beat['job']} ({JOBS[beat['job']]})"[:52], font=_font(15), fill=colors["soft"])
    y += 26
    for a in board_beat["actions"]:
        what = a["do"] + (f" {a['on']}" if a.get("on") else "") + (f" → {a['to']}" if isinstance(a.get("to"), (str, int)) else "")
        if a.get("text"):
            what += f" “{a['text']}”"
        word = a["at"].split(":", 1)[1]
        d.text((12, y), f"• {word}: {what}"[:50], font=_font(15, True), fill=colors["ink"])
        y += 19
        d.text((26, y), VOCAB[a["do"]]["means"][:52] + (f" + sound {a['sound']}" if a.get("sound") else ""),
               font=_font(14), fill=colors["meaning"])
        y += 21
        if y > IMG_H + TEXT_H - 24:
            break
    return out


def sheets(stills: list[Path], tl: dict, board: dict, words: list[Word], out_dir: Path) -> list[Path]:
    imgs = [Image.open(p).convert("RGB") for p in stills]
    colors = palette(tl["world"])
    cards = [card(img, b, bb, words, colors) for img, b, bb in zip(imgs, tl["beats"], board["beats"])]
    CELL_W, IMG_H, COLS = _card_size(imgs[0])
    per = COLS * ROWS
    paths = []
    for page in range(0, len(cards), per):
        sheet = Image.new("RGB", (COLS * CELL_W + (COLS + 1) * 10, ROWS * (IMG_H + TEXT_H) + (ROWS + 1) * 10), colors["sheet"])
        for i, c in enumerate(cards[page:page + per]):
            sheet.paste(c, (10 + (i % COLS) * (CELL_W + 10), 10 + (i // COLS) * (IMG_H + TEXT_H + 10)))
        path = out_dir / f"animatic_{page // per + 1}.png"
        sheet.save(path)
        paths.append(path)
    return paths
