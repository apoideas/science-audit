"""Check the print edition before template validation."""

import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

import pymupdf
import yaml
from PIL import Image

SOURCE = Path("docs/manuscript")
PAGES = [
    p.read_text().splitlines()[0].removeprefix("# ")
    for p in sorted(SOURCE.glob("[0-9][0-9]_*.md"))
    if not p.name.startswith("99_")
] + ["References and source notes"]


def normalize(text):
    return re.sub(r"[^\w]+", "", unicodedata.normalize("NFKC", text))


def check_numbers(directory):
    from collections import Counter

    labels = json.loads(Path("output/reports/atlas.json").read_text())
    base = directory / "_combined_manuscript"
    aux = base.with_suffix(".aux").read_text()
    tex = base.with_suffix(".tex").read_text()
    bbl = base.with_suffix(".bbl").read_text()
    if bbl.count(r"\bibitem") != labels["bibliography"]:
        raise ValueError("Bibliography count mismatch")
    counts = Counter()
    for key in labels["labels"]:
        kind = key.split(":")[0]
        counts[kind] += 1
        number = counts[kind]
        tag = r"\newlabel{" + key + "}{{"
        if kind in {"def", "prop"}:
            name = {"def": "Definition", "prop": "Proposition"}[kind]
            link = r"\hyperref[" + key + "]{" + name + " " + str(number) + "}"
            if (
                link not in tex
                or tag not in aux
                or r"\textbf{" + name + " " + str(number) + " " not in tex
            ):
                raise ValueError(f"Formal reference mismatch for {key}")
        elif tag + str(number) + "}" not in aux:
            raise ValueError(f"Numbering mismatch for {key}")
    return dict(counts)


def check_graphics():
    expected = hashlib.sha256(Path("docs/summary.json").read_bytes()).hexdigest()
    data = json.loads(Path("docs/case-data.json").read_text())
    paths = ["assets/graphical-abstract.png", "figures/levels.png", "figures/ranks.png"]
    for path in paths + [f"figures/{key}.png" for key in data]:
        with Image.open(SOURCE / path) as graphic:
            if graphic.info.get("SummarySHA256") != expected:
                raise ValueError(f"Stale {path}. Regenerate with scripts/figures.py")
            if path not in paths:
                digest = hashlib.sha256(
                    json.dumps(data[Path(path).stem], sort_keys=True).encode()
                ).hexdigest()
                if graphic.info.get("CaseSHA256") != digest:
                    raise ValueError(
                        f"Stale {path}. Regenerate with scripts/case_figures.py"
                    )
            graphic.verify()


def inspect_pdf(path):
    check_graphics()
    config = yaml.safe_load((SOURCE / "config.yaml").read_text())
    pages = []
    with pymupdf.open(path) as doc:
        if len(doc) < len(PAGES) + 1:
            raise ValueError(
                f"Expected cover, summary, atlas, register and references, found {len(doc)} pages"
            )
        authors = [a["name"] for a in config["authors"]]
        if doc.metadata["title"] != config["paper"]["title"] or any(
            a not in doc.metadata["author"] for a in authors
        ):
            raise ValueError("PDF publication metadata differs from config.yaml")
        for i, page in enumerate(doc):
            text = " ".join(page.get_text().split())
            terms = (
                PAGES[i - 1 : i]
                if i
                else [config["paper"]["title"], config["paper"]["subtitle"], *authors]
            )
            if (
                any(normalize(term) not in normalize(text) for term in terms)
                or "not-provided" in text
                or any(mark in text for mark in ("[?]", "??", "(?)", "�"))
            ):
                raise ValueError(
                    f"Page {i + 1} lacks its expected content or has unresolved fields"
                )
            words = page.get_text("words")
            if any(not page.rect.contains(pymupdf.Rect(*word[:4])) for word in words):
                raise ValueError(f"Text falls outside page {i + 1}")
            body = [w for w in words if w[1] > 48 and w[3] < page.rect.height - 48]
            if 1 <= i <= 5 and (
                len(body) < 300 or max(w[3] for w in body) < 0.82 * page.rect.height
            ):
                raise ValueError(f"Underfilled section on page {i + 1}")
            images = page.get_image_info()
            if (i in (0, 2, 3) or 7 <= i <= 16) and len(images) != 1:
                raise ValueError(f"Expected graphic missing on page {i + 1}")
            pages.append(
                {
                    "page": i + 1,
                    "heading": terms[0] if terms else "References continued",
                    "words": len(body),
                    "graphics": len(images),
                }
            )
    return {
        "numbered": check_numbers(path.parent),
        "pdf_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "pages": pages,
    }


def verify_manifest(root):
    manifest = root / "output/reports/artifact_manifest.json"
    entries = json.loads(manifest.read_text())["entries"]
    if "output/reports/page_checks.json" not in {e["path"] for e in entries}:
        raise ValueError("Missing page validation receipt")
    for entry in entries:
        path = root / entry["path"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError(f"Artifact changed after validation: {path}")


if __name__ == "__main__":
    if sys.argv[1] == "--verify-manifest":
        verify_manifest(Path.cwd())
    else:
        print(json.dumps(inspect_pdf(Path(sys.argv[1])), indent=2))
