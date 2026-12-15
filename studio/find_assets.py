"""List image candidates with licences, for whoever writes the script.

    python -m studio.find_assets "Ambystoma mexicanum" --n 8
    python -m studio.find_assets --figures PMC12875611
"""
import argparse
import sys

from studio.sources import europepmc, wikimedia
from studio.sources.http import FetchError


def main() -> None:
    try:
        _run()
    except FetchError as e:
        sys.exit(f"[ERROR] {e}")


def _run() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query", nargs="?", help="Wikimedia Commons search query")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--figures", metavar="PMCID", help="list figure and video files of an open-access paper")
    ap.add_argument("--allow-share-alike", action="store_true",
                    help="also list CC BY-SA files (the episode must then set meta.allow_share_alike)")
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
    for f in wikimedia.search(args.query, args.n, allow_share_alike=args.allow_share_alike):
        print(f"{f.title}\n    {f.license} | {f.author[:60]} | {f.page_url}")


if __name__ == "__main__":
    main()
