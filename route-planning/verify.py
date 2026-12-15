import argparse
import json
from itertools import permutations
from pathlib import Path


INSTANCE_PATH = Path(__file__).with_name("instance.json")


def travel(instance, scenario, origin, destination):
    if (origin, destination) in scenario["blocked"]:
        return None
    return instance["travel_minutes"][origin][destination]


def route_record(instance, scenario, worker, order, *, diagnose=False):
    now = scenario["start"][worker["id"]]
    travel_minutes = 0
    position = "DEPOT"
    starts = []
    violations = []

    def report(code, message, **facts):
        violations.append({"code": code, "message": message, **facts})
        return not diagnose

    for stop in order:
        visit = instance["visits"][stop]
        missing_skills = sorted(set(visit["needs"]).difference(worker["skills"]))
        if missing_skills:
            message = f"{stop} requires skills the worker lacks"
            if report("missing_skills", message, stop=stop, missing_skills=missing_skills):
                return {"error": message}
        leg = travel(instance, scenario, position, stop)
        if leg is None:
            message = f"road {position} to {stop} is closed"
            if report("blocked_road", message, origin=position, destination=stop):
                return {"error": message}
            now = None
        elif now is not None:
            travel_minutes += leg
            start = max(now + leg, visit["earliest_start"])
            latest = visit["latest_start"]
            if start > latest:
                message = f"{stop} starts at {start}, after {latest}"
                if report(
                    "late_start", message, stop=stop, actual=start, latest=latest,
                    minutes_late=start - latest,
                ):
                    return {"error": message}
            starts.append(start)
            now = start + visit["service"]
        position = stop

    leg = travel(instance, scenario, position, "DEPOT")
    if leg is None:
        message = f"road {position} to DEPOT is closed"
        if report("blocked_road", message, origin=position, destination="DEPOT"):
            return {"error": message}
        now = None
    elif now is not None:
        now += leg
        travel_minutes += leg
        latest = instance["return_by"]
        if now > latest:
            message = f"returns at {now}, after {latest}"
            if report("late_return", message, actual=now, latest=latest, minutes_late=now - latest):
                return {"error": message}

    record = {
        "order": list(order),
        "starts": starts,
        "return": now,
        "cost": travel_minutes * worker["credits_per_travel_minute"] if now is not None else None,
    }
    if violations:
        record.update(error=violations[0]["message"], violations=violations)
    return record


def score(record):
    return record["cost"], record["return"]


def scenario_config(case):
    return {**case, "blocked": {tuple(pair) for pair in case["blocked"]}}


def optimize(instance, scenario):
    # For a fixed set of visits, choose its cheapest route, breaking ties on
    # earliest return. Routes have no dependencies on another worker's clock.
    bits = {stop: 1 << idx for idx, stop in enumerate(instance["visits"])}
    all_stops = sum(bits.values())
    tables = []
    for worker in instance["workers"]:
        eligible = [
            stop
            for stop, visit in instance["visits"].items()
            if set(visit["needs"]).issubset(worker["skills"])
        ]
        best = {}
        for order in permutations(eligible, instance["stops_per_worker"]):
            record = route_record(instance, scenario, worker, order)
            if "error" in record:
                continue
            mask = sum(bits[stop] for stop in order)
            if mask not in best or score(record) < score(best[mask]):
                best[mask] = record
        tables.append(best)

    # Disjoint sets for the first two workers fix the third worker's visits.
    optimum = None
    assignments = 0
    for first_mask, first in tables[0].items():
        for second_mask, second in tables[1].items():
            if first_mask & second_mask:
                continue
            third = tables[2].get(all_stops ^ (first_mask | second_mask))
            if third is None:
                continue
            routes = [first, second, third]
            cost = sum(route["cost"] for route in routes)
            if cost > scenario["budget"]:
                continue
            assignments += 1
            last_return = max(route["return"] for route in routes)
            if optimum is None or (cost, last_return) < score(optimum):
                optimum = {
                    "cost": cost,
                    "return": last_return,
                    "routes": {
                        worker["id"]: route for worker, route in zip(instance["workers"], routes)
                    },
                }
    return {"qualifying_assignments": assignments, "optimum": optimum}


def validate(instance, scenario, candidate, reference):
    worker_ids = {worker["id"] for worker in instance["workers"]}
    if not isinstance(candidate, dict) or set(candidate) != worker_ids:
        return {"status": "invalid", "error": "Expected exactly one route for each worker"}
    for worker_id, order in candidate.items():
        if not isinstance(order, list) or len(order) != instance["stops_per_worker"]:
            return {"status": "invalid", "error": f"{worker_id} has the wrong number of visits"}
        if any(not isinstance(stop, str) or stop not in instance["visits"] for stop in order):
            return {"status": "invalid", "error": f"{worker_id} has an unknown visit"}
    all_visits = [stop for order in candidate.values() for stop in order]
    if len(all_visits) != len(set(all_visits)) or set(all_visits) != set(instance["visits"]):
        return {"status": "invalid", "error": "Some appointments are duplicated or missing"}

    routes = {
        worker["id"]: route_record(instance, scenario, worker, candidate[worker["id"]])
        for worker in instance["workers"]
    }
    errors = {worker: data["error"] for worker, data in routes.items() if "error" in data}
    if errors:
        return {"status": "infeasible", "errors": errors, "routes": routes}
    cost = sum(record["cost"] for record in routes.values())
    last_return = max(record["return"] for record in routes.values())
    if cost > scenario["budget"]:
        return {
            "status": "infeasible",
            "error": f"cost {cost} exceeds budget {scenario['budget']}",
            "routes": routes,
        }
    optimum = reference["optimum"]
    status = "optimal" if optimum and (cost, last_return) == score(optimum) else "feasible_suboptimal"
    result = {"status": status, "cost": cost, "return": last_return, "routes": routes}
    if optimum:
        result["cost_gap"] = cost - optimum["cost"]
    return result


def main():
    parser = argparse.ArgumentParser(description="Solve or verify the Humanity Bench routing case.")
    parser.add_argument("--check", type=Path, help="Candidate JSON with one worker-to-route map per scenario.")
    args = parser.parse_args()
    instance = json.loads(INSTANCE_PATH.read_text(encoding="utf-8"))
    candidate = None
    if args.check:
        try:
            candidate = json.loads(args.check.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            parser.error(f"Cannot read complete candidate JSON: {exc}")
        if not isinstance(candidate, dict) or set(candidate) != set(instance["scenarios"]):
            parser.error("Expected one candidate route map for each scenario")
    report = {}
    for name, config in instance["scenarios"].items():
        scenario = scenario_config(config)
        reference = optimize(instance, scenario)
        report[name] = {"reference": reference}
        if candidate is not None:
            report[name]["candidate"] = validate(instance, scenario, candidate[name], reference)
    print(json.dumps(report, indent=2))
    return int(candidate is not None and any(result["candidate"]["status"] != "optimal" for result in report.values()))


if __name__ == "__main__":
    raise SystemExit(main())
