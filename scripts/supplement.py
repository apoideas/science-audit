"""Render and verify the offline, rank-ordered Science Audit paper register."""

import argparse
import json
from collections import Counter
from pathlib import Path

import pymupdf as pdf
from matplotlib import get_data_path

from ento_audit.release import COHORTS, require

TARGET = Path("docs/publication/paper-register.pdf")
LABELS = {
    "clean": "Clean",
    "minor_hygiene": "Hygiene",
    "L2_minor": "Minor L2",
    "L2_serious": "Serious L2",
    "L3_misconduct": "L3",
}
NAMES = {"E": "Entomology", "M": "Nature and Science"}
INK = (0.06, 0.17, 0.25)
TEAL = (0, 0.42, 0.4)
GRAY = (0.27, 0.36, 0.43)
RULE = (0.78, 0.85, 0.87)
WASH = (0.92, 0.97, 0.96)
FONTS = {
    k: pdf.Font(
        fontfile=str(Path(get_data_path()) / "fonts/ttf" / f"DejaVuSans{variant}.ttf")
    )
    for k, variant in (("Regular", ""), ("Strong", "-Bold"))
}
ROWS = 12
INDEX_ROWS = 25


def records(root=Path("audits")):
    groups = {}
    for tag, folder in zip(NAMES, COHORTS, strict=True):
        source = json.loads((root / folder / "registry.json").read_text())
        papers = sorted(
            (r for r in source if r["cohort"] == COHORTS[folder][0]),
            key=lambda r: r["citation_rank"],
        )
        require(
            [r["citation_rank"] for r in papers] == list(range(1, 1001)),
            f"Invalid {tag} ranks",
        )
        groups[tag] = papers
    return groups


def paginate(groups):
    pages = []
    locations = {}
    for tag, rows in groups.items():
        for i in range(0, len(rows), ROWS):
            batch = rows[i : i + ROWS]
            for j, r in enumerate(batch):
                locations[tag, r["citation_rank"]] = (len(pages) + 1, 92 + j * 57)
            pages.append((tag, False, batch))
    for tag, rows in groups.items():
        minor = [r for r in rows if r["final_triage_tier"] == "L2_minor"]
        for i in range(0, len(minor), INDEX_ROWS):
            pages.append((tag, True, minor[i : i + INDEX_ROWS]))
    return pages, locations


def text(page, x, y, value, size=10, color=INK, bold=False, right=None):
    name = "Strong" if bold else "Regular"
    font = FONTS[name]
    end = x + font.text_length(value, fontsize=size)
    require(
        end <= (right if right else 578), f"Overflow at {page.number + 1}, {x}, {value}"
    )
    page.insert_text((x, y), value, fontsize=size, fontname=name, color=color)
    return end


def rule(page, y):
    page.draw_line((36, y), (576, y), color=RULE, width=0.55)


def jump(page, box, number, y=0):
    page.insert_link(
        {
            "kind": pdf.LINK_GOTO,
            "from": pdf.Rect(box),
            "page": number,
            "to": pdf.Point(0, y),
        }
    )


def wrap(value, width, size):
    lines = []
    for word in value.split():
        if (
            lines
            and FONTS["Regular"].text_length(lines[-1] + " " + word, fontsize=size)
            <= width
        ):
            lines[-1] += " " + word
        else:
            lines.append(word)
    return lines


def entry(page, tag, row, y):
    rank = f"{tag}{row['citation_rank']}"
    text(page, 36, y + 12, rank, 9.2, TEAL, True, 80)
    label = LABELS[row["final_triage_tier"]]
    text(page, 518, y + 12, label, 8.5, INK, True)
    text(page, 518, y + 26, f"Level {row['final_evidence_level']}", 8.5, GRAY)
    lines = wrap(row["title"], 424, 9.5)
    require(len(lines) <= 3, rank + " title exceeds three lines")
    for j, line in enumerate(lines):
        text(page, 83, y + 12 + j * 11, line, 9.5, right=507)
    meta = f"{row['publication_year']}   /   {row['journal']}"
    baseline = y + 15 + 11 * max(2, len(lines))
    doi = row["doi"]
    left = 576 - FONTS["Regular"].text_length(doi, fontsize=8.3)
    size = min(8.3, (left - 90) / FONTS["Regular"].text_length(meta, fontsize=1))
    require(size >= 7, "Journal too wide")
    text(page, 83, baseline, meta, size, GRAY, right=left - 6)
    text(page, left, baseline, doi, 8.3, TEAL)
    page.insert_link(
        {
            "kind": pdf.LINK_URI,
            "from": pdf.Rect(left, baseline - 9, 576, baseline + 3),
            "uri": "https://doi.org/" + doi,
        }
    )
    rule(page, y + 53)


