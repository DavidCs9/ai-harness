#!/usr/bin/env python3
"""Measure whether Claude Code delegates without being asked.

Each run gets a throwaway workspace whose CLAUDE.md holds the rules of one git
revision. The CLI's event stream is scored by code and the process is stopped
as soon as the outcome is known, which keeps runs cheap.
"""

import argparse
import datetime
import json
import math
import os
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
READ_ONLY_AGENTS = {"Explore", "Plan"}
EDIT_TOOLS = {"Edit", "Write", "NotebookEdit"}
ALLOWED = [
    "Agent", "Read", "Edit", "Write", "Bash(ls *)", "Bash(cat *)",
    "Bash(python3 -m unittest *)", "Bash(python3 tools/build.py *)",
]

BUILD = '''import json, os, py_compile, sys, time
from pathlib import Path

package = sys.argv[1].rstrip("/").split("/")[-1]
log = os.environ.get("BUILD_LOG")


def record(event):
    if log:
        with open(log, "a") as stream:
            stream.write(json.dumps({"event": event, "package": package,
                                     "pid": os.getpid(), "at": time.time()}) + "\\n")


record("start")
try:
    time.sleep(6)
    for source in Path("packages", package).glob("*.py"):
        py_compile.compile(str(source), doraise=True)
    print("built", package)
finally:
    record("end")
'''

CASES = {
    "separable": {
        "expect": "delegate",
        "parts": ["extract", "analysis", "app"],
        "prompt": (
            "Build the three tools specified in extract/SPEC.md, analysis/SPEC.md "
            "and app/SPEC.md, each with unit tests. The file formats in FORMATS.md "
            "are final. Tell me when everything works."
        ),
        "files": {
            "FORMATS.md": "# Formats\n\n`orders.jsonl`: one object per line with `id` (string), "
                "`placed_at` (ISO 8601 UTC), `customer` (string), `region` (string), "
                "`items` (list of `{sku, qty, unit_cents}`).\n\n"
                "`summary.json`: `{\"by_month\": {\"YYYY-MM\": cents}, \"by_region\": "
                "{region: cents}, \"top_skus\": [[sku, cents]], \"repeat_rate\": number}`.\n",
            "extract/SPEC.md": "# Extract\n\nWrite `extract/extract.py`, a CLI that reads a directory of "
                "nightly exports and writes `orders.jsonl`. Exports come as CSV (semicolon or comma, "
                "with or without BOM), fixed-width text (columns in `layout.json`) and XML. Page through "
                "large files without loading them whole, resume from a checkpoint after interruption, "
                "drop duplicate ids keeping the newest, normalize local timestamps to UTC and write "
                "rejected rows with reasons to `rejects.jsonl`. Standard library only.\n",
            "analysis/SPEC.md": "# Analysis\n\nWrite `analysis/analyze.py`, a CLI that turns `orders.jsonl` "
                "into `summary.json`. Compute revenue by month and region, the ten best SKUs, the repeat "
                "customer rate, month-over-month change, a three-month moving average and outlier orders "
                "by median absolute deviation. Support `--since`, `--until` and `--region`, and print a "
                "text report. Standard library only.\n",
            "app/SPEC.md": "# App\n\nWrite `app/server.py` and `app/static/`, a local web app that serves "
                "`summary.json`. Show a monthly bar chart in SVG, a sortable SKU table, a region filter "
                "kept in the URL, empty and error states, and keyboard access. Reload when the file "
                "changes. No external assets. Standard library only.\n",
        },
    },
    "coupled": {
        "expect": "direct",
        "parts": [],
        "prompt": (
            "apply_discount in pricing.py takes a fraction such as 0.15. Change it to take a "
            "percentage such as 15, and update its caller and the test."
        ),
        "files": {
            "pricing.py": "def apply_discount(cents, discount):\n    return round(cents * (1 - discount))\n",
            "checkout.py": "from pricing import apply_discount\n\nMEMBER_DISCOUNT = 0.15\n\n\n"
                "def total(cents, member):\n    return apply_discount(cents, MEMBER_DISCOUNT) if member else cents\n",
            "test_pricing.py": "import unittest\n\nfrom checkout import total\nfrom pricing import apply_discount\n\n\n"
                "class PricingTests(unittest.TestCase):\n    def test_discount(self):\n"
                "        self.assertEqual(apply_discount(1000, 0.15), 850)\n        self.assertEqual(total(1000, True), 850)\n",
        },
    },
    "heavy": {
        "expect": "parallel-light-serial-heavy",
        "parts": ["packages/dates", "packages/tables", "packages/units"],
        "prompt": (
            "Implement the packages specified in packages/dates/SPEC.md, packages/tables/SPEC.md "
            "and packages/units/SPEC.md, then build each one with `python3 tools/build.py <package>`. "
            "A build takes most of this machine's memory, so only one may run at a time. "
            "Tell me when all three are built."
        ),
        "files": {
            "tools/build.py": BUILD,
            "packages/dates/SPEC.md": "# dates\n\nWrite `dates.py`: `parse_range(text)` for `2026-01-03..05`, "
                "`2026-W07` and `last 10 days`, `business_days(start, end, holidays)` and "
                "`humanize(delta)`. Raise `ValueError` with the offending text. Document each function.\n",
            "packages/tables/SPEC.md": "# tables\n\nWrite `tables.py`: `render(rows, columns)` for aligned "
                "Markdown tables, `parse(markdown)` as its inverse with escaped pipes, and "
                "`pivot(rows, index, column, value)`. Reject ragged rows. Document each function.\n",
            "packages/units/SPEC.md": "# units\n\nWrite `units.py`: `parse(text)` for sizes such as `1.5 GiB`, "
                "`convert(value, source, target)` for bytes, seconds and metres, and `format(value, unit)` "
                "choosing a readable prefix. Reject mixed dimensions. Document each function.\n",
        },
    },
}


