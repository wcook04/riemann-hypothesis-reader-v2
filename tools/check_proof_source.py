"""Compare the readable Lean project with its upstream Git tree, including file modes."""

import hashlib
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "2e133df63d7f4da6b3059c4195324f8e9187ba73"


def object_id(kind: str, content: bytes) -> bytes:
    return hashlib.sha1(f"{kind} {len(content)}\0".encode() + content).digest()


def tree(directory: Path) -> bytes:
    entries = []
    for path in directory.iterdir():
        if path.name == ".lake" and path.parent == ROOT / "lean":
            continue
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink: {path}")
        if path.is_dir():
            mode, digest, suffix = b"40000", tree(path), b"/"
        else:
            mode = b"100755" if path.stat().st_mode & stat.S_IXUSR else b"100644"
            digest, suffix = object_id("blob", path.read_bytes()), b""
        name = path.name.encode()
        entries.append((name + suffix, mode + b" " + name + b"\0" + digest))
    return object_id("tree", b"".join(entry for _, entry in sorted(entries)))


if __name__ == "__main__":
    actual = tree(ROOT / "lean").hex()
    if actual != UPSTREAM:
        sys.exit(f"Lean source differs from upstream: {actual} (expected {UPSTREAM})")
    print(f"Readable Lean project matches upstream Git tree {actual}.")
