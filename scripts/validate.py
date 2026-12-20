#!/usr/bin/env python3
"""Validate canonical skills, agents, commands, rules, and MCP examples.

Stdlib only. Exits non-zero when an error is found; --strict turns warnings
into failures so CI stays clean.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

if __package__:
    from .rule_metadata import read_rule
else:
    from rule_metadata import read_rule

KEBAB = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PLACEHOLDER = re.compile(r"\{\{[A-Z0-9_]+\}\}|__[A-Z][A-Z0-9_]+__")
RESOURCE = re.compile(r"(?<![\w/])((?:references|scripts|assets)/[A-Za-z0-9._/-]+)")

SKILL_DESC_MAX = 1024
AGENT_DESC_MAX = 1024
COMMAND_DESC_MAX = 1024
BODY_LINE_SOFT_MAX = 500

SKILL_ALLOWED = {
    "SKILL.md",
    "scripts",
    "references",
    "assets",
    "evals",
    "agents",
    "README.md",
}
AGENT_ALLOWED_EXTRA = {"README.md"}
AGENT_OVERRIDES_SUFFIX = ".harness.json"
AGENT_HARNESSES = {"claude", "opencode", "codex"}


class Report:
    def __init__(self) -> None:
        self.errors: list[tuple[str, str]] = []
        self.warnings: list[tuple[str, str]] = []
        self.validated = 0

    def error(self, where: str, message: str) -> None:
        self.errors.append((where, message))

    def warn(self, where: str, message: str) -> None:
        self.warnings.append((where, message))

    def ok(self) -> None:
        self.validated += 1

    @property
    def failed(self) -> bool:
        return bool(self.errors)

    def render(self, strict: bool) -> str:
        lines = []
        for where, message in self.errors:
            lines.append(f"  error  {where}: {message}")
        for where, message in self.warnings:
            prefix = "error" if strict else "warn "
            lines.append(f"  {prefix}  {where}: {message}")
        return "\n".join(lines)


def split_frontmatter(text: str) -> tuple[str | None, str]:
    """Return (frontmatter, body). Missing or unclosed frontmatter -> (None, text)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return "\n".join(lines[1:index]), "\n".join(lines[index + 1 :])
    return None, text


def parse_scalars(frontmatter: str) -> dict[str, str]:
    """Parse top-level scalar keys. Nested maps and lists are ignored."""
    data: dict[str, str] = {}
    lines = frontmatter.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or line[:1].isspace():
            index += 1
            continue
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not match:
            index += 1
            continue
        key, value = match.group(1), match.group(2).strip()
        if value in {"|", ">", "|-", ">-", "|+", ">+"}:
            block: list[str] = []
            index += 1
            while index < len(lines):
                candidate = lines[index]
                if candidate.strip() and not candidate[:1].isspace():
                    break
                block.append(candidate.strip())
                index += 1
            joiner = "\n" if value.startswith("|") else " "
            data[key] = joiner.join(part for part in block if part)
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        data[key] = value
        index += 1
    return data


def check_placeholders(report: Report, where: str, text: str) -> None:
    found = sorted({match.group(0) for match in PLACEHOLDER.finditer(text)})
    if found:
        report.error(where, f"unreplaced template placeholder(s): {', '.join(found)}")


def require_description(
    report: Report, where: str, data: dict[str, str], maximum: int
) -> None:
    description = data.get("description", "").strip()
    if not description:
        report.error(where, "missing required 'description' frontmatter")
        return
    if len(description) < 20:
        report.warn(where, f"description is only {len(description)} characters")
    if len(description) > maximum:
        report.error(
            where,
            f"description is {len(description)} characters (max {maximum})",
        )


def check_name(report: Report, where: str, data: dict[str, str], expected: str) -> None:
    name = data.get("name", "").strip()
    if not name:
        report.error(where, "missing required 'name' frontmatter")
        return
    if not KEBAB.match(name):
        report.error(where, f"name '{name}' is not lowercase kebab-case")
    if len(name) > 64:
        report.error(where, f"name is {len(name)} characters (max 64)")
    if name != expected:
        report.error(where, f"name '{name}' does not match '{expected}'")


def check_body(report: Report, where: str, body: str, warn_over: int = 0) -> None:
    if not body.strip():
        report.error(where, "body is empty")
        return
    line_count = len(body.strip().splitlines())
    if warn_over and line_count > warn_over:
        report.warn(
            where,
            f"body is {line_count} lines; consider moving detail into references/",
        )


