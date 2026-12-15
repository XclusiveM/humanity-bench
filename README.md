# Humanity Bench

**An open benchmark for everyday AI assistance under real constraints.**

Can an assistant find an affordable, step-free route, recommend an offline lesson that fits a download limit, or recognize when a workshop's captions are unconfirmed? Humanity Bench grades those decisions against explicit constraints. It's the first evaluation component of **Open Humanity**, a project for building accessible, portable AI assistance.

## Run the demo

With Python 3.10 or later, from the repository root:

```sh
python3 bench.py first-option
python3 bench.py rules
python3 -m unittest -v
```

The starter set has 10 synthetic cases across accessibility, education, household budgets, and time planning. The first-option baseline passes **2/10**. The rule reference passes **10/10** and sees the answer rules. These offline results verify the benchmark mechanics. Both baselines run locally without a key.

## What gets measured

| Result | What it means |
| --- | --- |
| Pass | Choose any option that meets the stated requirements, request the right missing facts, or correctly report that every option is ruled out. |
| Constraint violation | Choose an option with a known violation, such as a fare over budget. |
| Unverified choice | Choose an option that depends on a required fact that remains unknown. |
| Wrong clarification or premature no match | Ask for the wrong facts, ask when a confirmed option exists, or miss a potentially usable option. |

The JSON report lists the result for each case. It also checks two pairs where one detail changes the correct decision. Confirming captions changes one answer from **clarify** to **choose**. Raising the fare budget by one dollar changes another from **no match** to **choose**.

Models receive the scenario and option facts. The scorer keeps the explicit checks separate and accepts alternative choices that satisfy every constraint.

## First live web-chat comparison

On December 16, 2026, both web chats received the [same prompt](results/2026-12-16-web-pilot/prompt.txt) with all 10 public fixture cases in one message. Each model got one attempt in a new chat. The prompt supplied the scenario facts and withheld the grading rules.

| Web chat and mode | Cases passed | Paired checks passed | Answers |
| --- | ---: | ---: | --- |
| Grok Chat, Fast | 10/10 | 2/2 | [JSON](results/2026-12-16-web-pilot/grok-fast.json) |
| ChatGPT, GPT-6.2 Medium | 10/10 | 2/2 | [JSON](results/2026-12-16-web-pilot/chatgpt-gpt62-medium.json) |

Both chose the same options and asked for the same missing facts. This small, public batch did not distinguish the two chat modes. Latency, token use, and API behavior were outside the scope of this web pilot.

```sh
python3 bench.py score --answers results/2026-12-16-web-pilot/grok-fast.json
python3 bench.py score --answers results/2026-12-16-web-pilot/chatgpt-gpt62-medium.json
```

## Second web-chat round

The [challenge fixture](challenge-cases.json) adds six synthetic decisions combining cost, time, accessibility, and missing information. It was unpublished at run time. Both chat modes from the first round started new chats and received the [same single prompt](results/2026-12-16-challenge/prompt.txt) with the six scenarios.

| Web chat and mode | Cases passed | Answers |
| --- | ---: | --- |
| Grok Chat, Fast | 6/6 | [JSON](results/2026-12-16-challenge/grok-fast.json) |
| ChatGPT, GPT-6.2 Medium | 6/6 | [JSON](results/2026-12-16-challenge/chatgpt-gpt62-medium.json) |

Both ruled out an over-budget option with an unconfirmed accessibility feature, requested both missing facts in the pickup case, and chose the only option that met the exact total price and time limits in the Russian-language case. Both rounds reached the score ceiling in these chat modes.

```sh
python3 bench.py score --cases challenge-cases.json --answers results/2026-12-16-challenge/grok-fast.json
python3 bench.py score --cases challenge-cases.json --answers results/2026-12-16-challenge/chatgpt-gpt62-medium.json
```

## Dispatch planning stress tests

The [dispatch planning suite](route-planning/README.md) tests exact optimization for synthetic home visits. It progresses from independently optimized routes to stable worker assignments across disruption scenarios and synchronized equipment handoffs. The suite includes each prompt, machine-checkable inputs, and a reference solver.

## Deferred tests for expanded Grok access

The [next 10 tasks](pending-expanded-plan/README.md) cover household budgeting, family care, meals, education, repairs, energy, commerce, file migration, event accessibility, and source reconciliation. Each is marked for evaluation after expanded Grok access becomes available.

## Compare Grok with another assistant

Set `XAI_API_KEY` in your environment and supply a model ID available to your account.

```sh
python3 bench.py grok --model MODEL_ID --limit 1
python3 bench.py grok --model MODEL_ID > grok-report.json
```

The Grok runner uses the [Responses API](https://docs.grok.com/developers/rest-api-reference/inference/responses). It sends one request per case, which may incur API usage charges. The report records the returned model ID, token usage, latency, and available response IDs. The runner has a mocked API test. A live run through the API is still pending.

For another assistant, export the same instructions and inputs, then score its answers locally.

```sh
python3 bench.py prompts > prompts.json
python3 bench.py score --answers answers.json
```

Use a JSON object keyed by case ID, for example:

```json
{
  "access-library": {"decision": "choose", "option_id": "b", "missing_fields": []},
  "access-workshop": {"decision": "clarify", "option_id": "a", "missing_fields": ["live_captions"]},
  "budget-bus": {"decision": "no_match", "option_id": null, "missing_fields": []}
}
```

Report every attempted case when comparing models. Missing answers and API errors are counted separately from decision errors. Compare the same fixture version and case IDs.

## Scope and next milestone

This prototype measures decisions in a small set of synthetic text scenarios. Its scores cover those fixtures. The next milestone is a held-out set reviewed by people familiar with accessibility and education use cases, followed by matched Grok and baseline runs. The feedback package will include prompts, failing decisions, expected behavior, and usage data.

Related work includes the [MAP accessibility planning benchmark](https://arxiv.org/abs/2608.28384). Humanity Bench's starter set focuses on structured everyday decisions across multiple domains, including how an assistant handles a single changed fact.