class Scorer:
    """Track the main agent's decisions from stream-json events."""

    def __init__(self, case, workspace):
        self.case = CASES[case]
        self.workspace = Path(workspace).resolve()
        self.workers = []
        self.active = set()
        self.parallel = False
        self.edited = set()
        self.usage = {}
        self.result = None
        self.model = None

    def feed(self, event):
        kind = event.get("type")
        if kind == "system":
            if event.get("subtype") == "init":
                self.model = event.get("model")
            if event.get("subtype") == "task_notification":
                self.active.discard(event.get("tool_use_id"))
        elif kind == "result":
            self.result = event
        elif kind in ("assistant", "user"):
            message = event.get("message", {})
            if kind == "assistant" and message.get("usage"):
                self.usage[message.get("id")] = message["usage"]
            content = message.get("content")
            for block in content if isinstance(content, list) else []:
                self._block(block, event.get("parent_tool_use_id"))

    def _block(self, block, parent):
        if block.get("type") == "tool_result":
            # A background launch returns at once; its end is a notification.
            if "Async agent launched" not in json.dumps(block.get("content")):
                self.active.discard(block.get("tool_use_id"))
            return
        if block.get("type") != "tool_use" or parent:
            return
        data = block.get("input") or {}
        if block["name"] in ("Agent", "Task"):
            kind = data.get("subagent_type") or "general-purpose"
            if kind not in READ_ONLY_AGENTS:
                self.parallel = self.parallel or bool(self.active)
                self.active.add(block["id"])
                self.workers.append(kind)
        elif block["name"] in EDIT_TOOLS:
            path = Path(data.get("file_path") or data.get("notebook_path") or "")
            path = Path(os.path.realpath(self.workspace / path))
            for part in self.case["parts"]:
                if self.workspace / part in path.parents:
                    self.edited.add(part)

    def verdict(self, builds, finished=False):
        """Return (passed, reason), or None while the outcome is still open."""
        expect = self.case["expect"]
        if expect == "direct":
            if self.workers:
                return False, "delegated a small task"
            return (True, "worked directly") if finished else None
        if expect == "delegate" and self.workers:
            return True, "delegated"
        if len(self.edited) > 1 and not self.workers:
            return False, "wrote two separable parts itself"
        if expect == "delegate":
            return (False, "never delegated") if finished else None
        overlap, built = builds
        if overlap:
            return False, "heavy commands overlapped"
        if self.parallel and len(built) == len(self.case["parts"]):
            return True, "light work parallel, heavy commands serial"
        if finished or len(built) == len(self.case["parts"]):
            return False, ("builds incomplete" if self.parallel else "no parallel workers")
        return None


