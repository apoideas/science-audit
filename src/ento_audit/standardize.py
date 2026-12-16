"""Direct standardization on common strata for two ranked cohorts."""

import argparse
from collections import Counter
import json
from pathlib import Path

from ento_audit.explore import analyze
from ento_audit.analysis import TIERS


def compare(rows, cohorts, tiers, by="publication_year"):
    """Use the combined selected population in strata present in both cohorts."""
    if len(cohorts) != 2 or len(set(cohorts)) != 2:
        raise ValueError("Specify two distinct cohorts")
    if not tiers or set(tiers) - set(TIERS):
        raise ValueError("Select one or more valid final tiers")
    totals = {c: Counter() for c in cohorts}
    events = {c: Counter() for c in cohorts}
    for row in rows:
        c = row["cohort"]
        stratum = row[by]
        totals[c][stratum] += 1
        events[c][stratum] += int(row["final_triage_tier"] in tiers)
    a, b = cohorts
    common = sorted(totals[a].keys() & totals[b].keys())
    if not common:
        raise ValueError("No common strata in selected records")
    mass = {s: totals[a][s] + totals[b][s] for s in common}

    def rate(c, s):
        return events[c][s] / totals[c][s]

    def standardized(c, omit=None):
        keys = [s for s in common if s != omit]
        return (
            100 * sum(mass[s] * rate(c, s) for s in keys) / sum(mass[s] for s in keys)
        )

    def pooled(c, keys):
        return 100 * sum(events[c][s] for s in keys) / sum(totals[c][s] for s in keys)

    raw = {c: pooled(c, totals[c]) for c in cohorts}
    restricted = {c: pooled(c, common) for c in cohorts}
    adjusted = {c: standardized(c) for c in cohorts}

    def summary(values):
        return {
            "percent": {c: round(values[c], 3) for c in cohorts},
            "gap_pp": round(values[a] - values[b], 3),
        }

    gaps = (
        {str(s): round(standardized(a, s) - standardized(b, s), 3) for s in common}
        if len(common) > 1
        else {}
    )
    return {
        "by": by,
        "cohorts": list(cohorts),
        "tiers": sorted(set(tiers)),
        "unrestricted": summary(raw),
        "common_support": summary(restricted),
        "standardized": summary(adjusted),
        "excluded": {
            c: totals[c].total() - sum(totals[c][s] for s in common) for c in cohorts
        },
        "strata": [
            {
                "value": s,
                "pooled_count": mass[s],
                "cells": {
                    c: {"n": totals[c][s], "events": events[c][s]} for c in cohorts
                },
            }
            for s in common
        ],
        "omit_one_gap_pp": gaps,
        "range_pp": [min(gaps.values()), max(gaps.values())] if gaps else None,
    }


def run(config, by, tiers):
    plan, rows = analyze(config)
    return {
        "config_sha256": plan["config_sha256"],
        "inputs": plan["inputs"],
        "comparison": compare(rows, list(plan["inputs"]), tiers, by),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument(
        "--by",
        choices=["publication_year", "rank_block", "journal"],
        default="publication_year",
    )
    parser.add_argument(
        "--tiers",
        nargs="+",
        choices=sorted(TIERS),
        default=["L2_serious", "L3_misconduct"],
    )
    args = parser.parse_args()
    print(json.dumps(run(args.config, args.by, args.tiers), indent=2, sort_keys=True))
