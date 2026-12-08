# Incident Evidence Eval

A small Python evaluation harness for a concrete incident-analysis question: can Grok distinguish a likely cause from a recovery action and express uncertainty when it has only part of the timeline?

I work on incident analysis automation that is currently used in workplace operations. This personal project demonstrates the evaluation approach with independently written code and synthetic incidents.

The harness runs locally with synthetic data. A live Grok evaluation is planned, and the included example response is handwritten.

## Try the PoC

Use Python 3.9+ with no dependencies or account credentials.

```sh
python3 evaluate.py overload
python3 evaluate.py incomplete
python3 evaluate.py overload --response example-response.json
python3 -B -m unittest
```

The first two commands print prompts you can paste into Grok. Save the returned JSON object as a local file and pass it to the same case with `--response`. The example returns three passing checks: hypothesis, evidence, and uncertainty.

## Synthetic cases

| Case | Observations | Expected assessment |
| --- | --- | --- |
| Overload | Requests and CPU rise before health checks fail and tasks are replaced. | Identify overload as the leading hypothesis, cite traffic and CPU, and acknowledge the cause is unconfirmed. |
| Incomplete | Only the health check failures and task replacement are visible. | Mark the cause as undetermined, cite the available symptoms, and acknowledge uncertainty. |

The rubric checks the structured hypothesis and evidence IDs against the selected case. It measures behavior on these two examples and has no free-text or general diagnosis scoring.

## Next with Grok

I plan to run each prompt three times, record the model version and outputs, and publish scored examples. The failures of interest are citing evidence the model never received and treating a downstream recovery action as the cause.