def validate_skill(report: Report, skill_dir: Path) -> None:
    where = f"skills/{skill_dir.name}"
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        report.error(where, "directory has no SKILL.md")
        return

    text = skill_file.read_text(encoding="utf-8")
    frontmatter, body = split_frontmatter(text)
    if frontmatter is None:
        report.error(where, "SKILL.md must start with '---' frontmatter")
        return

    data = parse_scalars(frontmatter)
    check_name(report, where, data, skill_dir.name)
    require_description(report, where, data, SKILL_DESC_MAX)
    check_body(report, where, body, warn_over=BODY_LINE_SOFT_MAX)
    check_placeholders(report, where, text)

    for match in RESOURCE.finditer(body):
        reference = match.group(1).rstrip(".,;:)]}")
        if "{{" in reference:
            continue
        if not (skill_dir / reference).exists():
            report.warn(where, f"referenced path does not exist: {reference}")

    evals = skill_dir / "evals" / "evals.json"
    if evals.is_file():
        try:
            json.loads(evals.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            report.error(where, f"evals/evals.json is invalid JSON: {error}")

    for entry in skill_dir.iterdir():
        if entry.name.startswith("."):
            continue
        if entry.name not in SKILL_ALLOWED and entry.name != "LICENSE":
            report.warn(where, f"unexpected entry in skill directory: {entry.name}")

    report.ok()


def validate_frontmatter_file(
    report: Report, path: Path, kind: str, description_max: int
) -> None:
    where = f"{kind}s/{path.name}"
    text = path.read_text(encoding="utf-8")
    frontmatter, body = split_frontmatter(text)
    if frontmatter is None:
        report.error(where, "must start with '---' frontmatter")
        return

    data = parse_scalars(frontmatter)
    if kind == "agent":
        check_name(report, where, data, path.stem)
    require_description(report, where, data, description_max)
    check_body(report, where, body, warn_over=BODY_LINE_SOFT_MAX)
    check_placeholders(report, where, text)
    report.ok()


def validate_agent_overrides(report: Report, root: Path) -> None:
    directory = root / "agents"
    if not directory.is_dir():
        return
    for path in sorted(directory.glob(f"*{AGENT_OVERRIDES_SUFFIX}")):
        where = f"agents/{path.name}"
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            report.error(where, f"invalid JSON: {error}")
            continue
        if not isinstance(data, dict):
            report.error(where, "top-level value must be an object")
            continue

        stem = path.name[: -len(AGENT_OVERRIDES_SUFFIX)]
        if not (directory / f"{stem}.md").is_file():
            report.error(where, f"no matching agent file: agents/{stem}.md")

        unknown = sorted(set(data) - AGENT_HARNESSES)
        if unknown:
            report.error(where, f"unknown harness key(s): {', '.join(unknown)}")

        for harness, fields in data.items():
            if harness not in AGENT_HARNESSES:
                continue
            if not isinstance(fields, dict):
                report.error(where, f"'{harness}' must be an object")
                continue
            reserved = sorted({"name", "description"} & set(fields))
            if reserved:
                report.error(
                    where,
                    f"{harness} must not set {', '.join(reserved)}; "
                    "edit the canonical agent",
                )
            if harness == "claude":
                tools = fields.get("tools")
                if tools is not None and not isinstance(tools, (str, list)):
                    report.error(where, "claude.tools must be a string or list")
            elif harness == "opencode":
                mode = fields.get("mode")
                if mode is not None and mode not in {"primary", "subagent", "all"}:
                    report.error(
                        where, "opencode.mode must be primary, subagent, or all"
                    )
                permissions = fields.get("permissions")
                if permissions is not None:
                    if not isinstance(permissions, list):
                        report.error(where, "opencode.permissions must be a list")
                    else:
                        for index, rule in enumerate(permissions):
                            prefix = f"opencode.permissions[{index}]"
                            if not isinstance(rule, dict):
                                report.error(where, f"{prefix} must be an object")
                                continue
                            for key in ("action", "resource", "effect"):
                                value = rule.get(key)
                                if not isinstance(value, str) or not value:
                                    report.error(
                                        where, f"{prefix}.{key} must be a non-empty string"
                                    )
                            if rule.get("effect") not in {"allow", "ask", "deny"}:
                                report.error(
                                    where,
                                    f"{prefix}.effect must be allow, ask, or deny",
                                )
            elif harness == "codex":
                features = fields.get("features")
                if features is not None:
                    if not isinstance(features, dict):
                        report.error(where, "codex.features must be an object")
                    else:
                        for key, value in features.items():
                            if not isinstance(value, bool):
                                report.error(
                                    where, f"codex.features.{key} must be a boolean"
                                )
        report.ok()


def validate_rule(report: Report, path: Path) -> None:
    where = f"rules/{path.name}"
    try:
        rule = read_rule(path)
    except (OSError, ValueError) as error:
        report.error(where, str(error).removeprefix(f"{path}: "))
        return
    check_placeholders(report, where, rule.body)
    report.ok()


def validate_mcp(report: Report, root: Path) -> None:
    base = root / "mcp"
    if not base.is_dir():
        return

    for path in sorted(base.rglob("*.json")):
        where = f"mcp/{path.relative_to(base)}"
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            report.error(where, f"invalid JSON: {error}")
            continue
        report.ok()

    try:
        import tomllib
    except ImportError:
        return

    for path in sorted(base.rglob("*.toml")):
        where = f"mcp/{path.relative_to(base)}"
        try:
            tomllib.loads(path.read_text(encoding="utf-8"))
        except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
            report.error(where, f"invalid TOML: {error}")
            continue
        report.ok()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root (default: parent of scripts/)",
    )
    parser.add_argument(
        "--strict", action="store_true", help="Treat warnings as failures"
    )
    args = parser.parse_args()

    root = args.root.resolve()
    if not (root / "skills").is_dir():
        print(f"error: {root} does not look like an ai-harness repository")
        return 2

    report = Report()

    for skill_dir in sorted((root / "skills").iterdir()):
        if skill_dir.is_dir() and not skill_dir.name.startswith("."):
            validate_skill(report, skill_dir)

    for kind in ("agents", "commands"):
        directory = root / kind
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.md")):
            if path.name.lower() == "readme.md":
                continue
            validate_frontmatter_file(report, path, kind[:-1], AGENT_DESC_MAX)

    validate_agent_overrides(report, root)

    rules = root / "rules"
    if rules.is_dir():
        for path in sorted(rules.glob("*.md")):
            if path.name.lower() != "readme.md":
                validate_rule(report, path)

    validate_mcp(report, root)

    failed = report.failed or (args.strict and bool(report.warnings))
    status = "failed" if failed else "passed"
    print(f"Validated {report.validated} file(s) in {root}: {status}")
    if report.errors or report.warnings:
        print(report.render(args.strict))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
