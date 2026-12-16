"""List picture and footage candidates with licences, for whoever writes the storyboard.

    python -m studio.find_assets "Ambystoma mexicanum" --n 8                      (Wikimedia Commons)
    python -m studio.find_assets "tulip still life" --source met                  (The Met, CC0)
    python -m studio.find_assets "tulip field" --source pexels --orientation portrait
    python -m studio.find_assets "tulip field" --source pexels --video
    python -m studio.find_assets "stock exchange 1920s" --source archive        (Internet Archive films)
    python -m studio.find_assets --figures PMC12875611

Each line ends with the `source` to paste into storyboard.json. Which sources an episode may use is set by its
domain (domains/<id>.json visual_policy.providers): Pexels is stock b-roll, for essays only, and needs
PEXELS_API_KEY in .env. Internet Archive films are listed only when their licenseurl passes (public domain,
CC0, CC BY) and a video file of at most 150 MB exists, from the curated collections (Prelinger Archives,
Universal Newsreels, FedFlix) unless --any-collection; still open the item page before release.
"""
import argparse
import json
import sys

from studio.sources import archive, europepmc, met, pexels, wikimedia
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
    ap.add_argument("--source", choices=("commons", "met", "pexels", "archive"), default="commons",
                    help="where to search (default: Wikimedia Commons)")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--orientation", choices=pexels.ORIENTATIONS, default="portrait",
                    help="Pexels only: the frame the picture is for (default portrait, for 9:16)")
    ap.add_argument("--video", action="store_true", help="Pexels only: videos instead of photos")
    ap.add_argument("--any-collection", action="store_true",
                    help="Internet Archive only: search every collection, not just the curated ones "
                         "(Prelinger, Universal Newsreels, FedFlix); open uploads carry the uploader's licence claim")
    ap.add_argument("--figures", metavar="PMCID", help="list figure and video files of an open-access paper")
    ap.add_argument("--allow-share-alike", action="store_true",
                    help="Commons and Internet Archive: also list CC BY-SA files (the episode must then set meta.allow_share_alike)")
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
    elif args.source == "archive":
        found = archive.search(args.query, limit=args.n, allow_share_alike=args.allow_share_alike,
                               any_collection=args.any_collection)
        if not found:
            sys.exit(f"[ERROR] Internet Archive: no film for '{args.query}' passes the licence and file checks")
        for it in found:
            size = f"{it.width}x{it.height}, {it.duration_s:.0f}s, {it.size / 1024 / 1024:.0f} MB"
            where = ", ".join(it.collections) + ("" if it.trusted else "  [open upload: the licence is the uploader's claim]")
            print(f"{it.title} — {it.author}, {it.date or 'n.d.'} ({size})\n    {it.license} | {it.page_url}\n"
                  f"    collection: {where}\n"
                  f"    file: {it.file_name}\n    source: {_source('archive_video', it.identifier)}")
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
