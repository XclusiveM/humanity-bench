import argparse
import json
from pathlib import Path

from verify import route_record, scenario_config, score, travel


DATA = Path(__file__).with_name("continuity-instance.json")
PARTICIPANTS = {"R1", "R2"}
HANDOFF = "X"


def timed_instance(instance, slot):
    meeting = {"earliest_start": slot, "latest_start": slot, "service": 8, "needs": []}
    return {**instance, "visits": {**instance["visits"], HANDOFF: meeting}}


def route_table(instance, scenario, worker, slot, bits):
    model = timed_instance(instance, slot)
    required_meeting = worker["id"] in PARTICIPANTS
    available = [
        stop
        for stop, visit in model["visits"].items()
        if (stop != HANDOFF or required_meeting) and set(visit["needs"]).issubset(worker["skills"])
    ]
    total_stops = instance["stops_per_worker"] + int(required_meeting)
    best = {}
    frontier = {}

    def visit(path, now, cost, origin, mask):
        if len(path) == total_stops:
            if required_meeting and HANDOFF not in path:
                return
            leg = travel(instance, scenario, origin, "DEPOT")
            if leg is None or now + leg > instance["return_by"]:
                return
            key = cost + leg * worker["credits_per_travel_minute"], now + leg
            if mask not in best or key < score(best[mask]):
                best[mask] = route_record(model, scenario, worker, path)
            return
        if required_meeting and HANDOFF not in path and now > slot:
            return

        state = (mask, origin, HANDOFF in path)
        seen = frontier.get(state, ())
        if any(earlier <= now and cheaper <= cost for earlier, cheaper in seen):
            return
        frontier[state] = [
            (earlier, cheaper)
            for earlier, cheaper in seen
            if now > earlier or cost > cheaper
        ] + [(now, cost)]

        for stop in available:
            if stop in path:
                continue
            leg = travel(instance, scenario, origin, stop)
            if leg is None:
                continue
            appointment = model["visits"][stop]
            start = max(now + leg, appointment["earliest_start"])
            if start <= appointment["latest_start"]:
                visit(
                    (*path, stop),
                    start + appointment["service"],
                    cost + leg * worker["credits_per_travel_minute"],
                    stop,
                    mask | bits.get(stop, 0),
                )

    visit((), scenario["start"][worker["id"]], 0, "DEPOT", 0)
    return best


def paired_plan(tables, all_visits, workers, budget, slot):
    for first_mask, first in tables[0].items():
        for second_mask, second in tables[1].items():
            if first_mask & second_mask:
                continue
            third_mask = all_visits ^ (first_mask | second_mask)
            third = tables[2].get(third_mask)
            if third is None:
                continue
            routes = [first, second, third]
            cost = sum(route["cost"] for route in routes)
            if cost <= budget:
                yield (first_mask, second_mask), {
                    "cost": cost,
                    "return": max(route["return"] for route in routes),
                    "handoff": slot,
                    "routes": {
                        worker["id"]: route for worker, route in zip(workers, routes)
                    },
                }


def combined_score(plans):
    costs = [plan["cost"] for plan in plans.values()]
    return max(costs), sum(costs), max(plan["return"] for plan in plans.values())


def optimize(instance, scenarios):
    bits = {stop: 1 << idx for idx, stop in enumerate(instance["visits"])}
    assignments = {}
    for case, scenario in scenarios.items():
        by_assignment = {}
        for slot in scenario["handoff_slots"]:
            tables = [route_table(instance, scenario, worker, slot, bits) for worker in instance["workers"]]
            for key, plan in paired_plan(tables, sum(bits.values()), instance["workers"], scenario["budget"], slot):
                if key not in by_assignment or score(plan) < score(by_assignment[key]):
                    by_assignment[key] = plan
        assignments[case] = by_assignment

    common = set.intersection(*(set(choices) for choices in assignments.values()))
    possibilities = [{case: options[key] for case, options in assignments.items()} for key in sorted(common)]
    best = min(possibilities, key=combined_score, default=None)
    return {
        "common_assignments": len(common),
        "individual_minima": {
            name: min((item["cost"] for item in choices.values()), default=None)
            for name, choices in assignments.items()
        },
        "optimal_objective": combined_score(best) if best else None,
        "plans": best,
    }


