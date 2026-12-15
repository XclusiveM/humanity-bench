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
    if not isinstance(item, dict) or set(item) != {"handoff", "routes"}:
        return {"error": "A scenario needs exactly handoff and routes fields"}
    slot, routes = item["handoff"], item["routes"]
    if type(slot) is not int or slot not in scenario["handoff_slots"]:
        return {"error": "Invalid handoff time"}
    if not isinstance(routes, dict) or set(routes) != {w["id"] for w in instance["workers"]}:
        return {"error": "Expected exactly one route per worker"}
    model = timed_instance(instance, slot)
    evaluated = {}
    assignments = {}
    for worker in instance["workers"]:
        tag = worker["id"]
        order = routes[tag]
        if not isinstance(order, list) or any(
            not isinstance(stop, str) or stop not in model["visits"] for stop in order
        ):
            return {"error": f"{tag} has an invalid route or stop"}
        if order.count(HANDOFF) != int(tag in PARTICIPANTS):
            return {"error": f"{tag} has the wrong number of handoff stops"}
        calls = [stop for stop in order if stop != HANDOFF]
        if len(calls) != instance["stops_per_worker"] or len(set(calls)) != len(calls):
            return {"error": f"{tag} has the wrong set of home visits"}
        if set(calls) & assignments.keys():
            return {"error": "Home visit served more than once"}
        assignments.update(dict.fromkeys(calls, tag))
        record = route_record(model, scenario, worker, order)
        if "error" in record:
            return {"error": f"{tag}: {record['error']}"}
        evaluated[tag] = record
    if assignments.keys() != instance["visits"].keys():
        return {"error": "Expected every home visit to be served"}
    cost = sum(route["cost"] for route in evaluated.values())
    if cost > scenario["budget"]:
        return {"error": f"cost {cost} exceeds budget {scenario['budget']}"}
    return {
        "assignments": assignments,
        "cost": cost,
        "return": max(route["return"] for route in evaluated.values()),
    }


def inspect(instance, scenarios, answer, optimum):
    if not isinstance(answer, dict) or set(answer) != set(scenarios):
        return {"status": "invalid", "error": "Expected both scenarios"}
    plans = {
        case: score_case(instance, scenario, answer[case]) for case, scenario in scenarios.items()
    }
    if any("error" in plan for plan in plans.values()):
        return {"status": "infeasible", "scenarios": plans}
    assignment = next(iter(plans.values()))["assignments"]
    conflicting = sorted({
        stop
        for plan in plans.values()
        for stop, worker in plan["assignments"].items()
        if assignment[stop] != worker
    })
    if conflicting:
        return {"status": "infeasible", "reassigned_visits": conflicting, "scenarios": plans}
    result = combined_score(plans)
    return {"status": "optimal" if result == optimum else "feasible_suboptimal", "objective": result, "scenarios": plans}


def main():
    parser = argparse.ArgumentParser(description="Solve or verify the continuity case.")
    parser.add_argument("--instance", type=Path, default=DATA)
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    instance = json.loads(args.instance.read_text(encoding="utf-8"))
    scenarios = {name: scenario_config(s) for name, s in instance["scenarios"].items()}
    reference = optimize(instance, scenarios)
    if not args.check:
        print(json.dumps(reference, indent=2))
        return 0
    try:
        candidate = json.loads(args.check.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        parser.error(f"Cannot read complete candidate JSON: {exc}")
    result = inspect(instance, scenarios, candidate, reference["optimal_objective"])
    print(json.dumps({"reference": reference, "candidate": result}, indent=2))
    return int(result["status"] != "optimal")


if __name__ == "__main__":
    raise SystemExit(main())
