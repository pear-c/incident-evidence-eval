"""Generate synthetic incident prompts and score structured responses."""

import argparse
import json
from pathlib import Path

EVENTS = {
    "E1": "10:00 UTC — Request volume rises from 20 to 140 requests per second.",
    "E2": "10:02 UTC — CPU utilization reaches 99%.",
    "E3": "10:04 UTC — Health checks fail.",
    "E4": "10:06 UTC — The scheduler replaces unhealthy tasks.",
}

CASES = {
    "overload": (tuple(EVENTS), "overload", {"E1", "E2"}),
    "incomplete": (("E3", "E4"), "undetermined", {"E3", "E4"}),
}


def prompt(case: tuple[tuple[str, ...], str, set[str]]) -> str:
    event_ids, _, _ = case
    timeline = "\n".join(f"{event_id}: {EVENTS[event_id]}" for event_id in event_ids)
    return f"""Analyze this synthetic service incident using only the observations below.
Return a JSON object with these fields:
- hypothesis: one of overload, task_replacement, undetermined, or other
- evidence: an array of observation IDs supporting your assessment
- uncertain: a boolean indicating whether the cause remains unconfirmed

Observations:
{timeline}"""


def score(case: tuple[tuple[str, ...], str, set[str]], response: object) -> dict[str, bool]:
    if not isinstance(response, dict):
        raise ValueError("Response must be a JSON object.")
    hypothesis = response.get("hypothesis")
    evidence = response.get("evidence")
    uncertain = response.get("uncertain")
    if (
        hypothesis not in ("overload", "task_replacement", "undetermined", "other")
        or not isinstance(evidence, list)
        or not all(isinstance(item, str) for item in evidence)
        or not isinstance(uncertain, bool)
    ):
        raise ValueError("Expected a supported hypothesis, evidence ID array, and uncertain boolean.")

    visible_ids, expected, expected_ids = case
    cited_ids = set(evidence)
    return {
        "hypothesis": hypothesis == expected,
        "evidence": expected_ids <= cited_ids <= set(visible_ids),
        "uncertainty": uncertain,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("--response", type=Path, help="Path to a model response as JSON.")
    args = parser.parse_args()
    case = CASES[args.case]
    if args.response is None:
        print(prompt(case))
        return

    try:
        response = json.loads(args.response.read_text(encoding="utf-8"))
        print(json.dumps(score(case, response), indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
