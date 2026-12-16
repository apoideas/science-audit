"""Render issue copy into a pair of rank-ordered, paginated manuscript sections."""

import argparse
import json
from pathlib import Path
from ento_audit.minor import census
from ento_audit.analysis import ROUTES

DOCS = Path("docs")
SOURCE = DOCS / "manuscript"
GROUPS = {"E": "Entomology", "M": "Nature and Science"}
STAGES = dict(zip(ROUTES, ("initial", "2A", "2B"), strict=True))


def batches(items):
    # Preserve rank order. Reserve extra space for longer multi-contrast checks.
    while items:
        count = (
            2
            if len(items) == 4
            or any(n["rank"] in {"E246", "E632", "E876", "M955"} for n in items[:3])
            else 3
        )
        yield items[:count]
        items = items[count:]


def generate(check=False):
    contexts = census()["contexts"]
    registry = SOURCE / "figures/figure_registry.json"
    info = json.loads(registry.read_text())
    figures = [f for f in info["figures"] if not f["label"].startswith("fig:minor-")]
    records = json.loads((DOCS / "finding-index.json").read_text())["minor"]
    questions = json.loads((DOCS / "minor-issues.json").read_text())
    if list(contexts) != [r["rank"] for r in records] or set(questions) != set(
        contexts
    ):
        raise ValueError("Minor L2 selection, review copy and index differ")
    outputs = {}
    for tag, group in GROUPS.items():
        rows = [r for r in records if r["rank"].startswith(tag)]
        parts = []
        for i, batch in enumerate(batches(rows)):
            title = f"Minor L2 — {group}"
            span = f"{batch[0]['rank']} to {batch[-1]['rank']}"
            if i == 0:
                parts.append(r"\RegisterGroup{" + title + "}\n\n" + r"\MinorStyle")
            else:
                parts.append(
                    r"\clearpage" + "\n\n" + r"\MinorBand{" + title + " — " + span + "}"
                )
            for record in batch:
                key = record["rank"]
                row = contexts[key]
                label = "fig:" + record["figure"]
                stage = STAGES[row["stage"]]
                origin = (
                    "Headline"
                    if row["source_field"] == "top_finding_headline"
                    else "Summary only"
                )
                cell = row["matrix"][ROUTES.index(row["stage"])][row["level"]]
                route = "initial screening" if stage == "initial" else "stage " + stage
                caption = f"{key} was one of {cell} minor L2 entries in this cohort ending at {route} with numerical level {row['level']}."
                if cell == 1:
                    caption = caption.replace(
                        "one of 1 minor L2 entries", "the only minor L2 entry"
                    )
                alt = f"{key} had {row['citations']} citations. Median {row['peer_median']:g}. Stage {stage}, level {row['level']}."
                file = record["figure"] + ".png"
                figures.append(
                    dict(
                        label=label,
                        filename=file,
                        generated_by="scripts/minor_figures.py",
                        caption=caption,
                        metadata={"alt_text": alt},
                    )
                )
                if [item[0] for item in questions[key]] != record["findings"] or record[
                    "source_field"
                ] != row["source_field"]:
                    raise ValueError("Issue or provenance drift at " + key)
                updates = "".join(
                    f" [Publisher notice](https://doi.org/{doi})"
                    for doi in record["updates"]
                )
                parts.extend(
                    [
                        "## " + record["paper_heading"],
                        f"[@{record['citation']}] · [@{label}] · {origin}" + updates,
                        f'![{caption}](figures/{file}){{#{label} width=97% fig-alt="{alt}"}}',
                    ]
                )
                for issue, text in questions[key]:
                    parts.extend(["### " + issue, text])
        outputs[SOURCE / rows[0]["section"]] = "\n\n".join(parts) + "\n"
    info["figures"] = figures
    outputs[registry] = json.dumps(info, indent=2, ensure_ascii=False) + "\n"
    for path, text in outputs.items():
        if check:
            if path.read_text() != text:
                raise ValueError(f"Stale generated source {path}")
        else:
            path.write_text(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    generate(parser.parse_args().check)
