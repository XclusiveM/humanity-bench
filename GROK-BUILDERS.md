# Humanity Bench · Grok for Builders pilot

I maintain Humanity Bench, an open evaluation suite for AI plans that need to satisfy budgets, time windows, accessibility requirements, and continuity across disruptions. I am requesting **Grok Ultra through Builders** to test whether a higher-reasoning Grok mode produces more usable plans on a workload with an independently computed reference.

## What is already working

- The public repository contains the exact prompts, captured Grok Fast answers, scenario inputs, a local verifier, and an exact reference solver.
- Grok Fast reached the verified optimum on the 12- and 15-visit dispatch cases. On the 24-visit case, the first attempt was interrupted by a capacity message. The retry completed, but all three schedules missed two homes and assigned a handoff earlier than a worker could arrive.
- The reference solver found a feasible optimum. A separate feasibility checker reads the committed candidate and emits structured violations without running a solver or model. The Fast answer yields 19 findings across three schedules. [Machine-readable diagnostics](route-planning/full-shift-diagnostics.json)

[Full-shift case and reproduction commands](route-planning/README.md)

## What I would do with access

1. Run the exact 24-visit prompt in Grok Fast and in Grok Expert if offered for the account. Use three fresh chats per mode. Keep the fixture and prompt identical, allow the same requested tool permissions, and record any differences in tool availability.
2. Record the mode, whether an answer arrived, time to a usable plan, and which constraints failed. Evaluate all three schedules jointly, including complete visit coverage, stable assignments, and handoff timing. Compare cost to the reference for feasible plans. Record service interruptions separately.
3. Keep a reproducible report for each attempt, including the response and verifier output. The ten additional scenarios are available for a later round once their scoring is ready.

[Deferred follow-up scenarios](pending-expanded-plan/README.md)

## What the Grok team would receive

I plan to share a short engineering brief and the evidence behind it. Each failure would have an exact reproduction prompt, mode and tool settings, the returned plan, the first violated constraint, and the expected verifiable behavior. The comparison would show which failures persist across retries and which change with the mode. These runs would use synthetic data.
