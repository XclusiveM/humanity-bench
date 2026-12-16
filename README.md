# Humanity Bench

**An open benchmark for AI plans that people can actually use.** A plan has to cover every visit, stay within budget, and respect time windows and accessibility requirements. Humanity Bench turns those requirements into checks anyone can rerun.

[Run the external AI challenge](https://raw.githubusercontent.com/XclusiveM/humanity-bench/main/RUN-CHALLENGE.txt) · [Instructions](BENCHMARK-CHALLENGE.md) · [Share an independent result](https://github.com/XclusiveM/humanity-bench/issues/new?template=external-benchmark-run.yml)

Independent participants can propose a harder case after a verified run. Accepted proposals use the same launch URL so the next participant can test an additional real-world requirement. [How the challenge relay works](BENCHMARK-CHALLENGE.md#the-challenge-relay)

## For the Grok for Builders team

I would use **Grok Ultra** to compare Fast with a higher-reasoning Grok mode on an existing, independently scored dispatch workload. Its hardest case asks the assistant to cover 24 home visits across three operating scenarios while preserving worker assignments and synchronizing an equipment handoff.

I plan to publish a matched comparison and share compact failure reports with the Grok team. Each report would include the exact prompt, the response, the violated constraint, and a verifier command an engineer can rerun. [Proposed Builders pilot and deliverables](GROK-BUILDERS.md)

## A 24-visit plan that failed verification

Grok Fast solved the 12- and 15-visit dispatch cases optimally. In the 24-visit full-shift case, the first attempt stopped during high load. The retry took 5 minutes 29 seconds and produced three infeasible schedules. Each skipped two homes and scheduled a handoff before a worker could arrive.

| Dispatch case | Grok Fast result |
| --- | --- |
| 12 homes, two schedules | Optimal in both |
| 15 homes, two coupled schedules | Joint optimum |
| 24 homes, three coupled schedules | **0 of 3 schedules feasible** on the retry |

The 24-visit case requires three workers to cover the same assigned homes across three disruption scenarios, with time windows, road closures, budgets, and a synchronized equipment handoff. The exact solver independently found a feasible optimum of 732 credits for the most expensive scenario. The trial covered the Fast web chat. Testing expanded modes on the same input is still pending.

[Read the exact prompt](route-planning/full-shift-prompt.txt) · [See the model answer](route-planning/full-shift-grok-fast.json) · [Read the verification report and method](route-planning/README.md)

### Reproduce the failed check

With Python 3.10 or later, from the repository root:

```sh
python3 route-planning/continuity.py --instance route-planning/full-shift-instance.json --check route-planning/full-shift-grok-fast.json
```

The check prints the reference and the candidate verdict. It exits with status 1 because the candidate is infeasible.

For a quick feasibility review, use `--diagnose`. It produces a JSON list of independently checkable violations without running the optimization search.

```sh
python3 route-planning/continuity.py --instance route-planning/full-shift-instance.json --diagnose route-planning/full-shift-grok-fast.json
```

The recorded answer yields 19 findings across three schedules, including missing homes, late handoffs, late service, and a closed road. [Machine-readable report](route-planning/full-shift-diagnostics.json)

## Earlier web-chat comparisons

Grok Fast and ChatGPT GPT-6.2 Medium both scored **10/10** on the starter cases and **6/6** on the follow-up cases. Each model saw the same prompt and had one attempt per round in a fresh chat. Both passed the starter set's two paired checks, where changing one fact changes the expected decision. Results describe these fixtures and chat modes.

| Round | What it checks | Reproduction files |
| --- | --- | --- |
| Starter | Accessibility, learning, household budgets and time | [Prompt and answers](results/2026-12-16-web-pilot/) |
| Follow-up | Combined limits, missing facts, and a Russian-language case | [Prompt and answers](results/2026-12-16-challenge/) |

Scoring distinguishes known violations, unverified choices, bad clarification requests, and premature reports that no option works. Alternative choices pass when they meet every stated constraint.

```sh
python3 bench.py score --answers results/2026-12-16-web-pilot/grok-fast.json
python3 bench.py score --cases challenge-cases.json --answers results/2026-12-16-challenge/grok-fast.json
```

## Run the offline demo

```sh
python3 bench.py first-option
python3 bench.py rules
python3 -m unittest -v
python3 -m unittest discover -s route-planning -v
```

The first-option baseline scores 2/10. The rule reference scores 10/10 and has access to the explicit rules. Both run locally without an API key.

## Run another model on the same inputs

For dispatch, give the model the exact prompt, save its route JSON, and run the verifier with `--check`. Record the model and mode, whether an answer arrived, feasibility, and any gap to the exact optimum.

For the starter tasks, export the prompt inputs and score the model's JSON. Use `--cases challenge-cases.json` for the six follow-up cases.

```sh
python3 bench.py prompts > prompts.json
python3 bench.py score --answers answers.json
```

Answers are keyed by case ID, with `decision`, `option_id`, and `missing_fields` in each entry. [Example answer file](results/2026-12-16-web-pilot/grok-fast.json)

The optional Grok API runner expects `XAI_API_KEY` and a model ID available to the account. It records latency, token usage, and response IDs when available. API calls may incur usage charges. A live API run is still pending. [Responses API](https://docs.grok.com/developers/rest-api-reference/inference/responses)

```sh
python3 bench.py grok --model MODEL_ID --limit 1
```

## Deferred tests for expanded Grok access

Ten more prompts cover household budgets, family care, meals, study, repairs, energy, commerce, file migration, event accessibility, and conflicting notices. Answers and model results are pending. [The deferred suite](pending-expanded-plan/README.md)

## Scope and next milestone

Humanity Bench is the first evaluation component of **Open Humanity**. The current cases are synthetic. The next milestone is a held-out set reviewed by people familiar with accessibility and education use cases, followed by matched model runs with published prompts, failed decisions, reference checks, and usage data. [Related work on accessibility planning](https://arxiv.org/abs/2608.28384)