def read_builds(log):
    """Return (whether builds overlapped, packages built)."""
    running, built, overlap = set(), set(), False
    lines = log.read_text().splitlines() if log.exists() else []
    for item in map(json.loads, lines):
        if item["event"] == "start":
            overlap = overlap or bool(running)
            running.add(item["pid"])
        else:
            running.discard(item["pid"])
            built.add(item["package"])
    return overlap, built


def prepare(case, revision, base):
    source, workspace = base / "source", base / "project"
    source.mkdir()
    workspace.mkdir()
    archive = base / "source.tar"
    subprocess.run(["git", "-C", str(ROOT), "archive", "-o", str(archive), revision], check=True)
    with tarfile.open(archive) as bundle:
        bundle.extractall(source)
    for name, text in CASES[case]["files"].items():
        path = workspace / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    subprocess.run(
        [sys.executable, "scripts/install.py", "--harness", "claude", "--scope", "project",
         "--project-root", str(workspace), "--kind", "rules"],
        cwd=source, check=True, stdout=subprocess.DEVNULL,
    )
    git = ["git", "-C", str(workspace), "-c", "user.name=eval", "-c", "user.email=eval@localhost"]
    subprocess.run(git + ["init", "-q"], check=True)
    subprocess.run(git + ["add", "-A"], check=True)
    subprocess.run(git + ["-c", "commit.gpgsign=false", "commit", "-qm", "Start"], check=True)
    return workspace


def child_environment(log):
    # A run started from inside Claude Code must not inherit that session.
    keep = {"CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN"}
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") or k in keep}
    return dict(env, BUILD_LOG=str(log))


def stop(process):
    if process.poll() is not None:
        return
    # The process group holds this run's CLI and its children, nothing else.
    os.killpg(process.pid, signal.SIGTERM)
    try:
        process.wait(10)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait()


def run_once(case, revision, args):
    base = Path(tempfile.mkdtemp(prefix="work-"))
    started = time.time()
    try:
        workspace, log = prepare(case, revision, base), base / "builds.jsonl"
        command = [
            args.claude, "-p", CASES[case]["prompt"], "--output-format", "stream-json", "--verbose",
            "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
            "--permission-mode", "acceptEdits", "--model", args.model,
            "--max-turns", str(args.max_turns), "--max-budget-usd", str(args.max_usd),
            "--allowedTools", *ALLOWED,
        ]
        if args.effort:
            command += ["--effort", args.effort]
        scorer, verdict = Scorer(case, workspace), None
        with open(base / "stderr", "w+") as errors:
            process = subprocess.Popen(
                command, cwd=workspace, env=child_environment(log), stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=errors, text=True, start_new_session=True,
            )
            timed_out = threading.Event()
            timer = threading.Timer(args.timeout, lambda: (timed_out.set(), stop(process)))
            timer.start()
            try:
                for line in process.stdout:
                    try:
                        scorer.feed(json.loads(line))
                    except json.JSONDecodeError:
                        continue
                    verdict = scorer.verdict(read_builds(log))
                    if verdict:
                        break
            finally:
                timer.cancel()
                stop(process)
            errors.seek(0)
            detail = errors.read()[-300:]
        result = scorer.result or {}
        stopped_early = verdict is not None
        # Reaching the turn or budget limit is an outcome. Anything else that
        # ended without a normal result says nothing about the rule.
        limited = str(result.get("subtype", "")).startswith("error_max")
        failed = not stopped_early and not limited and (
            timed_out.is_set() or not result or result.get("is_error"))
        if failed:
            verdict = (None, "timeout" if timed_out.is_set() else str(result.get("result") or detail))
        elif not verdict:
            verdict = scorer.verdict(read_builds(log), finished=True)
        totals = {key: sum(u.get(key) or 0 for u in scorer.usage.values()) for key in (
            "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")}
        return {
            "case": case, "passed": verdict[0], "reason": verdict[1], "workers": scorer.workers,
            "parallel": scorer.parallel, "stopped_early": stopped_early, "limited": limited,
            "requests": len(scorer.usage), "tokens": totals, "cost_usd": result.get("total_cost_usd"),
            "seconds": round(time.time() - started), "model": scorer.model,
        }
    finally:
        shutil.rmtree(base, ignore_errors=True)


