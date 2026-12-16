"""Check the contracted seven-page print edition after template validation."""

import hashlib
import json
import sys
from pathlib import Path

import pymupdf
import yaml
from PIL import Image

SOURCE = Path("docs/manuscript")
PAGES = [
    "What can a reader reproduce?",
    "Why 37 signals yielded ten cases",
    "How the two cohorts differ",
    "What the controls actually test",
    "From a registry entry to a review",
    "References and source notes",
]


def check_graphics():
    expected = hashlib.sha256(Path("docs/summary.json").read_bytes()).hexdigest()
    for path in (
        "assets/graphical-abstract.png",
        "figures/levels.png",
        "figures/ranks.png",
    ):
        with Image.open(SOURCE / path) as graphic:
            if graphic.info.get("SummarySHA256") != expected:
                raise ValueError(f"Stale {path}. Regenerate with scripts/figures.py")
            graphic.verify()


def inspect_pdf(path):
    check_graphics()
    config = yaml.safe_load((SOURCE / "config.yaml").read_text())
    pages = []
    with pymupdf.open(path) as doc:
        if len(doc) != 7:
            raise ValueError(
                f"Expected cover, five sections and references, found {len(doc)} pages"
            )
        authors = [a["name"] for a in config["authors"]]
        if doc.metadata["title"] != config["paper"]["title"] or any(
            a not in doc.metadata["author"] for a in authors
        ):
            raise ValueError("PDF publication metadata differs from config.yaml")
        for i, page in enumerate(doc):
            text = " ".join(page.get_text().split())
            terms = (
                [PAGES[i - 1]]
                if i
                else [config["paper"]["title"], config["paper"]["subtitle"], *authors]
            )
            if (
                any(term not in text for term in terms)
                or "not-provided" in text
                or "[?]" in text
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
            if i in (0, 2, 3) and not images:
                raise ValueError(f"Expected graphic missing on page {i + 1}")
            pages.append(
                {
                    "page": i + 1,
                    "heading": terms[0],
                    "words": len(body),
                    "graphics": len(images),
                }
            )
    return {"pdf_sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "pages": pages}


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
