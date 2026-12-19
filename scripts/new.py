#!/usr/bin/env python3
"""Scaffold a skill, agent, or command from the repository templates."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

KEBAB = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ROOT = Path(__file__).resolve().parent.parent


def title_case(name: str) -> str:
    return " ".join(part.capitalize() for part in name.split("-"))


def render(template: Path, values: dict[str, str]) -> str:
    text = template.read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def write(path: Path, content: str, force: bool) -> None:
    if path.exists() and not force:
        raise SystemExit(f"error: {path} already exists (use --force to overwrite)")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"created {path.relative_to(ROOT)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["skill", "agent", "command"])
    parser.add_argument("name", help="Lowercase kebab-case name")
    parser.add_argument(
        "--description",
        required=True,
        help="What it does and when to use it (shown before loading)",
    )
    parser.add_argument("--title", help="Display title (defaults to Title Case)")
    parser.add_argument("--argument-hint", default="", help="Command argument hint")
    parser.add_argument("--force", action="store_true", help="Overwrite existing files")
    parser.add_argument("--scripts", action="store_true", help="Create scripts/")
    parser.add_argument("--references", action="store_true", help="Create references/")
    parser.add_argument("--assets", action="store_true", help="Create assets/")
    args = parser.parse_args()

    if not KEBAB.match(args.name):
        print("error: name must be lowercase kebab-case (e.g. review-diff)")
        return 2

    description = args.description.strip()
    if len(description) < 20:
        print("error: description must be at least 20 characters")
        return 2

    values = {
        "NAME": args.name,
        "DESCRIPTION": description,
        "TITLE": args.title or title_case(args.name),
        "ARGUMENT_HINT": args.argument_hint,
    }

    if args.kind == "skill":
        target = ROOT / "skills" / args.name / "SKILL.md"
        content = render(ROOT / "templates" / "skill" / "SKILL.md", values)
        write(target, content, args.force)
        for flag, directory in (
            (args.scripts, "scripts"),
            (args.references, "references"),
            (args.assets, "assets"),
        ):
            if flag:
                (target.parent / directory).mkdir(parents=True, exist_ok=True)
                print(f"created {target.parent.relative_to(ROOT)}/{directory}/")
    elif args.kind == "agent":
        target = ROOT / "agents" / f"{args.name}.md"
        content = render(ROOT / "templates" / "agent" / "AGENT.md", values)
        write(target, content, args.force)
    else:
        target = ROOT / "commands" / f"{args.name}.md"
        content = render(ROOT / "templates" / "command" / "COMMAND.md", values)
        write(target, content, args.force)

    print("\nNext steps:")
    if args.kind == "agent":
        print(
            f"  add harness-only fields to agents/{args.name}.harness.json (optional)"
        )
    print("  python3 scripts/catalog.py")
    print(f"  python3 scripts/validate.py --strict")
    return 0


if __name__ == "__main__":
    sys.exit(main())
