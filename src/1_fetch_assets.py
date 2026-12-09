import io
import re
import json
import textwrap
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from src.config import ASSETS_DIR, PEXELS_API_KEY, PALETTE

HEADERS = {
    "User-Agent": "AutoScienceStudio/1.0 (Educational Research Pipeline; contact@example.com)"
}


def make_fallback_card(out_path: Path, title: str, subtitle: str, quote: str | None = None):
    """Generates a crisp Dark Slate citation/visual card if an external site blocks scraping."""
    w, h = 1600, 900
    img = Image.new("RGB", (w, h), color=(11, 21, 30))
    draw = ImageDraw.Draw(img)

    # Subtle border
    draw.rectangle([40, 40, w - 40, h - 40], outline=(245, 158, 11), width=4)
    draw.rectangle([56, 56, w - 56, h - 56], outline=(56, 189, 248), width=1)

    try:
        font_lg = ImageFont.truetype("DejaVuSans-Bold.ttf", 48)
        font_md = ImageFont.truetype("DejaVuSans.ttf", 32)
        font_sm = ImageFont.truetype("DejaVuSans.ttf", 24)
    except Exception:
        font_lg = font_md = font_sm = ImageFont.load_default()

    draw.text((100, 110), "SCIENTIFIC SOURCE REFERENCE", fill=(245, 158, 11), font=font_sm)
    wrapped_title = textwrap.fill(title, width=48)
    draw.multiline_text((100, 170), wrapped_title, fill=(248, 250, 252), font=font_lg, spacing=12)

    y_cursor = 420
    if quote:
        wrapped_quote = textwrap.fill(f'"{quote}"', width=62)
        bbox = draw.multiline_textbbox((100, y_cursor), wrapped_quote, font=font_md, spacing=10)
        draw.rectangle([bbox[0] - 16, bbox[1] - 12, bbox[2] + 16, bbox[3] + 12], fill=(255, 230, 0))
        draw.multiline_text((100, y_cursor), wrapped_quote, fill=(11, 21, 30), font=font_md, spacing=10)
        y_cursor = bbox[3] + 50

    wrapped_sub = textwrap.fill(subtitle, width=75)
    draw.multiline_text((100, min(y_cursor, 760)), wrapped_sub, fill=(148, 163, 184), font=font_sm)
    img.save(out_path, "PNG")


def fetch_wikimedia_image(query: str, out_path: Path) -> bool:
    """Searches Wikimedia Commons API for high-res freely licensed images."""
    clean_q = query.replace("wikimedia:", "").strip()
    api_url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": f"filetype:bitmap {clean_q}",
        "gsrnamespace": 6,
        "gsrlimit": 5,
        "prop": "imageinfo",
        "iiprop": "url|size|extmetadata",
        "iiurlwidth": 1600,
        "format": "json",
    }
    try:
        resp = requests.get(api_url, params=params, headers=HEADERS, timeout=20)
        data = resp.json()
        pages = data.get("query", {}).get("pages", {})
        for page in pages.values():
            info = page.get("imageinfo", [{}])[0]
            img_url = info.get("thumburl") or info.get("url")
            if not img_url:
                continue
            img_resp = requests.get(img_url, headers=HEADERS, timeout=25)
            if img_resp.status_code == 200:
                img = Image.open(io.BytesIO(img_resp.content)).convert("RGBA")
                img.save(out_path, "PNG")
                return True
    except Exception as exc:
        print(f"  [WARN] Wikimedia fetch failed for '{clean_q}': {exc}")
    return False


def convert_to_sticker_cutout(src_png: Path, dst_png: Path, border_px: int = 6):
    """Removes background via rembg and adds a crisp white sticker outline."""
    try:
        from rembg import remove
        raw_bytes = src_png.read_bytes()
        cutout_bytes = remove(raw_bytes)
        fg = Image.open(io.BytesIO(cutout_bytes)).convert("RGBA")
    except Exception as exc:
        print(f"  [WARN] rembg unavailable ({exc}), applying border directly to image.")
        fg = Image.open(src_png).convert("RGBA")

    # Pad canvas for white outline
    pad = border_px * 3
    canvas = Image.new("RGBA", (fg.width + pad * 2, fg.height + pad * 2), (0, 0, 0, 0))
    canvas.paste(fg, (pad, pad))

    alpha = canvas.split()[3]
    dilated = alpha.filter(ImageFilter.MaxFilter(border_px * 2 + 1))
    outline = Image.new("RGBA", canvas.size, (255, 255, 255, 255))
    outline.putalpha(dilated)

    combined = Image.alpha_composite(outline, canvas)
    combined.save(dst_png, "PNG")


def capture_pubmed_highlight(url: str, quote: str | None, out_path: Path):
    """Opens URL in headless Playwright, highlights quote in yellow, saves 1080p PNG."""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)
            page.goto(url, wait_until="domcontentloaded", timeout=25000)
            page.wait_for_timeout(1500)

            if quote:
                # Highlight matching phrase on page using DOM Range
                js_highlight = """
                (targetText) => {
                    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                    const lowerTarget = targetText.toLowerCase();
                    let node;
                    while ((node = walker.nextNode())) {
                        const idx = node.nodeValue.toLowerCase().indexOf(lowerTarget);
                        if (idx !== -1 && node.parentElement && node.parentElement.offsetParent !== null) {
                            const range = document.createRange();
                            range.setStart(node, idx);
                            range.setEnd(node, idx + targetText.length);
                            const mark = document.createElement('mark');
                            mark.style.backgroundColor = 'rgba(255, 230, 0, 0.65)';
                            mark.style.color = '#000';
                            mark.style.padding = '2px 4px';
                            mark.style.borderRadius = '3px';
                            range.surroundContents(mark);
                            mark.scrollIntoView({ behavior: 'instant', block: 'center' });
                            return true;
                        }
                    }
                    return false;
                }
                """
                page.evaluate(js_highlight, quote)
                page.wait_for_timeout(400)

            page.screenshot(path=str(out_path), full_page=False)
            browser.close()
            return
    except Exception as exc:
        print(f"  [WARN] Playwright highlight fallback for {url}: {exc}")

    make_fallback_card(out_path, title="Peer-Reviewed Literature", subtitle=url, quote=quote)


