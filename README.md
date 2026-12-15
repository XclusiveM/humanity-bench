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

## Compare Grok with another assistant

Set `XAI_API_KEY` in your environment and supply a model ID available to your account.

```sh
python3 bench.py grok --model MODEL_ID --limit 1
python3 bench.py grok --model MODEL_ID > grok-report.json
```

The Grok runner uses the [Responses API](https://docs.grok.com/developers/rest-api-reference/inference/responses). It sends one request per case, which may incur API usage charges. The report records the returned model ID, token usage, latency, and available response IDs. The runner has a mocked API test. A live Grok run is still pending.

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
