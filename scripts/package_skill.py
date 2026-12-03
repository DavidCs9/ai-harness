#!/usr/bin/env python3
"""Package one skill directory as a distributable .skill zip archive."""

from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {".DS_Store", "__pycache__", ".git"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill", type=Path, help="Path to the skill directory")
    parser.add_argument("-o", "--output", type=Path, default=ROOT / "dist", help="Output directory")
    args = parser.parse_args()

    skill = args.skill.resolve()
    if not (skill / "SKILL.md").is_file():
        print(f"error: {skill} does not contain SKILL.md")
        return 2

    args.output.mkdir(parents=True, exist_ok=True)
    archive = args.output / f"{skill.name}.skill"

    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted(skill.rglob("*")):
            if any(part in SKIP for part in path.parts):
                continue
            if path.is_file():
                bundle.write(path, Path(skill.name) / path.relative_to(skill))

    print(f"wrote {archive} ({archive.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
