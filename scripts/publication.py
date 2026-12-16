"""Assemble a validated edition or check a clean checkout without rendering."""

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pymupdf
from ento_audit.explore import write_analysis
from ento_audit.minor import census
from ento_audit.fulltext import reviews, inspected, report as fulltext_report, locator
from scripts import minor_sections, atlas, check_manuscript, supplement

ROOT = Path("docs/publication")
REPORTS = Path("output/reports")
PROFILES = ("all", "level3-minor", "comparisons", "minor")
MANUSCRIPT = "Science-Audit.pdf"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, record):
    path.write_text(
        json.dumps(record, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def check_articles():
    articles = atlas.read(ROOT / "articles.json")
    papers = {
        r["rank"]: r["doi"]
        for group in atlas.read(Path("docs/finding-index.json")).values()
        for r in group
    }
    atlas.require(
        {k: a["doi"] for k, a in articles.items()} == papers,
        "Bibliographic inventory differs",
    )
    linked = set()
    for key, a in articles.items():
        pdf = a["pdf"]
        if not pdf:
            continue
        path = ROOT / "sources" / (key + ".pdf")
        atlas.require(
            path == ROOT / pdf["path"]
            and pdf["license"].startswith(
                (
                    "https://creativecommons.org/licenses/by/",
                    "https://creativecommons.org/publicdomain/zero/",
                )
            )
            and digest(path) == pdf["sha256"],
            f"Check attribution or bytes for {key}",
        )
        with pymupdf.open(path) as doc:
            atlas.require(len(doc) == pdf["pages"], f"Check page count for {key}")
        linked.add(path)
    atlas.require(
        linked == set((ROOT / "sources").rglob("*.pdf")), "Unindexed source PDF"
    )
    return articles


def issues(target, articles, report):
    checks = reviews()
    questions = atlas.read(Path("docs/minor-issues.json"))
    groups = atlas.read(Path("docs/finding-index.json"))
    by_heading = {
        r["paper_heading"]: (group, r) for group, items in groups.items() for r in items
    }
    with pymupdf.open(ROOT / MANUSCRIPT) as doc:
        toc = doc.get_toc()
    main = next(
        text.split()[0]
        for level, text, _ in toc
        if level == 1 and text.endswith(" Results")
    )
    bookmarks = {
        text.split()[0]: (text, page)
        for level, text, page in toc
        if level == 3 and text.startswith(main + ".")
    }
    with target.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "Section",
                "PDF page",
                "Rank",
                "Historical tier",
                "Paper",
                "Issue",
                "Publisher link",
                "Archived PDF",
                "Source section",
                "Minor L2 review prompt",
                "Registry field",
                "Figure",
                "Review status",
                "Source observation",
                "Version",
                "Format",
                "Locator",
                "Inspected source",
                "SHA256",
                "Assessment page",
                "Article source",
            ]
        )
        for i, item in enumerate(report["navigation"], 1):
            group, record = by_heading[item["paper"]]
            rank = record["rank"]
            article = articles[rank]
            for j, issue in enumerate(item["issues"], 1):
                number = f"{main}.{i}.{j}"
                text, page = bookmarks.pop(number)
                atlas.require(
                    check_manuscript.normalize(text)
                    == check_manuscript.normalize(number + issue),
                    f"Bookmark changed at {number}",
                )
                tier = {"profiles": "L3", "serious": "Serious L2", "minor": "Minor L2"}[
                    group
                ]
                observation = checks[rank]["issues"][j - 1]
                source = inspected(checks[rank], observation)
                fields = [
                    observation["status"],
                    observation["note"],
                    source["version"],
                    source["format"],
                    locator(source, observation["locator"]),
                    source["source_url"],
                    source.get("sha256", ""),
                    check_manuscript.ASSESSMENTS.get(rank, page),
                    checks[rank]["source"]["source_url"],
                ]
                writer.writerow(
                    [
                        number,
                        page,
                        rank,
                        tier,
                        article["title"],
                        issue,
                        article["article_url"],
                        (article["pdf"] or {}).get("path", ""),
                        item["section"],
                        questions[rank][j - 1][1] if group == "minor" else "",
                        record.get("source_field", ""),
                        f"../manuscript/figures/{record['figure']}.png"
                        if record.get("figure")
                        else "",
                        *fields,
                    ]
                )
    atlas.require(not bookmarks, "Extra issue bookmarks")


def inventory():
    entries = {}
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path == ROOT / "manifest.json":
            continue
        entry = {"bytes": path.stat().st_size, "sha256": digest(path)}
        if path.suffix == ".pdf":
            with pymupdf.open(path) as doc:
                entry.update(
                    pages=len(doc),
                    title=doc.metadata["title"],
                    author=doc.metadata["author"],
                )
        entries[path.relative_to(ROOT).as_posix()] = entry
    return entries


