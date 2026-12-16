"""Offline structural validation of the two archived Lean v3 releases."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from statistics import median

from ento_audit.analysis import ROUTES, combine, describe

COHORTS = {
    "entomology_top1000_2006": ("ento_top1000_since2006", 10, 15),
    "nature_science_top1000_2006": ("nature_science_top1000", 5, 3),
}
CONTROLS = ("synthetic_control", "retracted_control")
TIERS = {
    "clean": 0,
    "minor_hygiene": 1,
    "L2_minor": 2,
    "L2_serious": 2,
    "L3_misconduct": 3,
}


def evidence_digest(record):
    """Match the original, order-sensitive case writer."""
    payload = {k: v for k, v in record.items() if k != "evidence_sha256"}
    return hashlib.sha256(
        json.dumps(payload, indent=2, ensure_ascii=False).encode()
    ).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_cases(folder, papers):
    cases = folder / "l3_cases"
    expected = {
        r["doi"]: r for r in papers if r["final_triage_tier"] == "L3_misconduct"
    }
    manifest = json.loads((cases / "INDEX.json").read_text(encoding="utf-8"))
    for case in manifest:
        slug = case["case_slug"]
        require(slug and Path(slug).name == slug and slug != "..", "invalid case slug")
        row = expected.pop(case["doi"], None)
        require(row is not None, f"{slug} duplicate or unexpected case")
        for field, name in (
            ("dossier_md", "case_dossier.md"),
            ("evidence_json", "evidence.json"),
        ):
            path = cases / slug / name
            require(
                case[field] == str(path.relative_to(folder)) and path.is_file(),
                f"{slug} invalid {field}",
            )
        for field, name in (
            ("has_verify_py", "verify.py"),
            ("has_evidence_crop_png", "evidence_crop.png"),
        ):
            require(
                case[field] == (cases / slug / name).is_file(),
                f"{slug} invalid {field}",
            )
        data = json.loads((cases / slug / "evidence.json").read_text(encoding="utf-8"))
        require(
            data["case_id"] == slug
            and data["paper"]["doi"] == row["doi"]
            and data["paper"]["citation_rank_in_cohort"] == row["citation_rank"],
            f"{slug} identity mismatch",
        )
        require(
            data["evidence_sha256"] == evidence_digest(data), f"{slug} digest mismatch"
        )
    require(not expected, f"{len(expected)} missing cases")
    require(
        {c["case_slug"] for c in manifest}
        == {
            p.name
            for p in cases.iterdir()
            if p.is_dir() and not p.name.startswith((".", "__"))
        },
        "unindexed case folder",
    )
    return sum(c["has_verify_py"] for c in manifest)


def check_cohort(folder):
    label, synthetic, retracted = COHORTS[folder.name]
    raw = (folder / "registry.json").read_bytes()
    rows = json.loads(raw)
    counts = Counter(r["cohort"] for r in rows)
    require(
        counts == {label: 1000, CONTROLS[0]: synthetic, CONTROLS[1]: retracted},
        "unexpected cohort sizes",
    )
    with (folder / "registry.csv").open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        require(
            sorted(reader.fieldnames or []) == sorted(rows[0]), "CSV header mismatch"
        )
        csv_rows = list(reader)
    require(len(rows) == len(csv_rows), "CSV row count mismatch")
    for i, (row, exported) in enumerate(zip(rows, csv_rows), 1):
        require(
            {k: "" if v is None else str(v) for k, v in row.items()} == exported,
            f"CSV differs at record {i}",
        )
        level = row["final_evidence_level"]
        require(
            type(level) is int and 0 <= level <= 3,
            f"invalid evidence level at record {i}",
        )
        require(row["adjudicated_by"] in ROUTES, f"invalid adjudicator at record {i}")
        require(row["final_triage_tier"] in TIERS, f"invalid tier at record {i}")
        require(
            (row["citation_rank"] is None) == (row["cohort"] in CONTROLS),
            f"invalid control rank at {i}",
        )
    papers = sorted(
        (r for r in rows if r["cohort"] == label), key=lambda r: r["citation_rank"]
    )
    dois = {r["doi"].strip().lower() for r in papers}
    require(len(dois) == 1000 and all(dois), "duplicate or empty DOI")
    citations = [r["cited_by_count"] for r in papers]
    require(
        [r["citation_rank"] for r in papers] == list(range(1, 1001))
        and citations == sorted(citations, reverse=True),
        "invalid citation ranks",
    )
    tiers = Counter(r["final_triage_tier"] for r in papers)
    records = {
        r["doi"].strip().lower(): {
            "rank": r["citation_rank"],
            "tier": r["final_triage_tier"],
            "citations": r["cited_by_count"],
        }
        for r in papers
    }
    return records, {
        "middle_counts": citations[len(citations) // 2 - 1 : len(citations) // 2 + 1],
        "median_ranks": [len(papers) // 2, len(papers) // 2 + 1],
        "percent": {k: 100 * v / len(papers) for k, v in tiers.items()},
        "registry_sha256": hashlib.sha256(raw).hexdigest(),
        "empirical": len(papers),
        "citations": sum(citations),
        "median": median(citations),
        "tiers": dict(tiers),
        "evidence_level_3": sum(r["final_evidence_level"] == 3 for r in papers),
        "controls": {
            c: dict(Counter(r["final_triage_tier"] for r in rows if r["cohort"] == c))
            for c in CONTROLS
        },
        **describe(papers, rows),
        "scripts": check_cases(folder, papers),
    }


def summary(root):
    groups = {}
    records = {}
    for name in COHORTS:
        try:
            records[name], groups[name] = check_cohort(root / name)
        except (
            ValueError,
            KeyError,
            TypeError,
            OSError,
            AttributeError,
            csv.Error,
        ) as exc:
            raise ValueError(f"{name} — {exc}") from exc
    a, b = records.values()
    x, y = groups.values()
    evidence = sum(g["evidence_level_3"] for g in groups.values())
    return {
        "pooled": combine(groups, a.keys() | b.keys()),
        "distinct_dois": len(a.keys() | b.keys()),
        "overlap": {
            doi: {name: rows[doi] for name, rows in records.items()}
            for doi in sorted(a.keys() & b.keys())
        },
        "cohorts": groups,
        "controls_per_cohort": {
            name: sum(sum(c.values()) for c in g["controls"].values())
            for name, g in groups.items()
        },
        "controls_total": {
            c: sum(sum(g["controls"][c].values()) for g in groups.values())
            for c in CONTROLS
        },
        "synthetic_l3": sum(
            g["controls"]["synthetic_control"].get("L3_misconduct", 0)
            for g in groups.values()
        ),
        "evidence_level_3": evidence,
        "excess_over_triage": evidence
        - sum(g["tiers"].get("L3_misconduct", 0) for g in groups.values()),
        "difference_points": {
            k: round(x["percent"].get(k, 0) - y["percent"].get(k, 0), 2)
            for k in ("L3_misconduct", "L2_serious")
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("audits"))
    args = parser.parse_args()
    try:
        print(json.dumps(summary(args.root), indent=2, sort_keys=True))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
