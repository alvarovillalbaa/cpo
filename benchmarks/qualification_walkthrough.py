"""Replay a synthetic ticket-routing cycle using the public CPO API.

Run from the root with python -m benchmarks.qualification_walkthrough.
The response table is scripted. The optimizer makes the actual decision.
"""

import argparse
from dataclasses import asdict
import json

from cpo import Observation, Row, run_cycle


CURRENT = "Route each ticket by its main topic."
PROMPTS = {
    "broad": "Prefer a broad match across topics.",
    "priority": "Prioritize delivery and billing queues.",
    "guarded": "Check disputed charges before matching the main topic.",
}
TRAIN = [Row("example", "Billing")]
VALIDATION = [Row("v1", "Billing"), Row("v2", "Delivery"),
              Row("v3", "Returns"), Row("v4", "Delivery")]
HOLDOUT = [
    Row("Disputed charge", "Billing", critical=True),
    Row("Missing coupon", "Billing"),
    Row("Invoice copy", "Billing"),
    Row("Late parcel", "Delivery"),
    Row("Lost parcel", "Delivery"),
    Row("Split shipment", "Delivery"),
    Row("Unused item", "Returns"),
    Row("Damaged return", "Returns"),
    Row("Oversized parcel", "Returns"),
]
# Synthetic exact outcomes in HOLDOUT order. Neither search callback reads them.
PASSES = {
    CURRENT: "101100110",
    PROMPTS["broad"]: "011111111",
    PROMPTS["priority"]: "111111100",
    PROMPTS["guarded"]: "111110110",
}


def run(variant="broad", budget=9, minimum_gain=1):
    """Select a challenger on separate examples, then score both on nine tickets."""
    def evaluate(prompt, row):
        passed = prompt != CURRENT or row.id in {"v1", "v2"}
        return Observation(passed, {} if passed else {"topic": row.family})

    def propose(parent, feedback, history, width):
        return [PROMPTS[variant]]

    def qualify(prompt, row, repeat):
        return PASSES[prompt][HOLDOUT.index(row)] == "1"

    result = run_cycle(CURRENT, TRAIN, VALIDATION, HOLDOUT, evaluate, propose,
                       rounds=1, train_per_round=1, metric_limit=budget,
                       minimum_gain=minimum_gain, qualify=qualify, seed=7)
    return {
        "variant": variant, "budget": budget, "minimum_gain": minimum_gain,
        "promoted": result.promoted, "search_calls": result.search.evaluations,
        "holdout_calls": result.qualification_evaluations,
        "chosen": result.prompt, "selected": result.search.prompt,
        "pairs": [asdict(outcome) for outcome in result.outcomes],
    }


def matrix():
    """Compact snapshot used by the standalone page. All decisions come from run_cycle."""
    runs, pairs = [], {}
    for variant in PROMPTS:
        for budget in (4, 9):
            for minimum in (1, 2, 3):
                result = run(variant, budget, minimum)
                rows = result.pop("pairs")
                if rows:
                    pairs[variant] = rows
                runs.append(result)
    return {"runs": runs, "pairs": pairs, "prompts": PROMPTS,
            "families": {row.id: row.family for row in HOLDOUT}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=PROMPTS, default="broad")
    parser.add_argument("--budget", type=int, choices=(4, 9), default=9)
    parser.add_argument("--minimum-gain", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--matrix", action="store_true", help="Print all offline scenarios as JSON")
    args = parser.parse_args()
    if args.matrix:
        print(json.dumps(matrix(), separators=(",", ":"), sort_keys=True))
        return
    record = run(args.variant, args.budget, args.minimum_gain)
    print("Selected in search:", record["selected"])
    print("Search calls:", record["search_calls"], "  Holdout calls:", record["holdout_calls"])
    if not record["pairs"]:
        print("No challenger qualified for a holdout comparison.")
    for row in record["pairs"]:
        print("{:<20}  {} -> {}{}".format(row["row_id"], int(row["incumbent_passed"]),
                                          int(row["challenger_passed"]),
                                          "  critical" if row["critical"] else ""))
    print("PROMOTE" if record["promoted"] else "KEEP CURRENT", " / ", record["chosen"])


if __name__ == "__main__":
    main()
