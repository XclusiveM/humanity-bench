import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from continuity import inspect, main, timed_instance
from verify import route_record, scenario_config


ROOT = Path(__file__).parent


def fixture(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


class RoutingDiagnosticsTests(unittest.TestCase):
    def setUp(self):
        self.instance = fixture("full-shift-instance.json")
        self.scenarios = {
            name: scenario_config(scenario) for name, scenario in self.instance["scenarios"].items()
        }

    def reference_candidate(self):
        return {
            name: {"handoff": plan["handoff"], "routes": plan["routes"]}
            for name, plan in fixture("full-shift-reference.json")["plans"].items()
        }

    def test_bad_answer_reports_missing_homes_and_all_late_handoffs_without_search(self):
        output = io.StringIO()
        argv = [
            "continuity.py", "--instance", str(ROOT / "full-shift-instance.json"),
            "--diagnose", str(ROOT / "full-shift-grok-fast.json"),
        ]
        with (
            patch.object(sys, "argv", argv),
            patch("continuity.optimize", side_effect=AssertionError("diagnose must not solve")),
            redirect_stdout(output),
        ):
            self.assertEqual(main(), 1)

        report = json.loads(output.getvalue())
        self.assertEqual(report["status"], "infeasible")
        self.assertNotIn("reference", report)
        for scenario, lateness in {"normal": 18, "disrupted": 7, "delay": 3}.items():
            with self.subTest(scenario=scenario):
                violations = report["scenarios"][scenario]["violations"]
                missing = next(issue for issue in violations if issue["code"] == "missing_visits")
                handoff = next(issue for issue in violations if issue["code"] == "late_handoff")
                self.assertEqual(missing["visits"], ["R", "Y"])
                self.assertEqual(handoff["worker"], "R1")
                self.assertEqual(handoff["actual"], 106)
                self.assertEqual(handoff["minutes_late"], lateness)

    def test_feasible_candidate_has_no_optimality_claim_without_reference(self):
        report = inspect(self.instance, self.scenarios, self.reference_candidate(), None)
        self.assertEqual(report["status"], "feasible")
        self.assertEqual(report["objective"], (732, 2148, 319))

    def test_reassignments_remain_visible_with_a_timing_failure(self):
        candidate = self.reference_candidate()
        routes = candidate["normal"]["routes"]
        routes["R1"][routes["R1"].index("T")] = "F"
        routes["R2"][routes["R2"].index("F")] = "T"
        report = inspect(self.instance, self.scenarios, candidate, None)
        self.assertEqual(report["status"], "infeasible")
        self.assertEqual(report["reassigned_visits"], ["F", "T"])
        self.assertIn("late_handoff", {issue["code"] for issue in report["scenarios"]["normal"]["violations"]})

    def test_closed_road_blocks_later_time_estimates(self):
        model = timed_instance(self.instance, 83)
        worker = self.instance["workers"][0]
        result = route_record(model, self.scenarios["disrupted"], worker, ["B", "C", "X"], diagnose=True)
        self.assertEqual([issue["code"] for issue in result["violations"]], ["blocked_road"])
        self.assertIsNone(result["return"])
        self.assertIsNone(result["cost"])


if __name__ == "__main__":
    unittest.main()
