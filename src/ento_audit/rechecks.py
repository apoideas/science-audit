"""Conditional source checks. Keep the test assumptions with every result."""

from collections import Counter
import json
import math
from pathlib import Path
import tomllib
from scipy.stats import chi2, f, chi2_contingency, norm, t
from .fulltext import reviews, numeric_index, referrals


def tail(test, x):
    match test:
        case "Chi-square":
            value, df = x
            if value < 0 or df <= 0:
                raise ValueError(test)
            return float(chi2.sf(value, df))
        case "One-sample t":
            mean, null, se, df = x
            if se <= 0 or df <= 0:
                raise ValueError(test)
            return float(2 * t.sf(abs(mean - null) / se, df))
        case "Pearson":
            r, n = x
            if abs(r) >= 1 or n <= 2 or type(n) is not int:
                raise ValueError(test)
            return float(2 * t.sf(abs(r) * math.sqrt((n - 2) / (1 - r * r)), n - 2))
        case "Normal":
            (z,) = x
            return float(2 * norm.sf(abs(z)))
        case "Normal ratio":
            difference, se = x
            if se <= 0:
                raise ValueError(test)
            return tail("Normal", [difference / se])
        case "Minimum rank p":
            a, b = x
            if min(a, b) < 1:
                raise ValueError(test)
            return 2 / math.comb(a + b, a)
        case _:
            raise ValueError(test)


def report(config=Path("configs/rechecks.toml")):
    spec = tomllib.loads(config.read_text())
    entries = reviews()
    index = json.loads(Path("docs/finding-index.json").read_text())
    tiers = {
        tier: Counter(i["status"] for r in rows for i in entries[r["rank"]]["issues"])
        for tier, rows in index.items()
    }
    totals = sum(tiers.values(), Counter())
    tests = []
    for rank, test, x in spec["tests"]:
        (issue,) = entries[rank]["issues"]
        p = tail(test, x)
        if issue["status"] != "recomputed" or not 0 <= p <= 1:
            raise ValueError(rank)
        tests.append(dict(rank=rank, test=test, inputs=x, p=p, issue=issue["issue"]))
    area = spec["area"]
    if (
        area["rank"] != "M513"
        or entries["M513"]["issues"][0]["status"] != "recomputed"
        or not math.isfinite(area["plotted"])
        or area["plotted"] <= 0
    ):
        raise ValueError("Invalid M513 reference area")
    points = list(zip(area["minutes"], area["readings"], strict=True))
    if len(points) < 2 or any(b <= a for (a, _), (b, _) in zip(points, points[1:])):
        raise ValueError("Invalid time grid")
    area["segments"] = [
        (b - a) * (y + z) / 2 for (a, y), (b, z) in zip(points, points[1:])
    ]
    area["total"] = sum(area["segments"])
    area["unit_spacing"] = sum(
        (y + z) / 2 for (_, y), (_, z) in zip(points, points[1:])
    )
    area["ratio"] = area["total"] / area["plotted"]
    return dict(
        M311=[dict(inputs=x, p=float(f.sf(*x))) for x in spec["M311"]["tests"]],
        E987=[
            dict(counts=x, p=float(chi2_contingency(x).pvalue))
            for x in spec["E987"]["counts"]
        ],
        tiers=tiers,
        status=totals,
        tests=tests,
        area=area,
        quantities=numeric_index(referrals()),
        supplemental_checks=sum(
            "additional_source" in i for e in entries.values() for i in e["issues"]
        ),
    )


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
