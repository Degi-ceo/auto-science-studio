"""Sketchfab: downloadable 3D models (glTF binary) with their licence, for the blackfiles sets (PLAN.md §10 round 7).

    https://api.sketchfab.com/v3/search?type=models&downloadable=true&q=...
    https://api.sketchfab.com/v3/models/<uid>               model page: name, author, licence
    https://api.sketchfab.com/v3/models/<uid>/download      signed, short-lived file URLs (needs the token)

The token is SKETCHFAB_API_KEY (environment); it goes in the Authorization header only and is never printed.
Only CC0 and CC BY models are used. Any other licence (NC, ND, SA, Standard, Editorial) is an error, never a
skip: the scene asked for that model, so the build stops and says why.
The model reply and the .glb are kept in .cache/sketchfab/<uid>/, so a rebuild makes no request.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

from studio import config
from studio.sources import diskcache
from studio.sources.http import FetchError, get, get_json

API = "https://api.sketchfab.com/v3"
CACHE = config.CACHE_DIR / "sketchfab"
FILE_HOSTS = ("sketchfab-prod-media.s3.amazonaws.com", "media.sketchfab.com")
LICENSES = {"cc0": "CC0", "by": "CC BY 4.0"}     # slug -> what the credits say; nothing else is allowed
KEY_HELP = ("SKETCHFAB_API_KEY is not set: downloading a Sketchfab model needs an API token "
            "(sketchfab.com > Settings > Password & API). Add it as an environment secret, never in the repo.")
MIN_INTERVAL = 0.5


class ModelError(Exception):
    pass


@dataclass
class ModelRecord:
    """One downloaded 3D model, as the audit and the credits need it."""
    source: str           # "sketchfab" | "polyhaven"
    id: str
    title: str
    author: str
    license: str
    source_url: str
    path: str             # the file Blender imports (.glb or .gltf), absolute


def _headers() -> dict:
    key = os.environ.get("SKETCHFAB_API_KEY", "").strip()
    if not key:
        raise ModelError(KEY_HELP)
    return {"Authorization": f"Token {key}"}


def search(q: str, count: int = 12) -> list[dict]:
    """Downloadable models for a query: uid, name, author, licence slug, face count."""
    data = get_json(f"{API}/search", params={"type": "models", "downloadable": "true", "q": q, "count": count},
                    min_interval=MIN_INTERVAL)
    return [{"uid": m["uid"], "name": m["name"], "author": m["user"]["username"],
             "license": (m.get("license") or {}).get("slug", ""), "faces": m.get("faceCount")}
            for m in data.get("results", [])]


def license_problem(slug: str, uid: str) -> str | None:
    if slug in LICENSES:
        return None
    return (f"sketchfab {uid}: licence '{slug or 'none'}' is not allowed (only CC0 and CC BY; "
            "NC, ND, SA and store licences are refused)")


def info(uid: str, offline: bool = False) -> dict:
    data = diskcache.cached_json(CACHE, "model", uid, lambda: get_json(f"{API}/models/{uid}", min_interval=MIN_INTERVAL),
                                 offline)
    if data is None:
        raise ModelError(f"sketchfab {uid}: not in the cache and --offline was given")
    return data


def fetch(uid: str, offline: bool = False) -> ModelRecord:
    """The model's licence first (refused = error, nothing is downloaded), then its .glb, cached."""
    try:
        m = info(uid, offline)
    except FetchError as e:
        raise ModelError(f"sketchfab {uid}: {e}") from e
    slug = (m.get("license") or {}).get("slug", "")
    bad = license_problem(slug, uid)
    if bad:
        raise ModelError(bad)
    dest = CACHE / uid / "model.glb"
    if not dest.exists():
        if offline:
            raise ModelError(f"sketchfab {uid}: the model file is not in the cache and --offline was given")
        try:
            links = get_json(f"{API}/models/{uid}/download", headers=_headers(), min_interval=MIN_INTERVAL)
        except FetchError as e:
            raise ModelError(f"sketchfab {uid}: download links refused ({e})") from e
        glb = links.get("glb")
        if not glb:
            raise ModelError(f"sketchfab {uid}: no .glb in the download formats ({', '.join(links)})")
        host = glb["url"].split("/")[2]
        if host not in FILE_HOSTS:
            raise ModelError(f"sketchfab {uid}: file host {host} is not one we fetch from ({', '.join(FILE_HOSTS)})")
        try:
            data = get(glb["url"], timeout=300, min_interval=0).content
        except FetchError as e:
            raise ModelError(f"sketchfab {uid}: download failed ({str(e).split('?')[0]})") from e
        if data[:4] != b"glTF":
            raise ModelError(f"sketchfab {uid}: the download is not a glTF binary")
        diskcache.write_atomic(dest, data)
    (CACHE / uid / "license.json").write_text(json.dumps({"license": slug, "author": m["user"]["username"]}),
                                              encoding="utf-8")
    return ModelRecord(source="sketchfab", id=uid, title=m["name"],
                       author=m["user"]["username"], license=LICENSES[slug],
                       source_url=m.get("viewerUrl") or f"https://sketchfab.com/3d-models/{uid}", path=str(dest))


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser(description="Search Sketchfab for downloadable models (licence shown).")
    ap.add_argument("query")
    args = ap.parse_args()
    for r in search(args.query):
        ok = "ok " if r["license"] in LICENSES else "-- "
        print(f"{ok}{r['uid']}  {r['license']:<10} {r['faces'] or 0:>8}  {r['name']}  ({r['author']})")


if __name__ == "__main__":
    main()
