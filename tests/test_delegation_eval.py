import json
import tempfile
import unittest
from pathlib import Path

from evals.delegation import run


def call(name, ident="t1", parent=None, **data):
    return {"type": "assistant", "parent_tool_use_id": parent, "message": {
        "id": ident, "content": [{"type": "tool_use", "id": ident, "name": name, "input": data}]}}


class DelegationEvalTests(unittest.TestCase):
    def score(self, case, *events, builds=(False, set()), finished=False):
        scorer = run.Scorer(case, "/work")
        for event in events:
            scorer.feed(event)
        verdict = scorer.verdict(builds, finished)
        return verdict and verdict[0]

    def test_separable_passes_only_when_a_worker_is_launched(self):
        self.assertTrue(self.score("separable", call("Agent")))
        self.assertIsNone(self.score("separable", call("Agent", subagent_type="Explore")))
        first = call("Write", file_path="/work/extract/extract.py")
        second = call("Write", file_path="app/server.py")
        self.assertIsNone(self.score("separable", first))
        self.assertFalse(self.score("separable", first, second))
        self.assertIsNone(self.score("separable", call("Write", file_path="/work/README.md")))
        self.assertFalse(self.score("separable", finished=True))

    def test_coupled_fails_on_any_worker(self):
        self.assertFalse(self.score("coupled", call("Agent")))
        self.assertIsNone(self.score("coupled"))
        self.assertTrue(self.score("coupled", finished=True))

    def test_heavy_needs_parallel_workers_and_serial_builds(self):
        a, b = call("Agent", "a"), call("Agent", "b")
        done = {"type": "system", "subtype": "task_notification", "tool_use_id": "a"}
        launched = {"type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": "a", "content": "Async agent launched successfully."}]}}
        built = (False, {"dates", "tables", "units"})
        self.assertTrue(self.score("heavy", a, launched, b, builds=built))
        self.assertFalse(self.score("heavy", a, done, b, builds=built))
        self.assertFalse(self.score("heavy", a, b, builds=(True, set())))
        self.assertIsNone(self.score("heavy", a, b))
        self.assertFalse(self.score("heavy", a, b, finished=True))

    def test_worker_actions_are_not_the_coordinators(self):
        event = call("Write", parent="a", file_path="/work/extract/x.py")
        other = call("Write", parent="a", file_path="/work/app/x.py")
        self.assertIsNone(self.score("separable", event, other))

    def test_build_overlap(self):
        def log(*events):
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory, "log")
                path.write_text("".join(json.dumps(
                    {"event": e, "pid": p, "package": str(p)}) + "\n" for e, p in events))
                return run.read_builds(path)
        self.assertEqual(log(("start", 1), ("end", 1), ("start", 2), ("end", 2)), (False, {"1", "2"}))
        self.assertTrue(log(("start", 1), ("start", 2))[0])

    def test_statistics(self):
        self.assertAlmostEqual(run.fisher(0, 5, 4, 5), 10 / 210)
        self.assertAlmostEqual(run.fisher(0, 5, 5, 5), 2 / 252)
        self.assertEqual(run.fisher(5, 5, 5, 5), 1)
        low, high = run.wilson(0, 5)
        self.assertEqual(low, 0)
        self.assertAlmostEqual(high, 0.434, places=3)


if __name__ == "__main__":
    unittest.main()
