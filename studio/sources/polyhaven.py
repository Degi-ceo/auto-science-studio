"""Poly Haven: CC0 3D models (glTF with textures), no key (PLAN.md §10 round 7).

    https://api.polyhaven.com/assets?t=models     the catalogue
    https://api.polyhaven.com/info/<id>          name, authors
    https://api.polyhaven.com/files/<id>         file URLs per format and resolution

Everything on Poly Haven is CC0; the licence is still written into the record and the credits. Files go to
.cache/polyhaven/<id>/ (the .gltf, its .bin and 1k textures at the relative paths the .gltf names).
"""
from __future__ import annotations

from pathlib import PurePosixPath

from studio import config
from studio.sources import diskcache
from studio.sources.http import FetchError, get, get_json
from studio.sources.sketchfab import ModelError, ModelRecord

API = "https://api.polyhaven.com"
FILE_HOST = "dl.polyhaven.org"
CACHE = config.CACHE_DIR / "polyhaven"
LICENSE = "CC0"
RES = "1k"


def catalogue(offline: bool = False) -> dict:
    data = diskcache.cached_json(CACHE, "assets", "models", lambda: get_json(f"{API}/assets", params={"t": "models"}),
                                 offline)
    if data is None:
        raise ModelError("polyhaven: the catalogue is not in the cache and --offline was given")
    return data


def _safe_rel(rel: str, asset: str) -> PurePosixPath:
    p = PurePosixPath(rel)
    if p.is_absolute() or ".." in p.parts:
        raise ModelError(f"polyhaven {asset}: file path '{rel}' leaves the model folder")
    return p


def fetch(asset: str, offline: bool = False) -> ModelRecord:
    try:
        meta = diskcache.cached_json(CACHE, "info", asset, lambda: get_json(f"{API}/info/{asset}"), offline)
        files = diskcache.cached_json(CACHE, "files", asset, lambda: get_json(f"{API}/files/{asset}"), offline)
    except FetchError as e:
        raise ModelError(f"polyhaven {asset}: {e}") from e
    if meta is None or files is None:
        raise ModelError(f"polyhaven {asset}: not in the cache and --offline was given")
    if meta.get("type") != 2:
        raise ModelError(f"polyhaven {asset}: not a model (type {meta.get('type')})")
    try:
        g = files["gltf"][RES]["gltf"]
    except KeyError:
        raise ModelError(f"polyhaven {asset}: no {RES} glTF in its files")
    root = CACHE / asset
    main = root / PurePosixPath(g["url"]).name
    todo = [(main, g["url"])] + [(root / _safe_rel(rel, asset), f["url"]) for rel, f in g.get("include", {}).items()]
    for dest, url in todo:
        if dest.exists():
            continue
        if offline:
            raise ModelError(f"polyhaven {asset}: {dest.name} is not in the cache and --offline was given")
        if url.split("/")[2] != FILE_HOST:
            raise ModelError(f"polyhaven {asset}: file host {url.split('/')[2]} is not {FILE_HOST}")
        try:
            diskcache.write_atomic(dest, get(url, timeout=300, min_interval=0).content)
        except FetchError as e:
            raise ModelError(f"polyhaven {asset}: download failed ({e})") from e
    authors = ", ".join(meta.get("authors", {})) or "Poly Haven"
    return ModelRecord(source="polyhaven", id=asset, title=meta.get("name", asset), author=authors, license=LICENSE,
                       source_url=f"https://polyhaven.com/a/{asset}", path=str(main))
