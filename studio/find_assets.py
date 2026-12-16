"""List picture and footage candidates with licences, for whoever writes the storyboard.

    python -m studio.find_assets "Ambystoma mexicanum" --n 8                      (Wikimedia Commons)
    python -m studio.find_assets "tulip still life" --source met                  (The Met, CC0)
    python -m studio.find_assets "tulip field" --source pexels --orientation portrait
    python -m studio.find_assets "tulip field" --source pexels --video
    python -m studio.find_assets --figures PMC12875611

Each line ends with the `source` to paste into storyboard.json. Which sources an episode may use is set by its
domain (domains/<id>.json visual_policy.providers): Pexels is stock b-roll, for essays only, and needs
PEXELS_API_KEY in .env.
"""
import argparse
import json
import sys

from studio.sources import europepmc, met, pexels, wikimedia
from studio.sources.http import FetchError


def main() -> None:
    try:
        _run()
    except FetchError as e:
        sys.exit(f"[ERROR] {e}")


def _source(stype: str, target: str) -> str:
    return json.dumps({"type": stype, "target": target}, ensure_ascii=False)


def _run() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query", nargs="?", help="search query")
    ap.add_argument("--source", choices=("commons", "met", "pexels"), default="commons",
                    help="where to search (default: Wikimedia Commons)")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--orientation", choices=pexels.ORIENTATIONS, default="portrait",
                    help="Pexels only: the frame the picture is for (default portrait, for 9:16)")
    ap.add_argument("--video", action="store_true", help="Pexels only: videos instead of photos")
    ap.add_argument("--figures", metavar="PMCID", help="list figure and video files of an open-access paper")
    ap.add_argument("--allow-share-alike", action="store_true",
                    help="Commons: also list CC BY-SA files (the episode must then set meta.allow_share_alike)")
    args = ap.parse_args()

    if args.figures:
        art = europepmc.get_article(args.figures)
        print(f"{art.short_citation} — {art.license}\n{art.title}")
        for name in europepmc.list_figures(args.figures):
            print(f"  {args.figures}/{name}")
        for name in europepmc.list_videos(args.figures):
            print(f"  {args.figures}/{name}   (video: use type paper_video)")
        return
    if not args.query:
        ap.error("give a search query or --figures PMCID")
    if args.source == "met":
        for o in met.search(args.query, args.n):
            print(f"{o.title} — {o.author}, {o.date or 'n.d.'}\n    {o.license} | {o.page_url}\n"
                  f"    source: {_source('met_object', str(o.object_id))}")
    elif args.source == "pexels":
        find = pexels.search_videos if args.video else pexels.search_photos
        for item in find(args.query, args.orientation, args.n):
            size = f"{item.width}x{item.height}" + (f", {item.duration_s}s" if item.kind == "video" else "")
            print(f"{item.alt or item.page_url} — {item.author} ({size})\n    {item.license} | {item.page_url}\n"
                  f"    source: {_source('pexels_' + item.kind, str(item.item_id))}")
    else:
        for f in wikimedia.search(args.query, args.n, allow_share_alike=args.allow_share_alike):
            print(f"{f.title}\n    {f.license} | {f.author[:60]} | {f.page_url}\n"
                  f"    source: {_source('commons_photo', f.title)}")


if __name__ == "__main__":
    main()
