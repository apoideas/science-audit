"""Context and completeness measures for a configurable tier selection."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

from .explore import analyze
from .analysis import ROUTES

DEFAULT = Path("configs/minor.toml")


def fingerprint(obj):
    return sha256(
        json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def census(config=DEFAULT):
    report, records = analyze(config)
    base = defaultdict(list)
    sources = {}
    for tag, file in report["plan"]["cohorts"].items():
        for record in json.loads((config.parent / file).read_text()):
            if record["citation_rank"]:
                base[tag, record["publication_year"]].append(record["cited_by_count"])
                sources[tag + str(record["citation_rank"])] = record
    counts = Counter(
        (r["cohort"], r["adjudicated_by"], r["final_evidence_level"]) for r in records
    )
    contexts = {}
    provenance = Counter()
    for record in records:
        tag = record["cohort"]
        key = tag + str(record["citation_rank"])
        year = record["publication_year"]
        row = sources[key]
        peers = base[tag, year]
        stage = record["adjudicated_by"]
        if stage not in ROUTES:
            raise ValueError(f"Unrecognized stage at {key}")
        field = (
            "top_finding_headline"
            if (row.get("top_finding_headline") or "").strip()
            else "executive_summary"
        )
        if not (row.get(field) or "").strip():
            raise ValueError(f"No available finding text at {key}")
        provenance[tag, stage, field] += 1
        contexts[key] = dict(
            doi=record["doi"],
            year=year,
            rank=record["citation_rank"],
            cohort=tag,
            title=record["title"],
            citations=record["cited_by_count"],
            peer_count=len(peers),
            peer_median=median(peers),
            level=record["final_evidence_level"],
            stage=stage,
            source_field=field,
            record_sha256=fingerprint(row),
            matrix=[[counts[tag, route, i] for i in range(4)] for route in ROUTES],
        )
    return {
        "config_sha256": report["config_sha256"],
        "selected": len(records),
        "unique_dois": report["unique_dois"],
        "source_counts": [
            dict(cohort=c, stage=s, field=f, count=n)
            for (c, s, f), n in sorted(provenance.items())
        ],
        "without_headline": sum(
            n for (_, _, f), n in provenance.items() if f == "executive_summary"
        ),
        "with_headline": sum(
            n for (_, _, f), n in provenance.items() if f == "top_finding_headline"
        ),
        "stages": {
            s: sum(n for (_, stage, _), n in provenance.items() if stage == s)
            for s in ROUTES
        },
        "contexts": contexts,
    }


if __name__ == "__main__":
    print(json.dumps(census(), indent=2, ensure_ascii=False))
