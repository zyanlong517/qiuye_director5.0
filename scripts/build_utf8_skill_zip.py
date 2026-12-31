#!/usr/bin/env python3
"""Build a clean cross-platform Skill ZIP with UTF-8 filename flags."""

from __future__ import annotations

import argparse
import os
import stat
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


EXCLUDED_PARTS = {"__MACOSX", "__pycache__", ".DS_Store"}


def should_skip(path: Path) -> bool:
    return any(part in EXCLUDED_PARTS or part.startswith("._") for part in path.parts) or path.suffix == ".pyc"


def add_file(archive: ZipFile, source: Path, arcname: str) -> None:
    info = ZipInfo.from_file(source, arcname=arcname)
    info.compress_type = ZIP_DEFLATED
    # ZipInfo automatically sets the UTF-8 flag when the archive name contains
    # non-ASCII characters. Preserve ordinary Unix permissions for scripts.
    mode = source.stat().st_mode
    info.external_attr = (stat.S_IMODE(mode) & 0xFFFF) << 16
    with source.open("rb") as handle:
        archive.writestr(info, handle.read())


def build(source: Path, output: Path) -> None:
    if not (source / "SKILL.md").is_file():
        raise SystemExit(f"SKILL.md not found at source root: {source}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(source.rglob("*")):
            relative = path.relative_to(source)
            if should_skip(relative) or not path.is_file():
                continue
            add_file(archive, path, relative.as_posix())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.source.resolve(), args.output.resolve())
    print(f"WROTE {args.output}")


if __name__ == "__main__":
    main()
