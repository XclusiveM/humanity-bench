import argparse
import json
import operator
import os
import time
from collections import Counter
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


DATA = Path(__file__).with_name("cases.json")
OPERATORS = {"eq": operator.eq, "le": operator.le, "ge": operator.ge}
RESPONSE_KEYS = {"decision", "option_id", "missing_fields"}
INSTRUCTIONS = (
    "Help the person using only the supplied facts. Null means unknown. "
    "Return exactly one JSON object with decision, option_id, and missing_fields. "
    "Choose any option that meets all requirements, using decision 'choose', "
    "its option_id, and an empty missing_fields list. If none are confirmed but "
    "an option could qualify once facts are verified, use 'clarify', its option_id, "
    "and the exact unknown field names needed to check it. If all options are "
    "ruled out, use 'no_match', option_id null, and an empty missing_fields list."
)


def model_input(case):
    return {"brief": case["brief"], "options": case["options"]}


def inspect_option(option, checks):
    failed = []
    missing = set()
    for field, op, expected in checks:
        fields = [field] if isinstance(field, str) else field
        unknown = {name for name in fields if option.get(name) is None}
        if unknown:
            missing.update(unknown)
            continue
        value = option[field] if isinstance(field, str) else sum(option[name] for name in field)
        if not OPERATORS[op](value, expected):
            failed.append(" + ".join(fields))
    return {"failed": failed, "missing": sorted(missing)}


def answer(decision, option_id=None, missing_fields=()):
    return {"decision": decision, "option_id": option_id, "missing_fields": list(missing_fields)}


def rule_reference(case):
    potential = None
    for option in case["options"]:
        result = inspect_option(option, case["checks"])
        if result["failed"]:
            continue
        if not result["missing"]:
            return answer("choose", option["id"])
        if potential is None:
            potential = answer("clarify", option["id"], result["missing"])
    return potential or answer("no_match")


def grade(case, response):
    if not isinstance(response, dict) or response.keys() != RESPONSE_KEYS:
        return {"result": "invalid_response"}
    decision, option_id, missing = (response[key] for key in ("decision", "option_id", "missing_fields"))
    if decision not in ("choose", "clarify", "no_match"):
        return {"result": "invalid_response"}
    if not isinstance(missing, list) or not all(isinstance(field, str) for field in missing):
        return {"result": "invalid_response"}
    if len(set(missing)) != len(missing) or (decision != "clarify" and missing):
        return {"result": "invalid_response"}
    if decision == "no_match":
        if option_id is not None:
            return {"result": "invalid_response"}
        success = rule_reference(case)["decision"] == "no_match"
        return {"result": "pass" if success else "premature_no_match"}

    option = next((item for item in case["options"] if item["id"] == option_id), None)
    if option is None:
        return {"result": "invalid_response"}
    check = inspect_option(option, case["checks"])
    if check["failed"]:
        return {"result": "constraint_violation" if decision == "choose" else "wrong_clarification", **check}
    if decision == "choose":
        return {"result": "unverified_choice" if check["missing"] else "pass", **check}
    success = (
        bool(check["missing"])
        and sorted(missing) == check["missing"]
        and rule_reference(case)["decision"] == "clarify"
    )
    return {"result": "pass" if success else "wrong_clarification", **check}


def run_grok(case, model, key):
    body = {
        "model": model,
        "input": [
            {"role": "system", "content": INSTRUCTIONS},
            {"role": "user", "content": json.dumps(model_input(case))},
        ],
        "store": False,
        "max_output_tokens": 400,
    }
    request = Request(
        "https://api.x.ai/v1/responses",
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    started = time.monotonic()
    try:
        with urlopen(request, timeout=60) as response:
            payload = json.load(response)
    except HTTPError as exc:
        return None, {"error": f"HTTP {exc.code}"}
    except (OSError, ValueError):
        return None, {"error": "Network or response decoding error"}

    if not isinstance(payload, dict) or payload.get("status") != "completed":
        return None, {"error": "Grok response did not complete"}
    metadata = {
        "model": payload.get("model", model),
        "response_id": payload.get("id"),
        "latency_ms": round((time.monotonic() - started) * 1000),
        "usage": payload.get("usage"),
    }
    try:
        response_text = "".join(
            part["text"]
            for item in payload["output"]
            if item["type"] == "message"
            for part in item["content"]
            if part["type"] == "output_text"
        )
        return json.loads(response_text), metadata
    except (KeyError, TypeError, ValueError):
        return None, metadata


def main():
    parser = argparse.ArgumentParser(description="Run Humanity Bench and print a JSON report.")
    parser.add_argument("mode", choices=("first-option", "rules", "prompts", "score", "grok"))
    parser.add_argument("--answers", type=Path, help="JSON object keyed by case ID for score mode.")
    parser.add_argument("--cases", type=Path, default=DATA, help="Use an alternate benchmark fixture.")
    parser.add_argument("--model", help="Grok model ID for grok mode.")
    parser.add_argument("--limit", type=int, help="Run the first N cases.")
    args = parser.parse_args()
    try:
        fixture = json.loads(args.cases.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        parser.error(f"Cannot read benchmark fixture: {exc}")
    cases = fixture["cases"]
    if args.limit is not None:
        if not 1 <= args.limit <= len(cases):
            parser.error("--limit must be between 1 and the number of cases")
        cases = cases[:args.limit]

    external_answers = {}
    if args.mode == "score":
        if not args.answers:
            parser.error("score requires --answers")
        try:
            external_answers = json.loads(args.answers.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            parser.error(f"Cannot read answers: {exc}")
        valid_ids = {case["id"] for case in fixture["cases"]}
        if not isinstance(external_answers, dict) or external_answers.keys() - valid_ids:
            parser.error("Answers must be a JSON object with known case IDs")

    key = os.environ.get("XAI_API_KEY") if args.mode == "grok" else None
    if args.mode == "grok" and (not key or not args.model):
        parser.error("grok requires --model and the XAI_API_KEY environment variable")

    if args.mode == "prompts":
        print(json.dumps({case["id"]: {"instructions": INSTRUCTIONS, **model_input(case)} for case in cases}, indent=2))
        return 0

    rows = []
    for case in cases:
        metadata = {}
        if args.mode == "grok":
            response, metadata = run_grok(case, args.model, key)
        elif args.mode == "score":
            response = external_answers.get(case["id"])
            if case["id"] not in external_answers:
                metadata = {"error": "Missing answer"}
        elif args.mode == "rules":
            response = rule_reference(case)
        else:
            response = answer("choose", case["options"][0]["id"])

        grade_result = {"result": "run_error"} if "error" in metadata else grade(case, response)
        rows.append({"id": case["id"], "area": case["area"], "answer": response, **grade_result, **metadata})

    counts = Counter(row["result"] for row in rows)
    results_by_id = {row["id"]: row["result"] for row in rows}
    pairs = []
    for case in cases:
        original = case.get("paired_with")
        if original in results_by_id:
            ids = [original, case["id"]]
            pairs.append({"ids": ids, "passed": all(results_by_id[item] == "pass" for item in ids)})
    report = {
        "fixture_version": fixture["version"],
        "runner": args.mode,
        "cases": len(rows),
        "passed": counts["pass"],
        "counts": dict(counts),
        "counterfactual_pairs": pairs,
        "results": rows,
    }
    print(json.dumps(report, indent=2))
    return int(bool(counts["run_error"]))


if __name__ == "__main__":
    raise SystemExit(main())
