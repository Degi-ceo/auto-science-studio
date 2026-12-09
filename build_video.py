import argparse
import shutil
import subprocess
from pathlib import Path
from src.config import ASSETS_DIR, BUILD_DIR, INPUT_DIR, OUTPUT_DIR, REMOTION_DIR, FORMATS
from src.validate_script import validate_script_file
from src.1_fetch_assets import fetch_all_assets
from src.2_align_audio import align_audio_with_script
from src.3_generate_sfx_and_mix import ensure_sfx_assets
from src.4_export_fcpxml import export_fcpxml


def sync_remotion_public():
    """Copies assets/, input/, and build/timeline.json into remotion/public/ so staticFile() works cleanly."""
    pub_dir = REMOTION_DIR / "public"
    pub_dir.mkdir(parents=True, exist_ok=True)

    for folder_name, src_folder in [("assets", ASSETS_DIR), ("input", INPUT_DIR), ("build", BUILD_DIR)]:
        dst = pub_dir / folder_name
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src_folder, dst)


def main():
    parser = argparse.ArgumentParser(description="Auto-Science Studio Video Builder")
    parser.add_argument("--format", choices=["short", "long"], default="short", help="short (9:16) or long (16:9)")
    parser.add_argument("--skip-fetch", action="store_true", help="Skip downloading assets")
    parser.add_argument("--skip-render", action="store_true", help="Prepare timeline & FCPXML without rendering MP4")
    args = parser.parse_args()

    print(f"=== AUTO-SCIENCE STUDIO | FORMAT: {args.format.upper()} ===")
    blocks = validate_script_file()

    ensure_sfx_assets()

    if not args.skip_fetch:
        asset_map = fetch_all_assets(blocks, video_format=args.format)
    else:
        asset_map = {b["block_id"]: f"assets/block_{b['block_id']:03d}.png" for b in blocks}

    timeline_path = align_audio_with_script(blocks, asset_map, video_format=args.format)
    export_fcpxml(timeline_path)

    if args.skip_render:
        print("[DONE] Skipped MP4 render (--skip-render). Timeline ready in build/timeline.json & output/*.fcpxml")
        return

    sync_remotion_public()
    comp_name = FORMATS[args.format]["composition"]
    out_mp4 = OUTPUT_DIR / f"final_{args.format}.mp4"

    print(f"[RENDER] Launching Remotion composition '{comp_name}' -> {out_mp4}")
    cmd = ["npx", "remotion", "render", "src/index.ts", comp_name, str(out_mp4.resolve())]
    subprocess.run(cmd, cwd=REMOTION_DIR, check=True)
    print(f"[SUCCESS] Video rendered -> {out_mp4}")


if __name__ == "__main__":
    main()
