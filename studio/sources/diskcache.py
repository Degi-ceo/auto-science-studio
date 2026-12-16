"""A plain disk cache for source adapters: API replies and downloaded files under .cache/<source>/.

A key (the request, never a secret) is hashed into the file name; files are written atomically, so an
interrupted run leaves no half file. Delete the folder to refresh.
"""
import hashlib
import os
from pathlib import Path


def path(root: Path, kind: str, key: str, suffix: str) -> Path:
    digest = hashlib.sha256(key.encode()).hexdigest()
    return root / kind / digest[:2] / f"{digest}{suffix}"


def write_atomic(dest: Path, data: bytes) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(f".{dest.name}.{os.getpid()}.tmp")
    tmp.write_bytes(data)
    tmp.replace(dest)