def pointer(page, tag, row, y, locations):
    n = row["citation_rank"]
    destination, top = locations[tag, n]
    text(page, 36, y + 13, f"{tag}{n}", 9, TEAL, True, 80)
    title = " ".join(row["title"].split())
    if FONTS["Regular"].text_length(title, fontsize=9) > 421:
        title = wrap(title, 410, 9)[0] + "…"
    text(page, 83, y + 13, title, 9, right=506)
    text(page, 524, y + 13, f"p. {destination + 1}", 9, TEAL, True)
    jump(page, (36, y, 576, y + 22), destination, top - 4)
    rule(page, y + 23)


def cover(page, groups, starts):
    text(page, 36, 46, "SCIENCE AUDIT    /    SUPPLEMENTARY REGISTER", 10, TEAL, True)
    rule(page, 58)
    text(page, 36, 104, "Papers in the two audit cohorts", 27, INK, True)
    text(page, 36, 129, "Tucker Chambers    /    Daniel Ari Friedman", 12, GRAY)
    counts = [Counter(r["final_triage_tier"] for r in rows) for rows in groups.values()]
    pooled = sum(counts, Counter())
    unique = len(
        {row["doi"].strip().lower() for rows in groups.values() for row in rows}
    )
    page.draw_rect((36, 156, 576, 237), fill=WASH, color=None)
    for x, n, label in [
        (50, sum(pooled.values()), "Empirical entries"),
        (228, unique, "Distinct DOIs"),
        (404, pooled["L2_minor"], "Minor L2 entries"),
    ]:
        text(page, x, 193, f"{n:,}", 23, TEAL, True)
        text(page, x, 216, label, 10, INK)
    text(page, 36, 276, "Final triage by cohort", 15, INK, True)
    for x, label in zip(
        (36, 218, 338, 508),
        ("Recorded tier", "Entomology", "Nature and Science", "Total"),
        strict=True,
    ):
        text(page, x, 306, label, 9, TEAL, True)
    for j, (k, label) in enumerate(LABELS.items()):
        y = 333 + 24 * j
        rule(page, y - 16)
        text(page, 36, y, label, 10)
        for x, c in zip((218, 338, 508), [*counts, pooled], strict=True):
            text(page, x, y, str(c[k]), 10, bold=x == 508)
    text(page, 36, 473, "Open a cohort or a review index", 15, INK, True)
    for j, ((tag, minor), p) in enumerate(starts.items()):
        y = 502 + j * 27
        text(page, 36, y, NAMES[tag], 10, INK, True)
        text(
            page,
            218,
            y,
            "Minor L2 index" if minor else "All papers in citation order",
            10,
            TEAL,
        )
        text(page, 508, y, f"p. {p + 1}", 10, TEAL, True)
        jump(page, (36, y - 13, 576, y + 5), p)
        rule(page, y + 8)
    text(page, 36, 633, "Reading the register", 13, INK, True)
    y = 655
    for para in [
        "E and M identify the two cohorts. Ranks follow the archived citation order within each list. A paper in both lists retains both entries. Controls are excluded. Select a DOI to open the publisher record or a row in the minor L2 index to open its full entry.",
        "The first label is the final screening tier. The second gives the numerical evidence level. Hygiene denotes a minor reporting issue. Neither field establishes intent or independently verifies a claim. The register reproduces historical metadata, including the original journal and year.",
    ]:
        for line in wrap(para, 536, 10):
            text(page, 36, y, line, 10, GRAY)
            y += 14
        y += 7
    require(y <= 786, "Cover text exceeds page")


