"""Read the injected control itself and independently recompute the displayed statistics."""

import json
import math
import re

from scipy.stats import t
from ento_audit.phase1_gate_and_lock import inject_synthetic_perturbation


def calculate(passage):
    count = re.search(r"N = (\d+).*?exactly ([\d.]+)%", passage, re.S)
    test = re.search(r"t\((\d+)\) = ([\d.]+), p = ([\d.]+)\)", passage)
    if not count or not test:
        raise ValueError("Control text changed. Review the worked example.")
    n = int(count[1])
    percentage = float(count[2])
    df, statistic, reported = int(test[1]), float(test[2]), float(test[3])
    lower = math.floor(n * percentage / 100)
    upper = math.ceil(n * percentage / 100)
    digits = len(count[2].partition(".")[2])
    return {
        "n": n,
        "reported_percent": percentage,
        "adjacent_counts": [lower, upper],
        "adjacent_percentages": [round(100 * k / n, 2) for k in (lower, upper)],
        "feasible": any(
            round(100 * k / n, digits) == percentage for k in (lower, upper)
        ),
        "degrees_of_freedom": df,
        "t": statistic,
        "reported_p": reported,
        "two_sided_p": round(float(2 * t.sf(abs(statistic), df)), 4),
    }


if __name__ == "__main__":
    passage, _ = inject_synthetic_perturbation("", "grim_impossible_pct")
    print(json.dumps(calculate(passage), indent=2))
