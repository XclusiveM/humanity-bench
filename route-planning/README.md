# Dispatch planning stress tests

These are synthetic home-visit dispatch tasks with skill requirements, time windows, travel budgets, and directed road closures. The harder cases require the same home-to-worker assignments across scenarios and a synchronized equipment handoff. Route orders and handoff slots can change after a disruption.

The web trial used Grok Fast with tools allowed in fresh chats. We kept both successful rounds and increased difficulty after Grok reached the verified optimum. The full-shift case also records a capacity interruption and a retry with the same prompt.

| Case | Task | Reference | Grok Fast |
| --- | --- | --- | --- |
| Dispatch | 12 homes, two independently optimized schedules | 341 and 365 credits | Optimal in both |
| Continuity | 15 homes, two coupled schedules, synchronized handoff | Worst cost 475, sum 926, latest return 195 min | Optimal |
| Full shift | 24 homes, three coupled schedules, synchronized handoff | Worst cost 732, sum 2,148, latest return 319 min | First attempt interrupted. Retry returned 0/3 feasible schedules |

On the full-shift task, the Fast web chat stopped the first attempt after four seconds and displayed a high-load message suggesting a higher tier for priority access. The retry with the identical prompt returned a [candidate](full-shift-grok-fast.json) after 5 minutes 29 seconds as displayed by the chat. Each scenario covered 22 of 24 homes and omitted R and Y. R1's earliest arrival at the handoff was minute 106, after the proposed slots at minutes 88, 99, and 103.

The [session observations](full-shift-session.json) distinguish the capacity interruption from the rejected routing answer. The next comparison would run the same input in expanded Grok modes and record completion rate, time to a feasible plan, and objective gap. This trial measured Grok Fast only.

## Reproduce the checks

```sh
python3 route-planning/verify.py --check route-planning/grok-fast.json
python3 route-planning/continuity.py --check route-planning/continuity-grok-fast.json
python3 route-planning/continuity.py --instance route-planning/full-shift-instance.json
```

To reproduce the rejected candidate, run this check. It exits with status 1.

```sh
python3 route-planning/continuity.py --instance route-planning/full-shift-instance.json --check route-planning/full-shift-grok-fast.json
```

## Diagnose a candidate without solving the instance

```sh
python3 route-planning/continuity.py --instance route-planning/full-shift-instance.json --diagnose route-planning/full-shift-grok-fast.json
```

The checker reports the independently verifiable violations it finds. It can flag missing visits and late handoffs on the same plan. Each finding has a code and supporting facts such as a worker, a stop, actual time, or deadline. When a road is closed, later timing on that route is unavailable, though the checker still inspects assignments and other road closures.

A feasible candidate exits with status 0. A rejected candidate exits with status 1. This mode checks feasibility and reports the candidate objective when feasible. Use `--check` to compare a feasible objective with the exact reference.

[JSON diagnostics for the recorded Grok Fast answer](full-shift-diagnostics.json)

The dispatch verifier enumerates the feasible visit orders and compares disjoint assignments. The continuity verifier shares the same travel and appointment checks. For each handoff slot it prunes a partial route only when another partial route has the same visited set, current location, and handoff state, while arriving no later and costing no more. It optimizes each common home-to-worker assignment across the scenarios, then compares their joint objectives.

The [full-shift reference](full-shift-reference.json) records the optimum, one optimal set of schedules, and 44 feasible common assignments. The same objective was reproduced with dominance pruning disabled.

| Case | Exact web prompt | Input |
| --- | --- | --- |
| Dispatch | [Prompt](prompt.txt) | [Instance](instance.json) |
| Continuity | [Prompt](continuity-prompt.txt) | [Instance](continuity-instance.json) |
| Full shift | [Prompt](full-shift-prompt.txt) | [Instance](full-shift-instance.json) |
