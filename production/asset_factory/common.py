"""Portable single-host paths and crash-safe coordination."""

import contextlib
import fcntl
import hashlib
import json
import os
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HOME = Path(os.getenv("F3_HOME", "~/.local/share/f3-factory")).expanduser().resolve()
if HOME.is_relative_to(ROOT):
    raise ValueError("F3_HOME must be outside the repository")
COMFY = HOME / "ComfyUI"
LOCK = json.loads((HERE / "models.lock.json").read_text())
WEIGHTS = LOCK["weights"]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def save(path, obj):
    atomic(
        path, json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False).encode()
    )


@contextlib.contextmanager
def lock(root):
    root.mkdir(parents=True, exist_ok=True)
    with (root / ".factory.lock").open("a") as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def weight(key):
    item = WEIGHTS[key]
    return COMFY / "models" / item["directory"] / Path(item["file"]).name
