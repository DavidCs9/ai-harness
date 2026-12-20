"""Read the small flat YAML header shared by rule consumers."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class Rule:
    name: str
    version: str
    created: str
    updated: str
    body: str


def read_rule(path: Path) -> Rule:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        raise ValueError(f"{path}: expected UTF-8") from error
    match = re.match(r"\A---\n(.*?)\n---(?:\n|\Z)", text, re.DOTALL)
    if not match:
        raise ValueError(f"{path}: expected rule frontmatter between --- lines")

    fields = {}
    for line in match[1].splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        pair = re.fullmatch(r"""(version|created|updated): +(['"]?)([^'"\s]+)\2 *""", line)
        if not pair:
            raise ValueError(f"{path}: invalid metadata line {line!r}")
        key, _, value = pair.groups()
        if key in fields:
            raise ValueError(f"{path}: duplicate {key}")
        fields[key] = value

    version = fields.get("version", "")
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version):
        raise ValueError(f"{path}: expected version X.Y.Z without leading zeros")
    for key in ("created", "updated"):
        value = fields.get(key, "")
        try:
            if date.fromisoformat(value).isoformat() != value:
                raise ValueError
        except ValueError as error:
            raise ValueError(f"{path}: expected a valid {key} date (YYYY-MM-DD)") from error
    if fields["updated"] < fields["created"]:
        raise ValueError(f"{path}: updated precedes created")

    body = text[match.end():].strip()
    if not re.match(r"# +\S", body) or not any(
        line.strip() and not line.lstrip().startswith("#") for line in body.splitlines()[1:]
    ):
        raise ValueError(f"{path}: expected a heading and rule content")
    return Rule(path.stem, version, fields["created"], fields["updated"], body)
