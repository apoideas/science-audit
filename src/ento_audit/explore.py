"""Configurable descriptive analysis of ranked registries, separate from release checks."""

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import tomllib
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ento_audit.analysis import TIERS
from ento_audit.release import CONTROLS

Positive = Annotated[int, Field(gt=0)]
Level = Annotated[int, Field(ge=0, le=3)]
Group = Literal[
    "cohort",
    "final_triage_tier",
    "final_evidence_level",
    "adjudicated_by",
    "publication_year",
    "rank_block",
    "journal",
]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Filters(StrictModel):
    tiers: list[str] | None = Field(default=None, min_length=1)
    levels: list[Level] | None = Field(default=None, min_length=1)
    require_headline: bool = False
    rank_min: Positive = 1
    rank_max: Positive | None = None
    year_min: Positive = 1
    year_max: Positive | None = None

    @model_validator(mode="after")
    def check_filters(self) -> Self:
        if self.tiers and set(self.tiers).difference(TIERS):
            raise ValueError("unknown tier in filters")
        if self.rank_max is not None and self.rank_max < self.rank_min:
            raise ValueError("rank_max precedes rank_min")
        if self.year_max is not None and self.year_max < self.year_min:
            raise ValueError("year_max precedes year_min")
        return self

    def matches(self, row: dict) -> bool:
        rank, year = row["citation_rank"], row["publication_year"]
        return (
            (self.tiers is None or row["final_triage_tier"] in self.tiers)
            and (self.levels is None or row["final_evidence_level"] in self.levels)
            and (not self.require_headline or row.get("has_headline", False))
            and self.rank_min <= rank
            and (self.rank_max is None or rank <= self.rank_max)
            and self.year_min <= year
            and (self.year_max is None or year <= self.year_max)
        )


class Plan(StrictModel):
    cohorts: dict[str, str] = Field(min_length=1)
    block_width: Positive = 100
    limit_per_cohort: Positive | None = None
    group_by: list[Group] = Field(
        default_factory=lambda: ["cohort", "final_triage_tier"], min_length=1
    )
    filters: Filters = Field(default_factory=Filters)

    @model_validator(mode="after")
    def check_settings(self) -> Self:
        for name, path in self.cohorts.items():
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name) or not path.strip():
                raise ValueError("expected a short cohort identifier and nonempty path")
        if len(set(self.group_by)) != len(self.group_by):
            raise ValueError("duplicate grouping dimension")
        return self


class Paper(BaseModel):
    model_config = ConfigDict(strict=True, str_strip_whitespace=True, str_min_length=1)
    cohort: str
    citation_rank: Positive
    doi: str
    title: str
    journal: str
    publication_year: Positive
    cited_by_count: int = Field(ge=0)
    final_triage_tier: str
    final_evidence_level: Level
    adjudicated_by: str


def normalize_doi(value: str) -> str:
    doi = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", value.strip().lower())
    if not re.fullmatch(r"10\.\d{4,9}/\S+", doi):
        raise ValueError(f"invalid DOI {value!r}")
    return doi


def load_registry(path: Path, alias: str, width: int):
    raw = path.read_bytes()
    rows = json.loads(raw)
    if not isinstance(rows, list):
        raise ValueError(f"{alias}: expected an array")
    papers = []
    controls = Counter()
    ranks = set()
    dois = set()
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError(f"{alias} row {i}: expected a record")
        if row.get("cohort") in CONTROLS:
            if row.get("citation_rank") is not None:
                raise ValueError(f"{alias} row {i}: ranked control")
            controls[row["cohort"]] += 1
            continue
        paper = Paper.model_validate(row)
        doi = normalize_doi(paper.doi)
        rank = paper.citation_rank
        if paper.cohort in CONTROLS or paper.final_triage_tier not in TIERS:
            raise ValueError(f"{alias} row {i}: invalid empirical label or tier")
        if rank in ranks or doi in dois:
            raise ValueError(f"{alias} row {i}: duplicate rank or DOI")
        ranks.add(rank)
        dois.add(doi)
        start = (rank - 1) // width * width + 1
        headline = row.get("top_finding_headline")
        papers.append(
            {
                **paper.model_dump(),
                "has_headline": isinstance(headline, str) and bool(headline.strip()),
                "source_cohort": paper.cohort,
                "cohort": alias,
                "doi": doi,
                "rank_block": start,
            }
        )
    if len({p["source_cohort"] for p in papers}) != 1:
        raise ValueError(f"{alias}: expected exactly one empirical cohort")
    papers.sort(key=lambda p: p["citation_rank"])
    return papers, {
        "sha256": sha256(raw).hexdigest(),
        "excluded_controls": dict(controls),
        "empirical": len(papers),
    }