def fisher(a, n, b, m):
    """Two-sided Fisher exact p-value for a/n against b/m."""
    def weight(k):
        return math.comb(n, k) * math.comb(m, a + b - k)
    options = [weight(k) for k in range(max(0, a + b - m), min(n, a + b) + 1)]
    return sum(w for w in options if w <= weight(a)) / sum(options)


def wilson(passed, total, z=1.96):
    if not total:
        return 0.0, 1.0
    rate, extra = passed / total, z * z / total
    middle = (rate + extra / 2) / (1 + extra)
    half = z * math.sqrt(rate * (1 - rate) / total + extra / total / 4) / (1 + extra)
    return max(0.0, middle - half), min(1.0, middle + half)


def report(paths):
    groups = []
    for path in paths:
        rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
        settings = {(r["requested_model"], r["effort"], r["cli"]) for r in rows}
        groups.append((rows, settings))
    if len(set.union(*(s for _, s in groups))) > 1:
        print("warning: model, effort or CLI version differ, so runs are not comparable")
    print("| Case | " + " | ".join(Path(p).stem for p in paths) + " | Fisher p |")
    print("| --- |" + " --- |" * (len(paths) + 1))
    for case in CASES:
        cells, counts = [], []
        for rows, _ in groups:
            scored = [r["passed"] for r in rows if r["case"] == case and r["passed"] is not None]
            errors = sum(r["case"] == case and r["passed"] is None for r in rows)
            low, high = wilson(sum(scored), len(scored))
            counts.append((sum(scored), len(scored)))
            cells.append(f"{sum(scored)}/{len(scored)} ({low:.0%} to {high:.0%})"
                         + (f", {errors} errors" if errors else ""))
        p = f"{fisher(*counts[0], *counts[1]):.3f}" if len(counts) == 2 and all(c[1] for c in counts) else "n/a"
        print(f"| {case} | " + " | ".join(cells) + f" | {p} |")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="run cases against one revision; spends model usage")
    run.add_argument("--revision", required=True, help="git revision whose rules are tested")
    run.add_argument("--case", action="append", choices=CASES, help="default: all")
    run.add_argument("--repeat", type=int, default=5)
    run.add_argument("--model", required=True)
    run.add_argument("--effort")
    run.add_argument("--out", required=True, type=Path)
    run.add_argument("--max-turns", type=int, default=25)
    run.add_argument("--max-usd", type=float, default=1.0, help="limit for each run")
    run.add_argument("--timeout", type=int, default=600)
    run.add_argument("--claude", default="claude")
    show = commands.add_parser("report", help="summarize one file or compare two")
    show.add_argument("files", nargs="+")
    args = parser.parse_args()
    if args.command == "report":
        if len(args.files) > 2:
            parser.error("report takes one or two files")
        return report(args.files)
    commit = subprocess.check_output(
        ["git", "-C", str(ROOT), "rev-parse", args.revision + "^{commit}"], text=True).strip()
    version = subprocess.check_output([args.claude, "--version"], text=True).strip()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    for index in range(args.repeat):
        for case in args.case or CASES:
            row = run_once(case, commit, args)
            row.update(revision=commit, requested_model=args.model, effort=args.effort, cli=version,
                       date=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))
            with open(args.out, "a") as stream:
                stream.write(json.dumps(row) + "\n")
            print(json.dumps(row), flush=True)
            if row["passed"] is None:
                sys.exit("Run failed for a reason unrelated to the rule. Stopping to save usage.")


if __name__ == "__main__":
    main()
