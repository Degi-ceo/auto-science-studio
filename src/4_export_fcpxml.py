import json
import xml.etree.ElementTree as ET
from pathlib import Path
from src.config import BUILD_DIR, OUTPUT_DIR, ROOT_DIR, FORMATS


def export_fcpxml(timeline_path: Path = BUILD_DIR / "timeline.json") -> Path:
    """Exports an FCPXML 1.9 project for DaVinci Resolve / Premiere Pro manual meme polish."""
    data = json.loads(timeline_path.read_text(encoding="utf-8"))
    fmt = FORMATS[data.get("format", "short")]
    fps = fmt["fps"]
    total_frames = max(1, int((data["total_duration_ms"] / 1000.0) * fps))

    fcpxml = ET.Element("fcpxml", version="1.9")
    resources = ET.SubElement(fcpxml, "resources")
    ET.SubElement(
        resources,
        "format",
        id="r1",
        name=f"FFVideoFormat{fmt['height']}p{fps}",
        frameDuration=f"1/{fps}s",
        width=str(fmt["width"]),
        height=str(fmt["height"]),
    )

    # Register media assets
    for b in data["blocks"]:
        ap = b.get("asset_path", "")
        if ap.startswith("assets/") or ap.startswith("input/"):
            abs_p = (ROOT_DIR / ap).resolve().as_uri()
            ET.SubElement(
                resources,
                "asset",
                id=f"asset_{b['block_id']}",
                name=Path(ap).name,
                src=abs_p,
                start="0s",
                duration=f"{total_frames}/{fps}s",
                hasVideo="1",
            )

    lib = ET.SubElement(fcpxml, "library")
    event = ET.SubElement(lib, "event", name="AutoScienceStudio")
    proj = ET.SubElement(event, "project", name=f"ScienceEdit_{data.get('format', 'short')}")
    seq = ET.SubElement(proj, "sequence", format="r1", duration=f"{total_frames}/{fps}s")
    spine = ET.SubElement(seq, "spine")

    for b in data["blocks"]:
        start_f = int((b["start_ms"] / 1000.0) * fps)
        dur_f = max(1, int(((b["end_ms"] - b["start_ms"]) / 1000.0) * fps))
        ap = b.get("asset_path", "")
        if ap.startswith("assets/") or ap.startswith("input/"):
            ET.SubElement(
                spine,
                "asset-clip",
                name=f"Block_{b['block_id']}_{b['chapter']}",
                ref=f"asset_{b['block_id']}",
                offset=f"{start_f}/{fps}s",
                duration=f"{dur_f}/{fps}s",
            )
        else:
            ET.SubElement(
                spine,
                "gap",
                name=f"Chart_{b['block_id']}_{b.get('on_screen_text') or 'Data'}",
                offset=f"{start_f}/{fps}s",
                duration=f"{dur_f}/{fps}s",
            )

    out_xml = OUTPUT_DIR / f"timeline_{data.get('format', 'short')}.fcpxml"
    ET.indent(fcpxml, space="  ")
    out_xml.write_text(ET.tostring(fcpxml, encoding="unicode"), encoding="utf-8")
    print(f"[OK] Exported NLE timeline -> {out_xml}")
    return out_xml
