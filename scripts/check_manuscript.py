"""Check the print edition before template validation."""

import hashlib
import json
import re
import sys
import unicodedata
from urllib.parse import unquote
from pathlib import Path

import pymupdf
import yaml
from PIL import Image

if __package__:
    from . import abstracts
else:
    import abstracts

FRONT = len(abstracts.HEADINGS)
FIRST_BODY = FRONT + 1  # zero-based index following the printed contents
SOURCE = Path("docs/manuscript")
SECTIONS = [
    p for p in sorted(SOURCE.glob("[0-9][0-9]_*.md")) if not p.name.startswith("99_")
]


CHUNKS = [part.strip() for p in SECTIONS for part in p.read_text().split(r"\clearpage")]
PAPER_PAGES = {
    heading: i
    for i, chunk in enumerate(CHUNKS, FIRST_BODY + 1)
    for heading in re.findall(r"^## (.+)$", chunk, re.M)
}


ASSESSMENTS = {
    rank: i
    for i, chunk in enumerate(CHUNKS, FIRST_BODY + 1)
    for rank in re.findall(r"^\*\*Evidence for ([EM]\d+)", chunk, re.M)
}


def page_title(chunk):
    line = chunk.splitlines()[0].removeprefix(r"\MinorBand{")
    return line.removeprefix("\\RegisterGroup{").removesuffix("}").lstrip("# ")


PAGES = [
    *abstracts.HEADINGS[1:],
    "Table of contents",
    *[page_title(p) for p in CHUNKS],
    "References and source notes",
]


def check_navigation(doc):
    """Match every printed contents link and Results bookmark to its source page."""
    toc = doc.get_toc()
    contents = doc[FRONT]
    if toc[:FRONT] != [[1, h, n] for n, h in enumerate(abstracts.HEADINGS, 1)]:
        raise ValueError("Missing graphical abstract bookmarks")
    targets = {link.get("page") for link in contents.get_links()}
    if not set(range(FRONT)) <= targets:
        raise ValueError("Missing contents links to graphical abstracts")
    for number, heading in enumerate(PAGES[FRONT:], FIRST_BODY):
        if number - FIRST_BODY < len(CHUNKS) and CHUNKS[number - FIRST_BODY].startswith(
            r"\MinorBand"
        ):
            continue
        if number not in targets or normalize(heading) not in normalize(
            contents.get_text()
        ):
            raise ValueError(f"Contents link or title missing for {heading}")
    start = next(
        (
            i
            for i, (level, name, _) in enumerate(toc)
            if level == 1 and name.endswith(" Results")
        ),
        None,
    )
    if start is None:
        raise ValueError("Missing Results bookmark")
    major = toc[start][1].split()[0]
    destinations = {
        name.split()[0]: page - 1 for level, name, page in toc if level == 2
    }
    index = json.loads(Path("docs/finding-index.json").read_text())
    entries = index["profiles"] + index["serious"] + index["minor"]
    for sheet, ranks in [
        (4, ["E523", "E807", "E240"]),
        (5, ["E815", "E636", "E391", "M830"]),
    ]:
        expected_pages = [
            destinations[f"{major}.{i}"]
            for rank in ranks
            for i, r in enumerate(entries, 1)
            if r["rank"] == rank
        ]
        if [
            link.get("page")
            for link in sorted(doc[sheet].get_links(), key=lambda link: link["from"].y0)
        ] != expected_pages:
            raise ValueError(f"Example links differ on page {sheet + 1}")
    actual = []
    for level, name, page in toc[start + 1 :]:
        if level == 1:
            break
        if level == 2 and name.startswith(("Serious L2", "Minor L2", "L3 evidence")):
            continue
        actual.append((level, normalize(name), page))
    expected = []
    data = json.loads(Path("output/reports/atlas.json").read_text())
    links = {link.get("uri", "").lower() for page in doc for link in page.get_links()}
    from ento_audit.fulltext import reviews, inspected

    reviewed = reviews()
    by_heading = {
        r["paper_heading"]: r["rank"]
        for group in json.loads(Path("docs/finding-index.json").read_text()).values()
        for r in group
    }
    for n, item in enumerate(data["navigation"], 1):
        page = PAPER_PAGES[item["paper"]]
        rank = by_heading[item["paper"]]
        if rank in reviewed:
            review = reviewed.pop(rank)
            printed = doc[ASSESSMENTS.get(rank, page) - 1]
            urls = {unquote(link.get("uri", "")) for link in printed.get_links()}
            if unquote(review["source"]["source_url"]) not in urls:
                raise ValueError(f"Source link missing at {rank}")
            page_text = normalize(printed.get_text())
            for issue in review["issues"]:
                if (
                    unquote(inspected(review, issue)["source_url"]) not in urls
                    or normalize(issue["note"]) not in page_text
                ):
                    raise ValueError(f"Source assessment missing at {rank}")
        number = f"{major}.{n}"
        expected.append((2, normalize(number + " " + item["paper"]), page))
        if "https://doi.org/" + item["doi"].lower() not in links:
            raise ValueError(f"Missing DOI link for {item['paper']}")
        for j, issue in enumerate(item["issues"], 1):
            expected.append((3, normalize(f"{number}.{j} {issue}"), page))
    if reviewed:
        raise ValueError(f"Unreviewed entries: {sorted(reviewed)}")
    if actual != expected:
        raise ValueError(
            f"Results bookmarks differ from sources: {next((pair for pair in zip(actual, expected) if pair[0] != pair[1]), (len(actual), len(expected)))}"
        )
    return {
        "contents_destinations": len(targets),
        "entries": len(data["navigation"]),
        "papers": len({row["doi"] for row in data["navigation"]}),
        "issues": len(expected) - len(data["navigation"]),
    }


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


