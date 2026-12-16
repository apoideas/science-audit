"""Validate finding coverage and bind the case pages to the archived records."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from ento_audit.release import COHORTS

DOCS = Path("docs")
SOURCE = DOCS / "manuscript"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate_sources():
    index = read(DOCS / "finding-index.json")
    data = read(DOCS / "case-data.json")
    sections = {p.name: p.read_text() for p in sorted(SOURCE.glob("[0-9][0-9]_*.md"))}
    body = "\n".join(sections.values())
    bibliography = (SOURCE / "references.bib").read_text()
    entries = re.findall(r"@\w+\{([^,]+),([\s\S]*?)\n\}", bibliography)
    bib = dict(entries)
    require(len(bib) == len(entries), "Duplicate citation key")
    labels = re.findall(r"#((?:eq|fig|def|prop|tbl):[\w-]+)", body)
    targets = set(re.findall(r"\[@([\w:-]+)\]", body))
    require(len(set(labels)) == len(labels), "Duplicate formal or graphical label")
    require(
        set(labels) | set(bib) == targets,
        f"Missing or unused references: {(set(labels) | set(bib)) ^ targets}",
    )
    require(
        body.count("$$") == 2 * sum(k.startswith("eq:") for k in labels),
        "Unnumbered display equation",
    )
    figures = read(SOURCE / "figures/figure_registry.json")["figures"]
    require(
        Counter(g["label"] for g in figures)
        == Counter(k for k in labels if k.startswith("fig:")),
        "Figure registry mismatch",
    )
    for g in figures:
        require(
            f"(figures/{g['filename']}){{#{g['label']} " in body,
            "Incorrect figure link",
        )
    expected = {}
    for tag, folder in zip(("E", "M"), COHORTS, strict=True):
        for r in read(Path("audits") / folder / "registry.json"):
            if r["citation_rank"] and r["final_triage_tier"] in (
                "L2_serious",
                "L3_misconduct",
            ):
                expected[tag + str(r["citation_rank"])] = (
                    r["doi"],
                    r["final_triage_tier"],
                )
    actual = {}
    for group, tier in (("profiles", "L3_misconduct"), ("serious", "L2_serious")):
        for record in index[group]:
            rank = record["rank"]
            doc = sections[record["section"]]
            key = record["citation"]
            paragraphs = [
                para
                for para in doc.split("\n\n")
                if re.match(r"\*\*" + rank + r"(?=\*| )", para)
            ]
            require(
                rank not in actual
                and len(paragraphs) == 1
                and f"[@{key}]" in (paragraphs[0] if group == "serious" else doc),
                f"{rank} missing or duplicate",
            )
            actual[rank] = (record["doi"], tier)
            require(
                "doi = {" + record["doi"] + "}" in bib[key], f"DOI mismatch for {rank}"
            )
            if group == "serious":
                require(
                    all("https://doi.org/" + u in doc for u in record["updates"]),
                    f"Update missing for {rank}",
                )
                continue
            source = Path(record["evidence"])
            evidence = read(source)
            require(
                hashlib.sha256(source.read_bytes()).hexdigest() == data[key]["sha256"],
                "Case data changed",
            )
            require(
                evidence["paper"]["doi"] == data[key]["doi"] == record["doi"],
                "Source mismatch",
            )
            require(
                len(evidence["confirmed_forensic_findings"])
                == len(record["findings"])
                == data[key]["finding_count"],
                "Incomplete case review",
            )
            require(
                all(doc.count(f"**{item}**") == 1 for item in record["findings"]),
                f"Missing finding in {rank}",
            )
            require(
                record["figure"] == key
                and f"{{#fig:{key} " in doc
                and f"[@fig:{key}]" in doc,
                f"Illustration missing from {rank}",
            )
    require(actual == expected, "Empirical referral and register coverage differ")
    return {
        "ranks": sorted(int(rank[1:]) for rank in actual),
        "profiles": len(index["profiles"]),
        "serious": len(index["serious"]),
        "findings": sum(len(x["findings"]) for x in index["profiles"]),
        "bibliography": len(bib),
        "labels": labels,
    }


if __name__ == "__main__":
    print(json.dumps(validate_sources(), indent=2))