def render(path, groups):
    pages, locations = paginate(groups)
    with pdf.open() as doc:
        doc.set_metadata(
            {
                "title": "Science Audit | Papers in the two audit cohorts",
                "author": "Tucker Chambers and Daniel Ari Friedman",
            }
        )
        for _ in range(len(pages) + 1):
            page = doc.new_page(width=612, height=792)
            for name, font in FONTS.items():
                page.insert_font(fontname=name, fontbuffer=font.buffer)
        starts = {}
        toc = [[1, "Reading the register", 1]]
        for i, (tag, minor, rows) in enumerate(pages, 1):
            if (tag, minor) not in starts:
                starts[tag, minor] = i
                toc.append(
                    [
                        1,
                        NAMES[tag]
                        + (" — Minor L2 index" if minor else " — All papers"),
                        i + 1,
                    ]
                )
            first, last = rows[0]["citation_rank"], rows[-1]["citation_rank"]
            span = f"{tag}{first}–{tag}{last}"
            toc.append([2, span, i + 1])
            page = doc[i]
            text(page, 36, 31, "SCIENCE AUDIT   /   CONTENTS", 9, TEAL, True)
            jump(page, (36, 17, 215, 37), 0)
            text(page, 36, 60, NAMES[tag], 17, INK, True)
            text(
                page,
                336,
                59,
                ("Minor L2 index" if minor else "All papers") + "    /    " + span,
                11,
                TEAL,
                True,
            )
            rule(page, 70)
            for x, label in [
                (36, "RANK"),
                (
                    83,
                    "FOLLOW A TITLE TO ITS FULL RECORD"
                    if minor
                    else "PAPER   /   YEAR AND JOURNAL                                 PUBLISHER DOI",
                ),
                (518, "PAGE" if minor else "TRIAGE"),
            ]:
                text(page, x, 84, label, 8, GRAY, True)
            for j, r in enumerate(rows):
                if minor:
                    pointer(page, tag, r, 92 + j * 26, locations)
                else:
                    entry(page, tag, r, 92 + j * 57)
            text(page, 476, 779, f"{i + 1}   /   {len(doc)}", 8.3, GRAY, True)
        cover(doc[0], groups, starts)
        for i, (tag, minor, rows) in enumerate(pages, 1):
            page = doc[i]
            text(
                page,
                36,
                779,
                "Open all papers" if minor else "Open minor L2 index",
                8.3,
                TEAL,
                True,
            )
            jump(page, (36, 765, 150, 786), starts[tag, not minor])
        doc.set_toc(toc)
        path.parent.mkdir(parents=True, exist_ok=True)
        doc.save(path, garbage=4, deflate=True, no_new_id=True)


def check(path, groups):
    pages, locations = paginate(groups)
    with pdf.open(path) as doc:
        require(len(doc) == len(pages) + 1, "Page count mismatch")
        for i, (tag, minor, rows) in enumerate(pages, 1):
            page = doc[i]
            links = page.get_links()
            require(
                all(
                    page.rect.contains(pdf.Rect(*w[:4])) for w in page.get_text("words")
                ),
                f"Text outside page {i + 1}",
            )
            require(
                any(link.get("page") == 0 for link in links), "Missing contents link"
            )
            if minor:
                require(
                    [link.get("page") for link in links[1:-1]]
                    == [locations[tag, r["citation_rank"]][0] for r in rows],
                    "Minor index destination mismatch",
                )
                continue
            require(
                [link["uri"] for link in links if "uri" in link]
                == ["https://doi.org/" + r["doi"] for r in rows],
                "Publisher links differ",
            )

            def clean(s):
                return "".join(s.split())

            for j, r in enumerate(rows):
                y = 92 + j * 57
                title = page.get_text(clip=(81, y - 1, 509, y + 38))
                require(
                    clean(title).startswith(clean(r["title"])),
                    f"Title mismatch on page {i + 1}, row {j + 1}",
                )
    return {
        "pages": len(pages) + 1,
        "papers": len(locations),
        "minor_index": sum(len(rows) for _, minor, rows in pages if minor),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    groups = records()
    if not args.check:
        render(TARGET, groups)
    print(json.dumps(check(TARGET, groups)))
