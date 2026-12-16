"""Validate the issue ledger and rerun selected conditional upper-tail checks."""

from collections import Counter
from decimal import Decimal
import json
from pathlib import Path
import re
import tomllib

from scipy.stats import f

VERSIONS = {
    "publishedVersion": "Published article",
    "repositoryText": "Repository text",
    "preprint": "Preprint",
    "acceptedVersion": "Accepted manuscript",
    "supplement": "Article and supplement",
    "supplementOnly": "Supplement only",
}
STATUSES = ("reported", "qualified", "recomputed", "unresolved")


def locator(source, n):
    return {"PDF": "PDF p. ", "XLSX": "Sheet ", "Web article": "Table "}.get(
        source["format"], "Passage "
    ) + str(n)


def inspected(entry, issue):
    return issue.get("additional_source", entry["source"])


def referrals():
    index = json.loads(Path("docs/finding-index.json").read_text())
    entries = json.loads(Path("docs/referrals.json").read_text())
    validate(
        entries,
        json.loads(Path("docs/publication/articles.json").read_text()),
        {
            r["rank"]: [[h] for h in r["findings"]]
            for r in index["profiles"] + index["serious"]
        },
    )
    return entries


def reviews():
    minor, other = ledger(), referrals()
    if minor.keys() & other.keys():
        raise ValueError("Duplicate screening")
    return minor | other


def ledger():
    checks = json.loads(Path("docs/fulltext.json").read_text())
    articles = json.loads(Path("docs/publication/articles.json").read_text())
    prompts = json.loads(Path("docs/minor-issues.json").read_text())
    validate(checks, articles, prompts)
    return checks


def validate(checks, articles, prompts):
    if set(checks) != set(prompts):
        raise ValueError("Missing or extra review ranks")
    for rank, entry in checks.items():
        article = articles[rank]
        source = entry["source"]
        digest = source.get("sha256", "")
        if (
            entry["doi"] != article["doi"]
            or source["version"] not in VERSIONS
            or source["format"] not in ("PDF", "BioC XML", "PMC HTML", "Web article")
            or not source["source_url"].startswith("https://")
            or (
                not re.fullmatch("[0-9a-f]{64}", digest)
                and not source.get("hash_unavailable")
            )
        ):
            raise ValueError(f"Invalid source for {rank}")
        if article["pdf"] and any(
            article["pdf"][key] != source[key]
            for key in ("pages", "sha256", "source_url")
        ):
            raise ValueError(f"Source archive mismatch at {rank}")
        if [i["issue"] for i in entry["issues"]] != [p[0] for p in prompts[rank]]:
            raise ValueError(f"Issue order mismatch at {rank}")
        for finding in entry["issues"]:
            n = finding["locator"]
            target = inspected(entry, finding)
            if "additional_source" in finding and (
                target["version"] not in ("supplement", "repositoryPDF")
                or target["format"] not in ("PDF", "XLSX")
                or not target["source_url"].startswith("https://")
                or not re.fullmatch("[0-9a-f]{64}", target["sha256"])
                or not 1
                <= finding["article_locator"]
                <= source.get("pages", source.get("last_passage", 0))
            ):
                raise ValueError(f"Invalid supplement at {rank}")
            if (
                type(n) is not int
                or n < 1
                or n > target.get("pages", target.get("last_passage", 0))
                or finding["status"] not in STATUSES
                or not finding["note"].strip()
            ):
                raise ValueError(f"Invalid finding at {rank}")


def interval(value):
    """Half of the last printed decimal place on either side, including ties."""
    x = Decimal(value)
    delta = Decimal(5).scaleb(x.as_tuple().exponent - 1)
    return float(x - delta), float(x + delta)


def probabilities(checks, config=Path("configs/probabilities.toml")):
    spec = tomllib.loads(config.read_text())
    alpha = spec["alpha"]
    if not 0 < alpha < 1:
        raise ValueError("Invalid alpha")
    rows = []
    for rank, value, d1, d2, reported in spec["tests"]:
        item = checks[rank]
        (finding,) = item["issues"]
        if (
            finding["status"] != "recomputed"
            or min(d1, d2) <= 0
            or float(value) <= 0
            or not 0 <= float(reported) <= 1
        ):
            raise ValueError(f"Invalid test for {rank}")
        low, high = interval(value)
        pmin, pmax = map(float, f.sf([high, low], d1, d2))
        rmin, rmax = interval(reported)
        rows.append(
            dict(
                rank=rank,
                source=locator(item["source"], finding["locator"]),
                F=value,
                df=[d1, d2],
                reported=reported,
                upper_tail=float(f.sf(float(value), d1, d2)),
                bounds=[pmin, pmax],
                disjoint=pmin > rmax or pmax < rmin,
                opposite_sides=(rmax < alpha <= pmin or pmax < alpha <= rmin),
            )
        )
    return dict(
        alpha=alpha,
        tests=rows,
        disjoint=sum(r["disjoint"] for r in rows),
        opposite_sides=sum(r["opposite_sides"] for r in rows),
    )


def numeric_index(entries):
    """Index source-note quantities for traceability, without asserting correctness."""
    index = {}
    for rank, entry in entries.items():
        rows = []
        for issue in entry["issues"]:
            tokens = re.findall(
                r"(?<![A-Za-z0-9_.])-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?",
                issue["note"],
            )
            values = [t.replace(",", "") for t in tokens]
            rows.append(
                dict(
                    issue=issue["issue"],
                    locator=issue["locator"],
                    source=inspected(entry, issue)["source_url"],
                    status=issue["status"],
                    literals=tokens,
                    values=[float(t) if "." in t else int(t) for t in values],
                )
            )
        index[rank] = dict(
            doi=entry["doi"], source_url=entry["source"]["source_url"], issues=rows
        )
    return index


def report():
    entries = ledger()
    return dict(
        entries=len(entries),
        quantities=numeric_index(entries),
        versions=Counter(e["source"]["version"] for e in entries.values()),
        formats=Counter(e["source"]["format"] for e in entries.values()),
        status=Counter(i["status"] for e in entries.values() for i in e["issues"]),
        probabilities=probabilities(entries),
    )


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