def fetch_nasa_svs(url: str, out_path: Path):
    """Scrapes NASA Scientific Visualization Studio page for best MP4 or high-res PNG."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
        soup = BeautifulSoup(resp.text, "html.parser")
        mp4_links = [
            urljoin(url, a["href"])
            for a in soup.find_all("a", href=True)
            if a["href"].lower().endswith(".mp4")
        ]
        if mp4_links:
            # Prefer 1080p if present
            chosen = next((l for l in mp4_links if "1080" in l), mp4_links[0])
            vid = requests.get(chosen, headers=HEADERS, timeout=45)
            if vid.status_code == 200:
                out_path.with_suffix(".mp4").write_bytes(vid.content)
                return
    except Exception as exc:
        print(f"  [WARN] NASA SVS scrape fallback for {url}: {exc}")

    make_fallback_card(out_path.with_suffix(".png"), title="NASA Scientific Visualization Studio", subtitle=url)


def fetch_pexels_video(query: str, out_path: Path, orientation: str = "portrait"):
    """Fetches stock B-roll MP4 from Pexels API."""
    clean_q = query.replace("pexels:", "").strip()
    if not PEXELS_API_KEY:
        print(f"  [INFO] No PEXELS_API_KEY set; generating Dark Slate card for '{clean_q}'.")
        make_fallback_card(out_path.with_suffix(".png"), title=clean_q.upper(), subtitle="Stock B-Roll Placeholder (Set PEXELS_API_KEY in .env)")
        return

    try:
        resp = requests.get(
            "https://api.pexels.com/videos/search",
            headers={"Authorization": PEXELS_API_KEY},
            params={"query": clean_q, "orientation": orientation, "per_page": 3},
            timeout=20,
        )
        videos = resp.json().get("videos", [])
        if videos:
            files = sorted(videos[0].get("video_files", []), key=lambda f: f.get("width", 0), reverse=True)
            hd_file = next((f for f in files if 720 <= f.get("width", 0) <= 1920), files[0])
            vid_bytes = requests.get(hd_file["link"], timeout=45).content
            out_path.with_suffix(".mp4").write_bytes(vid_bytes)
            return
    except Exception as exc:
        print(f"  [WARN] Pexels fetch failed for '{clean_q}': {exc}")

    make_fallback_card(out_path.with_suffix(".png"), title=clean_q.upper(), subtitle="Pexels Fallback Card")


def fetch_all_assets(script_blocks: list[dict], video_format: str = "short") -> dict[int, str]:
    orientation = "portrait" if video_format == "short" else "landscape"
    asset_map: dict[int, str] = {}

    for block in script_blocks:
        bid = block["block_id"]
        vtype = block["visual_source"]
        target = block["source_target"]
        quote = block.get("highlight_quote")
        print(f"[ASSET {bid:02d}] {vtype} -> {target}")

        if vtype == "wikimedia_photo":
            out_png = ASSETS_DIR / f"block_{bid:03d}.png"
            if not out_png.exists():
                ok = fetch_wikimedia_image(target, out_png)
                if not ok:
                    make_fallback_card(out_png, title=target.replace("wikimedia:", ""), subtitle="Wikimedia Commons Visual")
            asset_map[bid] = f"assets/{out_png.name}"

        elif vtype == "cutout_png":
            raw_png = ASSETS_DIR / f"block_{bid:03d}_raw.png"
            out_png = ASSETS_DIR / f"block_{bid:03d}_sticker.png"
            if not out_png.exists():
                ok = fetch_wikimedia_image(target, raw_png)
                if not ok:
                    make_fallback_card(raw_png, title=target.replace("wikimedia:", ""), subtitle="Sticker Asset")
                convert_to_sticker_cutout(raw_png, out_png)
            asset_map[bid] = f"assets/{out_png.name}"

        elif vtype == "pubmed_highlight":
            out_png = ASSETS_DIR / f"block_{bid:03d}_highlight.png"
            if not out_png.exists():
                capture_pubmed_highlight(target, quote, out_png)
            asset_map[bid] = f"assets/{out_png.name}"

        elif vtype == "nasa_svs":
            base = ASSETS_DIR / f"block_{bid:03d}_nasa"
            if not base.with_suffix(".mp4").exists() and not base.with_suffix(".png").exists():
                fetch_nasa_svs(target, base)
            chosen = base.with_suffix(".mp4") if base.with_suffix(".mp4").exists() else base.with_suffix(".png")
            asset_map[bid] = f"assets/{chosen.name}"

        elif vtype == "stock_broll":
            base = ASSETS_DIR / f"block_{bid:03d}_broll"
            if not base.with_suffix(".mp4").exists() and not base.with_suffix(".png").exists():
                fetch_pexels_video(target, base, orientation=orientation)
            chosen = base.with_suffix(".mp4") if base.with_suffix(".mp4").exists() else base.with_suffix(".png")
            asset_map[bid] = f"assets/{chosen.name}"

        elif vtype == "remotion_chart":
            asset_map[bid] = target  # Spec string passed directly to DataChart.tsx

        elif vtype == "talking_head":
            asset_map[bid] = "input/talking_head.mp4"

    return asset_map