def counts(total: int, selected: int):
    return {
        "empirical": total,
        "selected": selected,
        "fraction": selected / total if total else None,
    }


def breakdown(papers, selected, dimension):
    """Summarize inclusion against each group's original empirical denominator."""
    denominator = Counter(row[dimension] for row in papers)
    included = Counter(row[dimension] for row in selected)
    return [
        {"value": key, **counts(total, included[key])}
        for key, total in sorted(denominator.items())
    ]


def overlap(selected):
    by_doi = defaultdict(list)
    for row in selected:
        by_doi[row["doi"]].append(
            {
                "cohort": row["cohort"],
                "rank": row["citation_rank"],
                "tier": row["final_triage_tier"],
            }
        )
    return {
        "unique_dois": len(by_doi),
        "shared_dois": {doi: refs for doi, refs in by_doi.items() if len(refs) > 1},
    }


def analyze(config: Path):
    raw = config.read_bytes()
    plan = Plan.model_validate(tomllib.loads(raw.decode("utf-8")))
    inputs = {}
    papers = []
    selected = []
    seen = set()
    for alias, relative in plan.cohorts.items():
        rows, metadata = load_registry(
            config.parent / relative, alias, plan.block_width
        )
        if metadata["sha256"] in seen:
            raise ValueError("duplicate registry input")
        seen.add(metadata["sha256"])
        inputs[alias] = metadata
        papers.extend(rows)
        eligible = [p for p in rows if plan.filters.matches(p)]
        selected.extend(eligible[: plan.limit_per_cohort])
        for row in rows:
            del row["has_headline"]
    # Keep older profile receipts byte-stable when neither extension is active.
    settings = plan.model_dump()
    if plan.limit_per_cohort is None:
        settings.pop("limit_per_cohort")
    if not plan.filters.require_headline:
        settings["filters"].pop("require_headline")
    return {
        "schema_version": 1,
        "config_sha256": sha256(raw).hexdigest(),
        "plan": settings,
        "inputs": inputs,
        "totals": counts(len(papers), len(selected)),
        "groups": {key: breakdown(papers, selected, key) for key in plan.group_by},
        **overlap(selected),
    }, selected


def write_analysis(config: Path, output: Path):
    report, papers = analyze(config)
    sources = {
        config.resolve(),
        *(
            (config.parent / name).resolve()
            for name in report["plan"]["cohorts"].values()
        ),
    }
    if any(
        (output / name).resolve() in sources for name in ("papers.csv", "analysis.json")
    ):
        raise ValueError("output would replace an input")
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(
        stream,
        fieldnames=[*Paper.model_fields, "source_cohort", "rank_block"],
        lineterminator="\n",
    )
    writer.writeheader()
    writer.writerows(papers)
    payload = stream.getvalue().encode()
    report["papers_csv_sha256"] = sha256(payload).hexdigest()
    output.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=output) as tmp:
        table = Path(tmp) / "papers.csv"
        summary = Path(tmp) / "analysis.json"
        table.write_bytes(payload)
        summary.write_text(
            json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        table.replace(output / table.name)
        summary.replace(output / summary.name)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = write_analysis(args.config, args.output)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result["totals"], sort_keys=True))


if __name__ == "__main__":
    main()
