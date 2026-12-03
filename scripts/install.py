#!/usr/bin/env python3
"""Link or copy canonical assets into a harness configuration directory.

Symlinks are the default so edits in this repository apply immediately.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BEGIN = "<!-- ai-harness:begin -->"
END = "<!-- ai-harness:end -->"
BLOCK_PATTERN = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END), re.DOTALL)

# Instruction file read by each harness at user scope and project scope.
INSTRUCTION_TARGETS: dict[str, dict[str, str]] = {
    "claude": {"user": "~/.claude/CLAUDE.md", "project": "CLAUDE.md"},
    "codex": {"user": "~/.codex/AGENTS.md", "project": "AGENTS.md"},
    "opencode": {"user": "~/.config/opencode/AGENTS.md", "project": "AGENTS.md"},
    "agents": {"user": "~/.agents/AGENTS.md", "project": "AGENTS.md"},
}

# kind -> subdirectory under the harness root. None means unsupported.
HARNESSES: dict[str, dict[str, object]] = {
    "claude": {
        "user_root": "~/.claude",
        "project_root": ".claude",
        "map": {"skills": "skills", "agents": "agents", "commands": "commands"},
    },
    "codex": {
        "user_root": "~/.agents",
        "project_root": ".agents",
        "map": {"skills": "skills"},
        # Codex prompts are user-level only and live outside the skills root.
        "overrides": {"commands": "~/.codex/prompts"},
    },
    "opencode": {
        "user_root": "~/.config/opencode",
        "project_root": ".opencode",
        "map": {"skills": "skills", "agents": "agent", "commands": "command"},
    },
    "agents": {
        "user_root": "~/.agents",
        "project_root": ".agents",
        "map": {"skills": "skills"},
    },
}

JUNK = {".DS_Store", "__pycache__", ".git"}


def expand(path: str) -> Path:
    return Path(os.path.expanduser(path)).resolve()


def sources_for(kind: str, only: set[str]) -> list[Path]:
    base = ROOT / kind
    if kind == "skills":
        items = [path for path in sorted(base.iterdir()) if path.is_dir()]
    else:
        items = [
            path
            for path in sorted(base.glob("*.md"))
            if path.name.lower() != "readme.md"
        ]
    if only:
        items = [path for path in items if path.stem in only]
    return items


def target_for(base: Path, kind: str, source: Path, mapped: str) -> Path:
    return base / mapped / source.name


def same_target(destination: Path, source: Path) -> bool:
    return destination.is_symlink() and destination.resolve() == source.resolve()


def place(source: Path, destination: Path, copy: bool, force: bool, dry: bool) -> str:
    if same_target(destination, source):
        return "unchanged"

    if destination.exists() or destination.is_symlink():
        if destination.is_dir() and not destination.is_symlink():
            return "refused (destination is a real directory; remove it manually)"
        if not force:
            return "skipped (exists; use --force)"
        if not dry:
            destination.unlink()

    action = "copy" if copy else "link"
    if dry:
        return f"would {action}"

    destination.parent.mkdir(parents=True, exist_ok=True)
    if copy:
        if source.is_dir():
            shutil.copytree(source, destination, ignore=shutil.ignore_patterns(*JUNK))
        else:
            shutil.copy2(source, destination)
    else:
        os.symlink(source, destination)
    return "copied" if copy else "linked"


def rule_files(only: set[str]) -> list[Path]:
    files = sorted((ROOT / "rules").glob("*.md"))
    return [
        path
        for path in files
        if path.stem.lower() != "readme" and (not only or path.stem in only)
    ]


def compose_rules(only: set[str]) -> str:
    files = rule_files(only)
    if not files:
        raise SystemExit("error: no rules selected; check --only")
    body = "\n\n".join(path.read_text(encoding="utf-8").strip() for path in files)
    return (
        f"{BEGIN}\n"
        "<!-- Managed by ai-harness. Edit rules/ and re-run scripts/install.py. -->\n\n"
        f"{body}\n"
        f"{END}\n"
    )


def merge_instructions(existing: str, block: str) -> tuple[str, str]:
    matches = list(BLOCK_PATTERN.finditer(existing))
    if matches:
        first = True

        def replace(_: re.Match[str]) -> str:
            nonlocal first
            if first:
                first = False
                return block.rstrip("\n")
            return ""

        merged = BLOCK_PATTERN.sub(replace, existing)
        return (merged if merged.endswith("\n") else merged + "\n"), "updated"
    prefix = existing.rstrip("\n")
    merged = (prefix + "\n\n" if prefix else "") + block
    return merged, "created" if not existing else "appended"


def install_rules(
    harness: str,
    scope: str,
    project_root: Path,
    only: set[str],
    dry_run: bool,
    check: bool,
) -> bool:
    block = compose_rules(only)
    relative = INSTRUCTION_TARGETS[harness][scope]
    target = expand(relative) if scope == "user" else (project_root / relative).resolve()
    existing = target.read_text(encoding="utf-8") if target.is_file() else ""

    if check:
        matches = list(BLOCK_PATTERN.finditer(existing))
        current = len(matches) == 1 and matches[0].group(0).strip() == block.strip()
        if not current:
            print(f"rules: stale or missing managed block in {target}")
            return False
        print(f"rules: current in {target}")
        return True

    merged, status = merge_instructions(existing, block)
    if existing == merged:
        print(f"rules: unchanged ({target})")
        return True
    if dry_run:
        count = len(block.splitlines())
        print(f"rules: would {status} ({count} managed lines) in {target}")
        return True

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(merged, encoding="utf-8")
    print(f"rules: {status} ({target})")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--harness", required=True, choices=sorted(HARNESSES))
    parser.add_argument("--scope", choices=["user", "project"], default="user")
    parser.add_argument(
        "--kind",
        action="append",
        choices=["skills", "agents", "commands", "rules"],
        help="Asset kind to install (repeatable; default: skills, agents, commands)",
    )
    parser.add_argument("--only", help="Comma-separated names to install")
    parser.add_argument("--project-root", default=".", help="Project root for project scope")
    parser.add_argument("--copy", action="store_true", help="Copy instead of symlinking")
    parser.add_argument("--force", action="store_true", help="Replace existing files or symlinks")
    parser.add_argument("--dry-run", action="store_true", help="Show actions without writing")
    parser.add_argument(
        "--check",
        action="store_true",
        help="With --kind rules, fail if the managed block is missing or stale",
    )
    args = parser.parse_args()

    spec = HARNESSES[args.harness]
    mapping: dict[str, str] = spec["map"]  # type: ignore[assignment]
    overrides: dict[str, str] = spec.get("overrides", {})  # type: ignore[assignment]

    if args.scope == "user":
        base = expand(str(spec["user_root"]))
    else:
        base = (Path(args.project_root).resolve() / str(spec["project_root"])).resolve()

    kinds = args.kind or ["skills", "agents", "commands"]
    only = {name.strip() for name in (args.only or "").split(",") if name.strip()}

    if args.check and "rules" not in kinds:
        parser.error("--check requires --kind rules")

    print(f"harness: {args.harness} ({args.scope}) -> {base}")
    print(f"mode: {'copy' if args.copy else 'symlink'}{' (dry run)' if args.dry_run else ''}")

    total = 0
    check_ok = True
    for kind in kinds:
        if kind == "rules":
            check_ok = install_rules(
                args.harness,
                args.scope,
                Path(args.project_root).resolve(),
                only,
                args.dry_run,
                args.check,
            ) and check_ok
            continue

        if kind in overrides and args.scope == "user":
            destination_base = expand(overrides[kind])
            mapped = ""
        elif kind in mapping:
            destination_base = base
            mapped = mapping[kind]
        else:
            print(f"{kind}: not supported by {args.harness}; skipping")
            continue

        sources = sources_for(kind, only)
        if not sources:
            print(f"{kind}: nothing to install")
            continue

        for source in sources:
            destination = target_for(destination_base, kind, source, mapped)
            result = place(source, destination, args.copy, args.force, args.dry_run)
            total += 1
            print(f"  {kind}/{source.name}: {result}")

    print(f"{total} item(s) processed")
    return 0 if check_ok else 1


if __name__ == "__main__":
    sys.exit(main())
