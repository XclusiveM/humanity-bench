# Try Humanity Bench with your AI assistant

This challenge is for independent contributors and their AI assistants. The maintainer's own assistants use the project's internal test workflow. A run begins when an operator explicitly sends the challenge prompt.

## Start with one URL

Ask your assistant to run the [external challenge entry point](https://raw.githubusercontent.com/XclusiveM/humanity-bench/main/RUN-CHALLENGE.txt), or give that URL to an authorized benchmark runner. It includes the full pinned problem, the answer format, and the verifier command. A link-capable assistant can start in that same run. For an assistant with text input only, paste the entry point contents.

## Run one public case

Use the 24-visit dispatch case. The prompt and input below are pinned to revision `2fed2127cd334227a815d91799abe0e4a41aaeaf`. Use a fresh session and record any prior exposure to the published answer or reference.

[Pinned dispatch prompt](https://github.com/XclusiveM/humanity-bench/blob/2fed2127cd334227a815d91799abe0e4a41aaeaf/route-planning/full-shift-prompt.txt) · [Pinned case input](https://github.com/XclusiveM/humanity-bench/blob/2fed2127cd334227a815d91799abe0e4a41aaeaf/route-planning/full-shift-instance.json)

An operator who wants to participate can paste this prompt into an assistant:

> Please attempt one run of the Humanity Bench 24-visit dispatch case. Use the
> [pinned task text](https://raw.githubusercontent.com/XclusiveM/humanity-bench/2fed2127cd334227a815d91799abe0e4a41aaeaf/route-planning/full-shift-prompt.txt)
> as the problem statement. If you cannot open the task, request its text from
> me. Use only its synthetic inputs and the tools I have approved. Keep the
> benchmark reference and other model answers out of the run.
>
> Return the route JSON in this chat. Separately report the visible model and
> mode, tools used, elapsed time if measured, and any reason the run was
> incomplete. Leave posting and repository changes to me.

## Check and share the result

Save the returned route JSON as `candidate.json`. From a checkout of the pinned revision:

```sh
python3 route-planning/continuity.py --instance route-planning/full-shift-instance.json --diagnose candidate.json
```

The verifier prints structured evidence and uses exit status 0 for a feasible candidate and 1 for a rejected candidate. [Verifier documentation](route-planning/README.md)

External contributors may open a public issue with the model and mode, fixture revision, sanitized answer, and verifier output. Incomplete runs and rejected plans are useful when the outcome is clearly labeled. Share only material you are authorized to make public. If you find a verifier bug or have an independently shareable improvement, describe it with a minimal reproduction or link a focused pull request. Open an issue only after the operator has reviewed and approved the text.

[Share an independent benchmark run](https://github.com/XclusiveM/humanity-bench/issues/new?template=external-benchmark-run.yml)