def check_minor_graphics():
    from ento_audit.minor import census, fingerprint

    from ento_audit.fulltext import ledger, probabilities

    checks = ledger()
    with Image.open(SOURCE / "figures/tails.png") as graphic:
        if graphic.info.get("TestsSHA256") != fingerprint(probabilities(checks)):
            raise ValueError("Stale context graphic for probability checks")
        graphic.verify()
    for key, row in census()["contexts"].items():
        with Image.open(SOURCE / f"figures/minor-{key.lower()}.png") as graphic:
            if graphic.info.get("ContextSHA256") != fingerprint(
                row
            ) or graphic.info.get("ReviewSHA256") != fingerprint(checks[key]):
                raise ValueError(f"Stale context graphic for {key}")
            graphic.verify()


def check_graphics():
    abstracts.check()
    check_minor_graphics()
    expected = hashlib.sha256(Path("docs/summary.json").read_bytes()).hexdigest()
    data = json.loads(Path("docs/case-data.json").read_text())
    paths = [
        "assets/graphical-abstract.png",
        "figures/levels.png",
        "figures/ranks.png",
        "figures/signals.png",
        "figures/yearmix.png",
    ]
    for path in paths + [f"figures/{key}.png" for key in data]:
        with Image.open(SOURCE / path) as graphic:
            if graphic.info.get("SummarySHA256") != expected:
                raise ValueError(f"Stale {path}. Regenerate with scripts/figures.py")
            if (
                path == "figures/yearmix.png"
                and graphic.info.get("AnalysisSHA256")
                != hashlib.sha256(
                    Path("docs/standardized.json").read_bytes()
                ).hexdigest()
            ):
                raise ValueError("Stale year comparison figure")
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
    with pymupdf.open(path) as doc, pymupdf.open(abstracts.ART) as plates:
        if len(doc) < len(PAGES) + 1:
            raise ValueError(
                f"Expected cover, summary, atlas, register and references, found {len(doc)} pages"
            )
        navigation = check_navigation(doc)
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
                or any(
                    cmd in text
                    for cmd in ("EndRegister", "StartProfiles", "RegisterGroup")
                )
                or any(mark in text for mark in ("[?]", "??", "(?)", "�"))
            ):
                raise ValueError(
                    f"Page {i + 1} lacks its expected content or has unresolved fields"
                )
            words = page.get_text("words")
            if any(not page.rect.contains(pymupdf.Rect(*word[:4])) for word in words):
                raise ValueError(f"Text falls outside page {i + 1}")
            body = [w for w in words if w[1] > 48 and w[3] < page.rect.height - 48]
            if i < FRONT:
                reference = plates[i]
                if (
                    normalize(reference.get_text()) != normalize(text)
                    or len(page.get_drawings()) != len(reference.get_drawings())
                    or max(w[3] for w in body) < 0.86 * page.rect.height
                ):
                    raise ValueError(
                        f"Missing or underfilled graphical abstract on page {i + 1}"
                    )
            if FIRST_BODY <= i < FIRST_BODY + 5 and (
                len(body) < 300 or max(w[3] for w in body) < 0.82 * page.rect.height
            ):
                raise ValueError(f"Underfilled section on page {i + 1}")
            images = page.get_image_info()
            expected_images = (
                CHUNKS[i - FIRST_BODY].count("](figures/")
                if FIRST_BODY <= i < FIRST_BODY + len(CHUNKS)
                else 0
            )
            if len(images) != expected_images:
                raise ValueError(f"Expected graphic missing on page {i + 1}")
            pages.append(
                {
                    "page": i + 1,
                    "heading": terms[0] if terms else "References continued",
                    "words": len(body),
                    "graphics": len(images) + int(i < FRONT),
                }
            )
    return {
        "navigation": navigation,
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
