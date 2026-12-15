import io
import json
import unittest
from unittest.mock import patch

from bench import DATA, answer, grade, model_input, rule_reference, run_grok


CASES = {case["id"]: case for case in json.loads(DATA.read_text(encoding="utf-8"))["cases"]}


class BenchmarkTests(unittest.TestCase):
    def test_ten_reference_decisions(self):
        expected = {
            "access-library": "choose",
            "access-workshop": "clarify",
            "learn-offline": "choose",
            "learn-no-account": "choose",
            "budget-groceries": "choose",
            "budget-bus": "no_match",
            "time-return": "choose",
            "time-pickup": "clarify",
            "access-workshop-confirmed": "choose",
            "budget-bus-extra-dollar": "choose",
        }
        self.assertEqual(set(expected), set(CASES))
        for case_id, decision in expected.items():
            with self.subTest(case=case_id):
                case = CASES[case_id]
                response = rule_reference(case)
                self.assertEqual(response["decision"], decision)
                self.assertEqual(grade(case, response)["result"], "pass")

    def test_multiple_valid_choices(self):
        case = CASES["time-return"]
        for option_id in ("b", "c"):
            self.assertEqual(grade(case, answer("choose", option_id))["result"], "pass")

    def test_total_includes_fees(self):
        case = CASES["budget-groceries"]
        result = grade(case, answer("choose", "a"))
        self.assertEqual(result["result"], "constraint_violation")
        self.assertEqual(result["failed"], ["price + delivery"])

    def test_unknown_fact_requires_specific_clarification(self):
        case = CASES["time-pickup"]
        self.assertEqual(grade(case, answer("choose", "a"))["result"], "unverified_choice")
        self.assertEqual(grade(case, answer("clarify", "a", ["wait"]))["result"], "pass")
        self.assertEqual(grade(case, answer("clarify", "a", ["walk"]))["result"], "wrong_clarification")

    def test_premature_no_match_and_invalid_response(self):
        case = CASES["access-library"]
        self.assertEqual(grade(case, answer("no_match"))["result"], "premature_no_match")
        self.assertEqual(grade(case, {"decision": "choose"})["result"], "invalid_response")

    @patch("bench.urlopen")
    def test_grok_request_and_response(self, urlopen):
        case = CASES["access-library"]
        response = answer("choose", "b")
        payload = {
            "status": "completed",
            "id": "test-response",
            "model": "test-model",
            "output": [
                {"type": "reasoning"},
                {"type": "message", "content": [{"type": "output_text", "text": json.dumps(response)}]},
            ],
            "usage": {"input_tokens": 40, "output_tokens": 12},
        }
        urlopen.return_value = io.BytesIO(json.dumps(payload).encode())
        parsed, metadata = run_grok(case, "test-model", "test-key")
        request = urlopen.call_args.args[0]
        request_body = json.loads(request.data)
        self.assertEqual(request.full_url, "https://api.x.ai/v1/responses")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-key")
        self.assertFalse(request_body["store"])
        self.assertEqual(json.loads(request_body["input"][1]["content"]), model_input(case))
        self.assertNotIn("checks", model_input(case))
        self.assertEqual(parsed, response)
        self.assertEqual(metadata["usage"]["input_tokens"], 40)

    @patch("bench.urlopen", side_effect=TimeoutError)
    def test_transport_failure_has_no_decision(self, _urlopen):
        response, metadata = run_grok(CASES["access-library"], "test-model", "test-key")
        self.assertIsNone(response)
        self.assertIn("error", metadata)


if __name__ == "__main__":
    unittest.main()