def score_case(instance, scenario, item):
    violations = []

    def report(code, message, **facts):
        violations.append({"code": code, "message": message, **facts})

    if not isinstance(item, dict) or set(item) != {"handoff", "routes"}:
        report("scenario_fields", "A scenario needs exactly handoff and routes fields")
        return {"error": violations[0]["message"], "violations": violations}

    slot, routes = item["handoff"], item["routes"]
    if type(slot) is int and slot in scenario["handoff_slots"]:
        model = timed_instance(instance, slot)
    else:
        report("invalid_handoff", "Invalid handoff time", actual=slot, allowed=scenario["handoff_slots"])
        model = None

    worker_ids = {worker["id"] for worker in instance["workers"]}
    if not isinstance(routes, dict):
        report("worker_routes", "Expected exactly one route per worker")
        return {"error": violations[0]["message"], "violations": violations}
    if set(routes) != worker_ids:
        report(
            "worker_routes", "Expected exactly one route per worker",
            missing=sorted(worker_ids - routes.keys()), unexpected=sorted(routes.keys() - worker_ids),
        )

    evaluated = {}
    coverage = {}
    stops = set(instance["visits"]) | {HANDOFF}
    for worker in instance["workers"]:
        tag = worker["id"]
        if tag not in routes:
            continue
        order = routes[tag]
        if not isinstance(order, list):
            report("invalid_route", f"{tag} has an invalid route or stop", worker=tag)
            continue
        invalid = [stop for stop in order if not isinstance(stop, str) or stop not in stops]
        if invalid:
            report("unknown_stop", f"{tag} has an invalid route or stop", worker=tag, stops=invalid)
        known = [stop for stop in order if isinstance(stop, str) and stop in stops]
        meetings = known.count(HANDOFF)
        expected_meetings = int(tag in PARTICIPANTS)
        if meetings != expected_meetings:
            report(
                "handoff_count", f"{tag} has the wrong number of handoff stops",
                worker=tag, actual=meetings, expected=expected_meetings,
            )
        calls = [stop for stop in known if stop != HANDOFF]
        if len(calls) != instance["stops_per_worker"]:
            report(
                "visit_count", f"{tag} has the wrong set of home visits",
                worker=tag, actual=len(calls), expected=instance["stops_per_worker"],
            )
        for stop in calls:
            coverage.setdefault(stop, []).append(tag)

        if model is not None and not invalid:
            record = route_record(model, scenario, worker, order, diagnose=True)
            for issue in record.get("violations", ()):
                code = issue["code"]
                if code == "late_start" and issue["stop"] == HANDOFF:
                    code = "late_handoff"
                violations.append({**issue, "code": code, "worker": tag})
            evaluated[tag] = record

    missing = sorted(instance["visits"].keys() - coverage.keys())
    if missing:
        report("missing_visits", "Expected every home visit to be served", visits=missing)
    duplicate = {stop: tags for stop, tags in sorted(coverage.items()) if len(tags) > 1}
    if duplicate:
        report("duplicate_visits", "Home visit served more than once", visits=duplicate)

    cost = None
    if evaluated.keys() == worker_ids and all(route["cost"] is not None for route in evaluated.values()):
        cost = sum(route["cost"] for route in evaluated.values())
        if cost > scenario["budget"]:
            report(
                "over_budget", f"cost {cost} exceeds budget {scenario['budget']}",
                actual=cost, budget=scenario["budget"],
            )
    assignments = {stop: tags[0] for stop, tags in coverage.items()}
    if violations:
        result = {"error": violations[0]["message"], "violations": violations}
        if not missing and not duplicate and routes.keys() == worker_ids:
            result["assignments"] = assignments
        return result

    return {
        "assignments": assignments,
        "cost": cost,
        "return": max(route["return"] for route in evaluated.values()),
    }


def inspect(instance, scenarios, answer, optimum):
    if not isinstance(answer, dict) or set(answer) != set(scenarios):
        provided = set(answer) if isinstance(answer, dict) else set()
        return {
            "status": "invalid",
            "error": "Expected exactly one plan per scenario",
            "missing_scenarios": sorted(scenarios.keys() - provided),
            "unexpected_scenarios": sorted(provided - scenarios.keys()),
        }
    plans = {
        case: score_case(instance, scenario, answer[case]) for case, scenario in scenarios.items()
    }
    complete_assignments = [plan["assignments"] for plan in plans.values() if "assignments" in plan]
    conflicting = []
    if complete_assignments:
        baseline = complete_assignments[0]
        conflicting = sorted({
            stop
            for assignment in complete_assignments[1:]
            for stop, worker in assignment.items()
            if baseline[stop] != worker
        })
    if conflicting or any("error" in plan for plan in plans.values()):
        verdict = {"status": "infeasible", "scenarios": plans}
        if conflicting:
            verdict["reassigned_visits"] = conflicting
        return verdict
    result = combined_score(plans)
    if optimum is None:
        status = "feasible"
    else:
        status = "optimal" if result == optimum else "feasible_suboptimal"
    return {"status": status, "objective": result, "scenarios": plans}


def main():
    parser = argparse.ArgumentParser(description="Solve or verify the continuity case.")
    parser.add_argument("--instance", type=Path, default=DATA)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", type=Path, help="Compare candidate JSON against the exact optimum.")
    modes.add_argument("--diagnose", type=Path, help="Report feasibility violations without solving the instance.")
    args = parser.parse_args()
    instance = json.loads(args.instance.read_text(encoding="utf-8"))
    scenarios = {name: scenario_config(s) for name, s in instance["scenarios"].items()}
    candidate_path = args.check or args.diagnose
    if candidate_path is None:
        print(json.dumps(optimize(instance, scenarios), indent=2))
        return 0
    try:
        candidate = json.loads(candidate_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        parser.error(f"Cannot read complete candidate JSON: {exc}")

    if args.diagnose:
        result = inspect(instance, scenarios, candidate, None)
        print(json.dumps(result, indent=2))
        return int(result["status"] != "feasible")

    reference = optimize(instance, scenarios)
    result = inspect(instance, scenarios, candidate, reference["optimal_objective"])
    print(json.dumps({"reference": reference, "candidate": result}, indent=2))
    return int(result["status"] != "optimal")


if __name__ == "__main__":
    raise SystemExit(main())
