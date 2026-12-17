"""A plain disk cache for source adapters: API replies and downloaded files under .cache/<source>/.

A key (the request, never a secret) is hashed into the file name; files are written atomically, so an
interrupted run leaves no half file. Delete the folder to refresh.
"""
import hashlib
import json
import os
from collections.abc import Callable
from pathlib import Path


def path(root: Path, kind: str, key: str, suffix: str) -> Path:
    digest = hashlib.sha256(key.encode()).hexdigest()
    return root / kind / digest[:2] / f"{digest}{suffix}"


def write_atomic(dest: Path, data: bytes) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(f".{dest.name}.{os.getpid()}.tmp")
    tmp.write_bytes(data)
    tmp.replace(dest)


def cached_json(root: Path, kind: str, key: str, fetch: Callable[[], dict], offline: bool) -> dict | None:
    """The JSON reply stored under `key`, fetched once with `fetch()` and kept. Offline, None when not stored:
    the caller says so (never a silent guess)."""
    dest = path(root, kind, key, ".json")
    if dest.exists():
        return json.loads(dest.read_text(encoding="utf-8"))
    if offline:
        return None
    data = fetch()
    write_atomic(dest, json.dumps(data).encode())
    return data