def source_files():
    files = [
        *Path("docs/manuscript").rglob("*"),
        *Path("configs").glob("*.toml"),
        *Path("audits").glob("*/registry.json"),
        *Path("scripts").glob("*.py"),
        Path("scripts/manuscript.sh"),
        Path("src/ento_audit/explore.py"),
        Path("src/ento_audit/standardize.py"),
        Path("docs/standardized.json"),
        Path("src/ento_audit/analysis.py"),
        Path("src/ento_audit/release.py"),
        Path("uv.lock"),
        Path("docs/finding-index.json"),
        Path("docs/minor-issues.json"),
        Path("docs/fulltext.json"),
        Path("docs/referrals.json"),
        Path("src/ento_audit/rechecks.py"),
        Path("src/ento_audit/fulltext.py"),
        Path("src/ento_audit/minor.py"),
        ROOT / "articles.json",
        Path("docs/summary.json"),
        Path("docs/case-data.json"),
        Path("docs/pollen-check.json"),
        Path("docs/worked-example.json"),
    ]
    return {str(p): digest(p) for p in files if p.is_file()}


SNAPSHOT = Path("output/render-inputs.json")


def render_start():
    write(
        SNAPSHOT,
        {
            "source_revision": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], text=True
            ).strip(),
            "files": source_files(),
        },
    )


def verify_snapshot(snapshot, pdf):
    atlas.require(
        snapshot["files"] == source_files(),
        "Render inputs changed. Rebuild the manuscript.",
    )
    atlas.require(
        snapshot.get("pdf_sha256") == digest(pdf),
        "PDF is not bound to the completed render",
    )


def render_complete():
    snapshot = atlas.read(SNAPSHOT)
    pdf = Path("output/pdf") / (Path.cwd().name + "_combined.pdf")
    snapshot["pdf_sha256"] = digest(pdf)
    verify_snapshot(snapshot, pdf)
    write(SNAPSHOT, snapshot)


def assemble(refresh=False):
    minor_sections.generate(check=True)
    check_manuscript.check_minor_graphics()
    report = atlas.validate_sources()
    articles = check_articles()
    stats = supplement.check(ROOT / "paper-register.pdf", supplement.records())
    if refresh:
        check_manuscript.verify_manifest(Path.cwd())
        validation = atlas.read(REPORTS / "validation_report.json")
        atlas.require(validation["summary"]["all_passed"], "Template validation failed")
        provenance = atlas.read(REPORTS / "rendered_provenance.json")
        for item in provenance["consumed_manuscript"]:
            atlas.require(
                digest(Path(item["source_path"])) == item["source_sha256"],
                "Stale manuscript source",
            )
        pdf = Path("output/pdf") / (Path.cwd().name + "_combined.pdf")
        snapshot = atlas.read(SNAPSHOT)
        verify_snapshot(snapshot, pdf)
        pages = atlas.read(REPORTS / "page_checks.json")
        atlas.require(
            digest(pdf) == pages["pdf_sha256"]
            and report == atlas.read(REPORTS / "atlas.json"),
            "Stale rendered PDF or analysis",
        )
        shutil.copyfile(pdf, ROOT / MANUSCRIPT)
        write(
            ROOT / "build.json",
            dict(
                source_revision=snapshot["source_revision"],
                template_revision=re.search(
                    r"revision=(\w+)", Path("scripts/manuscript.sh").read_text()
                )[1],
                files=snapshot["files"],
                validation=validation["checks"],
                page_checks=pages,
                register=stats,
            ),
        )
    build = atlas.read(ROOT / "build.json")
    atlas.require(
        build["files"] == source_files()
        and build["page_checks"]["pdf_sha256"] == digest(ROOT / MANUSCRIPT)
        and build["register"] == stats,
        "Rebuild changed publication inputs",
    )
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for profile in PROFILES:
            write_analysis(Path("configs") / (profile + ".toml"), folder / profile)
        write(folder / "minor" / "contexts.json", census())
        from ento_audit.rechecks import report as rechecks

        write(folder / "minor" / "verification.json", fulltext_report())
        write(folder / "rechecks.json", rechecks())
        from scripts.register import register

        write(folder / "registration.json", register(ROOT / "sources/E946.pdf"))
        issues(folder / "issues.csv", articles, report)
        for file in folder.rglob("*"):
            if not file.is_file():
                continue
            destination = ROOT / file.relative_to(folder)
            if refresh:
                destination.parent.mkdir(exist_ok=True)
                shutil.copyfile(file, destination)
            else:
                atlas.require(
                    digest(file) == digest(destination), f"Outdated {destination}"
                )
    manifest = inventory()
    if refresh:
        write(ROOT / "manifest.json", manifest)
    else:
        atlas.require(
            atlas.read(ROOT / "manifest.json") == manifest,
            "Publication manifest mismatch",
        )
    return dict(
        pdfs=sum(k.endswith(".pdf") for k in manifest),
        source_pdfs=sum(bool(a["pdf"]) for a in articles.values()),
        entries=len(articles),
        papers=len({a["doi"] for a in articles.values()}),
        issues=report["issue_count"],
        register=stats,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Update publication files after template validation",
    )
    print(json.dumps(assemble(parser.parse_args().refresh), indent=2))
