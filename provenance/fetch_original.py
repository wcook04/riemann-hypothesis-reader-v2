#!/usr/bin/env python3
"""Download the exact author edition used for source coordinates in the reader."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent


def fetch_file(destination: Path, source: dict) -> None:
    expected = source["sha256"]
    if destination.exists():
        if hashlib.sha256(destination.read_bytes()).hexdigest() != expected:
            raise ValueError(f"{destination} already exists with different contents")
        print(f"Verified {destination}")
        return

    with urlopen(source["url"], timeout=60) as response:
        data = response.read(source["bytes"] + 1)
    if len(data) != source["bytes"] or hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Size or SHA-256 mismatch for {source['url']}")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=destination.parent, delete=False) as writer:
        temporary = Path(writer.name)
        try:
            writer.write(data)
            writer.flush()
            os.link(temporary, destination)
        except FileExistsError:
            if hashlib.sha256(destination.read_bytes()).hexdigest() != expected:
                raise ValueError(f"Conflicting file at {destination}")
        finally:
            temporary.unlink(missing_ok=True)
    print(f"Verified {destination}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE.parent / "build" / "reference" / "v1.5.7")
    args = parser.parse_args()
    files = json.loads((HERE / "sources.json").read_text())["reviewed_outline"]["files"]
    try:
        for extension, source in files.items():
            fetch_file(args.output / f"rh-outline.{extension}", source)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
