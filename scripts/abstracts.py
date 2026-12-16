"""Draw the six opening plates as searchable vector pages from the audit records."""

import argparse
import hashlib
import json
from pathlib import Path

import matplotlib
from PIL import Image, PngImagePlugin
import pymupdf
import yaml

from ento_audit.release import COHORTS
from ento_audit.fulltext import report
from ento_audit.rechecks import report as rechecks
from ento_audit.minor import fingerprint

DOCS = Path("docs")
ROOT = DOCS / "manuscript"
ASSETS = ROOT / "assets"
ART = ASSETS / "visual-abstracts.pdf"
COVER = ASSETS / "graphical-abstract.png"
LABELS = ["Clean", "Hygiene", "Minor L2", "Serious L2", "L3"]
KEYS = ["clean", "minor_hygiene", "L2_minor", "L2_serious", "L3_misconduct"]
NAVY = "102C40"
SEA = "00756B"
MINT = "72E2C6"
RUST = "B94321"
GOLD = "FFB760"
WHITE = "FFFFFF"
PALE = "EFF5F5"
BLUE = "507697"
SLATE = "496477"
RULE = "C9D9DD"
BANDS = ["D8E3E6", "85A7BE", "00796F", "E79731", "A52C31"]
HEADINGS = [
    "From screening signals to case review",
    "Two cohorts, one mark per entry",
    "Which signals became referrals?",
    "What the source checks established",
    "Three ways to check a finding",
    "When does the conclusion change?",
]
FONTS = {
    key: pymupdf.Font(
        fontfile=str(Path(matplotlib.get_data_path()) / "fonts/ttf" / (name + ".ttf"))
    )
    for key, name in [
        ("s", "DejaVuSans"),
        ("b", "DejaVuSans-Bold"),
        ("r", "DejaVuSerif"),
        ("h", "DejaVuSerif-Bold"),
    ]
}


def read(path):
    return json.loads(path.read_text())


def inputs():
    summary = read(DOCS / "summary.json")
    cohorts = []
    for slug in COHORTS:
        reg = Path("audits") / slug / "registry.json"
        rows = sorted(
            (r for r in read(reg) if r["citation_rank"]),
            key=lambda r: r["citation_rank"],
        )
        if [r["citation_rank"] for r in rows] != list(range(1, 1001)) or hashlib.sha256(
            reg.read_bytes()
        ).hexdigest() != summary["cohorts"][slug]["registry_sha256"]:
            raise ValueError("Reconcile registry order and hashes")
        cohorts.append([KEYS.index(r["final_triage_tier"]) for r in rows])
    index = read(DOCS / "finding-index.json")
    entries = [len(index[k]) for k in ("minor", "serious", "profiles")]
    issues = [
        sum(len(r["findings"]) for r in index[k])
        for k in ("minor", "serious", "profiles")
    ]
    review = report()
    comparison = review["probabilities"]
    if (
        comparison["alpha"],
        len(comparison["tests"]),
        comparison["opposite_sides"],
        comparison["disjoint"],
    ) != (0.05, 13, 10, 13):
        raise ValueError("Update the selected examples and probability captions")
    papers = read(DOCS / "publication/articles.json")
    if [sum(row.count(t) for row in cohorts) for t in range(2, 5)] != entries or sum(
        review["status"].values()
    ) != issues[0]:
        raise ValueError("The illustrated population differs from Results")
    notes = read(DOCS / "fulltext.json")
    return dict(
        summary=summary,
        review_notes={k: notes[k]["issues"][0]["note"] for k in ("E391", "M830")},
        cohorts=cohorts,
        entries=entries,
        issues=issues,
        review=review,
        checks=rechecks(),
        papers=papers,
        cases=read(DOCS / "case-data.json"),
        year=read(DOCS / "standardized.json")["comparison"]["standardized"],
        config=yaml.safe_load((ROOT / "config.yaml").read_text()),
    )


def rgb(c):
    return tuple(v / 255 for v in bytes.fromhex(c))


class Plate:
    def __init__(self, doc, n, topic, deck=""):
        self.p = doc.new_page(width=612, height=792)
        self.n = n
        for key, font in FONTS.items():
            self.p.insert_font(fontname="font" + key, fontbuffer=font.buffer)
        if n == 1:
            return
        self.box(0, 0, 612, 7, SEA)
        self.txt(39, 35, "SCIENCE AUDIT    /    GRAPHICAL ABSTRACT", 9, "b", SEA)
        self.txt(573, 35, topic.upper(), 9, "b", SLATE, "right")
        self.line(39, 47, 573, 47)
        self.txt(39, 88, HEADINGS[n - 1], 24, "h", limit=535)
        self.wrap(39, 113, deck, 534, 11.5, 16, "s", SLATE, 2)
        self.line(39, 749, 573, 749)
        self.txt(39, 768, "Tucker Chambers   /   Daniel Ari Friedman", 9, "b", SLATE)
        self.txt(573, 768, f"VISUAL SUMMARY     {n:02}  /  06", 9, "b", SEA, "right")

    def box(self, x, y, w, h, c):
        self.p.draw_rect((x, y, x + w, y + h), color=None, fill=rgb(c))

    def line(self, x, y, u, v, c=RULE, w=0.7):
        self.p.draw_line((x, y), (u, v), color=rgb(c), width=w)

    def dot(self, x, y, r, c):
        self.p.draw_circle((x, y), r, color=None, fill=rgb(c))

    def txt(self, x, y, s, size=10, font="s", c=NAVY, align="left", limit=None):
        s = str(s)
        w = FONTS[font].text_length(s, fontsize=size)
        if limit and w > limit:
            raise ValueError((s, w, limit))
        x -= w * {"left": 0, "right": 1, "center": 0.5}[align]
        if x < 0 or x + w > 612:
            raise ValueError((s, x, w))
        self.p.insert_text(
            (x, y), s, fontname="font" + font, fontsize=size, color=rgb(c)
        )

    def wrap(self, x, y, s, width=530, size=10.7, lead=15, font="s", c=NAVY, lines=3):
        rows = []
        for word in s.split():
            if (
                rows
                and FONTS[font].text_length(rows[-1] + " " + word, fontsize=size)
                <= width
            ):
                rows[-1] += " " + word
            else:
                rows.append(word)
        if len(rows) > lines:
            raise ValueError((self.n, rows))
        for i, row in enumerate(rows):
            self.txt(x, y + i * lead, row, size, font, c, limit=width)

    def band(self, y, text, detail=""):
        self.txt(39, y, text, 13, "b")
        self.txt(573, y, detail, 9, "b", SEA, "right")
        self.line(39, y + 10, 573, y + 10)

    def note(self, y, title, body, h=83):
        self.box(39, y, 534, h, PALE)
        self.box(39, y, 4, h, SEA)
        self.txt(55, y + 21, title, 11, "b", SEA)
        self.wrap(55, y + 40, body, 500, 10.2, 14)

    def cite(self, x, y, k, who, data):
        article = data["papers"][k]
        self.txt(x, y, f"{k}    /    {who}  ·  {article['year']}", 10, "b", SEA)
        self.txt(573, y, article["doi"], 8.5, "s", SLATE, "right")


def front(doc, d):
    a = Plate(doc, 1, "")
    a.box(0, 0, 612, 792, NAVY)
    a.txt(39, 40, "SCIENCE AUDIT", 12, "b", MINT)
    a.txt(573, 40, "METHODS PAPER     /     DECEMBER 2026", 9, "b", WHITE, "right")
    a.line(39, 54, 573, 54, "466375")
    title = d["config"]["paper"]["title"]
    a.wrap(39, 106, title, 530, 35, 43, "h", WHITE, 2)
    a.txt(39, 183, d["config"]["paper"]["subtitle"], 13, "s", "CEDEE3")
    a.txt(
        39,
        209,
        "    /    ".join(x["name"] for x in d["config"]["authors"]),
        12,
        "b",
        MINT,
    )
    a.line(39, 232, 573, 232, "466375")
    pool = d["summary"]["pooled"]
    a.txt(39, 275, f"{pool['empirical']:,}", 33, "b", WHITE)
    a.txt(166, 272, "screenings across two citation-ranked cohorts", 13, "b", WHITE)
    a.txt(
        39,
        298,
        f"{d['summary']['distinct_dois']:,} distinct DOIs     /     1,000 entries per cohort     /     {pool['controls']} controls counted separately",
        10,
        "s",
        "CEDEE3",
    )
    counts = [pool["tier_totals"][k] for k in KEYS]
    a.txt(39, 334, "FINAL DECISIONS", 9, "b", MINT)
    a.txt(573, 334, "Ribbon width follows entry count", 9, "s", WHITE, "right")
    top = 355
    fills = ["D2E2E7", "87B6D0", MINT, GOLD, "FF8568"]
    for j, (count, name, c) in enumerate(zip(counts, LABELS, fills, strict=True)):
        height = count * 0.096
        dest = top + j * 16
        shape = a.p.new_shape()
        shape.draw_bezier((48, top), (166, top), (171, dest), (294, dest))
        shape.draw_line((294, dest), (294, dest + height))
        shape.draw_bezier(
            (294, dest + height),
            (171, dest + height),
            (166, top + height),
            (48, top + height),
        )
        shape.finish(color=None, fill=rgb(c))
        shape.commit()
        y = dest + height / 2
        a.box(298, y - max(height, 6) / 2, 5, max(height, 6), c)
        a.txt(362, y + 4, f"{count:,}", 14, "b", c, "right")
        a.txt(381, y + 4, name, 12, "b", WHITE)
        a.txt(573, y + 4, f"{100 * count / sum(counts):.2f}%", 11, "s", c, "right")
        top += height
    a.box(0, 638, 612, 154, "173D51")
    for j, (n, t) in enumerate(
        [
            (sum(d["entries"]), "entries reviewed"),
            (len({v["doi"] for v in d["papers"].values()}), "distinct papers"),
            (sum(d["issues"]), "issue checks"),
        ]
    ):
        x = 39 + 186 * j
        a.txt(x, 678, n, 25, "b", MINT)
        a.txt(x, 698, t, 11, "b", WHITE)
    a.wrap(
        39,
        728,
        f"Each issue links to source evidence. We recalculated quantities for {d['checks']['status']['recomputed']} issues. For {d['checks']['status']['unresolved']}, the available material leaves the question open. These outcomes cannot establish intent.",
        530,
        10.8,
        16,
        "s",
        WHITE,
    )
    a.txt(39, 775, "GRAPHICAL ABSTRACT     /     01–06", 8.5, "b", MINT)
    a.txt(573, 775, "CONTENTS     /     07", 8.5, "b", MINT, "right")


def cohorts(doc, d):
    a = Plate(
        doc,
        2,
        "Cohort comparison",
        "Serious L2 and L3 decisions occurred in 55 of 1,000 entomology entries and 10 of 1,000 entries from Nature and Science. Each mark retains its original citation rank.",
    )
    for j, (row, name) in enumerate(
        zip(d["cohorts"], ["Entomology", "Nature and Science"], strict=True)
    ):
        y = 165 + j * 174
        a.band(y, name, "Ranks 1–1,000")
        for k in range(5):
            x = 39 + 107 * k
            a.box(x, y + 20, 10, 10, BANDS[k])
            a.txt(x + 14, y + 29, LABELS[k], 8.6, "s")
            a.txt(x + 97, y + 29, row.count(k), 9.7, "b", NAVY, "right")
        for i, t in enumerate(row):
            a.box(39 + (i % 100) * 5.34, y + 42 + i // 100 * 10.6, 4.55, 9, BANDS[t])
    a.wrap(
        39,
        505,
        "Read left to right, then down. Each row contains 100 ranks. Grey and blue indicate the two lowest tiers. Teal, amber and red mark the entries reviewed in Results.",
        534,
        10.1,
        14,
        "s",
        SLATE,
    )
    a.band(557, "How much does publication year explain?", "Serious L2 and L3")
    for i, (name, value) in enumerate(
        [("Observed gap", 4.5), ("Common year mix", d["year"]["gap_pp"])]
    ):
        y = 586 + i * 27
        a.txt(39, y, name, 10.2, "b")
        a.box(176, y - 10, 292, 11, PALE)
        a.box(176, y - 10, 292 * value / 5, 11, [BLUE, SEA][i])
        a.txt(573, y, f"{value:.3f} pp", 11, "b", NAVY, "right")
    a.note(
        640,
        "The gap persists after weighting by year",
        "Both bars start at zero and end on a five percentage point scale. Applying the same year weights across 2006–2024 excludes six entries. Differences in topic, selection and access to evidence still limit comparisons between cohorts.",
        89,
    )


def signals(doc, d):
    a = Plate(
        doc,
        3,
        "Decision pathways",
        "Only 10 of 37 entries with a numerical level of three received final L3 decisions. The numerical field records a signal. The final tier records the screening decision.",
    )
    pool = d["summary"]["pooled"]
    a.band(163, "Numerical evidence level by final decision", "All 2,000 entries")
    for i, name in enumerate(["Level", *LABELS, "Total"]):
        a.txt(74 + i * 77, 200, name, 9.5, "b", SLATE, "center")
    for j, (level, row) in enumerate(sorted(pool["by_level"].items())):
        y = 211 + j * 40
        vals = [row.get(k, 0) for k in KEYS]
        for i, v in enumerate([level, *vals, sum(vals)]):
            x = 39 + 77 * i
            bg = PALE if i in (0, 6) or not v else ("E2B171" if j == 3 else "AFDAD3")
            if i == 5 and j == 3:
                bg = RUST
            a.box(x, y, 71, 37, bg)
            a.txt(
                x + 35.5,
                y + 24,
                f"{int(v):,}",
                13,
                "b",
                WHITE if bg == RUST else (NAVY if v else "758E98"),
                "center",
            )
    a.band(406, "Where the 37 strongest numerical signals went", "One mark per entry")
    x = 39
    for j, (k, name, col) in enumerate(
        zip(KEYS[2:], LABELS[2:], [SEA, "DA8C26", RUST], strict=True)
    ):
        count = pool["by_level"]["3"][k]
        for i in range(count):
            a.box(x + i * 13.8, 437, 11.8, 34, col)
        a.txt(x, 491, f"{count}  {name}", 9.3, "b", NAVY)
        x += count * 13.8 + 11
    a.wrap(
        39,
        521,
        "Using level three alone would include 27 L2 decisions. It would also miss 32 serious L2 entries assigned numerical level two. Selecting the final tier retrieves all ten L3 dossiers directly.",
        534,
        11,
        16,
    )
    a.band(597, "What the control check can establish", "Separate from the matrix")
    a.txt(39, 655, f"{pool['triage_matches']} / 15", 27, "b", SEA)
    a.txt(39, 676, "synthetic matches", 10, "b")
    a.wrap(
        191,
        638,
        f"The synthetic controls matched their intended broad tiers. They repeat {pool['templates']} challenge types. This checks recognition of those examples but cannot estimate how often real errors went undetected.",
        380,
        10.5,
        15,
        lines=4,
    )
    a.line(39, 706, 573, 706)
    a.txt(
        39,
        727,
        "Source    /    Archived registry fields and synthetic control labels",
        9,
        "b",
        SLATE,
    )


def coverage(doc, d):
    a = Plate(
        doc,
        4,
        "Source coverage",
        "The paper reviews 378 entries representing 377 distinct papers. One study appears in both cohorts. The number of checks depends on the scope of each review.",
    )
    a.band(163, "From screened entries to individual issues", "Results coverage")
    a.txt(39, 199, "Final tier", 9, "b", SLATE)
    a.txt(200, 199, "Entries", 9, "b", SLATE, "right")
    a.txt(573, 199, "Issues", 9, "b", SLATE, "right")
    for j, (n, m) in enumerate(zip(d["entries"], d["issues"], strict=True)):
        y = 224 + j * 28
        a.txt(39, y, LABELS[j + 2], 11, "b")
        a.txt(200, y, n, 11, "s", NAVY, "right")
        a.box(220, y - 11, 295, 12, PALE)
        a.box(220, y - 11, m / 350 * 295, 12, BANDS[j + 2])
        a.txt(573, y, m, 11, "b", NAVY, "right")
    a.line(39, 292, 573, 292)
    a.txt(39, 311, "All reviewed tiers", 10, "b")
    a.txt(200, 311, sum(d["entries"]), 12, "b", NAVY, "right")
    a.txt(573, 311, sum(d["issues"]), 12, "b", NAVY, "right")
    a.band(352, "How all 434 source checks ended", "One status per issue")
    statuses = d["checks"]["status"]
    descriptions = [
        ("reported", BLUE, "Located a relevant observation in the source."),
        ("recomputed", SEA, "Recalculated a quantity under stated assumptions."),
        ("qualified", "965B27", "Found context that limits the initial reading."),
        ("unresolved", RUST, "Could not settle the question with available material."),
    ]
    x = 39
    for j, (key, color, desc) in enumerate(descriptions):
        n = statuses[key]
        w = 534 * n / sum(statuses.values())
        a.box(x, 378, w, 38, color)
        a.txt(x + w / 2, 402, n, 14, "b", WHITE, "center")
        x += w
        y = 442 + j * 23
        a.box(39, y - 9, 9, 9, color)
        a.txt(57, y, key.capitalize(), 10.5, "b", color)
        a.txt(170, y, desc, 10.3)
    a.band(552, "Checks by historical tier", "Counts of issues")
    for j, (key, color, _) in enumerate(descriptions):
        a.txt(270 + j * 100, 578, key.capitalize(), 9, "b", color, "right")
    for i, (key, title) in enumerate(
        [("minor", "Minor L2"), ("serious", "Serious L2"), ("profiles", "L3")]
    ):
        y = 598 + i * 18
        a.txt(39, y, title, 10, "b")
        for j, (status, color, _) in enumerate(descriptions):
            a.txt(
                270 + j * 100,
                y,
                d["checks"]["tiers"][key][status],
                10,
                "b",
                color,
                "right",
            )
    a.note(
        650,
        "Two limits on interpretation",
        "For E21, the printed chi-square statistic gives an upper tail near 0.96, far from the reported 0.01. The calculation cannot identify which input is wrong. For E834, only the supplement was available. The main article’s panel references remain open.",
        84,
    )


def examples(doc, d):
    a = Plate(
        doc,
        5,
        "Worked examples",
        "An estimate can conflict with its printed limits, a group size can depend on an assumption, and a correction can settle a unit question. Each calls for a different next step.",
    )
    case = d["cases"]["interval"]
    a.cite(39, 165, "E523", "Perumalsamy et al.", d)
    a.txt(39, 190, "The estimate falls below both printed limits", 15, "b")

    def scale(v):
        return 55 + (v - 33) * 55

    a.line(55, 247, 550, 247, SLATE)
    for i in range(33, 43):
        x = scale(i)
        a.line(x, 243, x, 251, SLATE)
        a.txt(x, 265, i, 9, "s", SLATE, "center")
    for k in ["lower", "upper", "estimate"]:
        x = scale(case[k])
        if k == "estimate":
            a.dot(x, 231, 5, RUST)
        else:
            a.line(x, 224, x, 238, SEA, 2)
        a.txt(x, 215, case[k], 11, "b", RUST if k == "estimate" else SEA, "center")
    a.line(scale(case["lower"]), 231, scale(case["upper"]), 231, SEA, 3)
    a.wrap(
        39,
        291,
        f"Table 3 places the point estimate {case['gap']} mg/L below the lower limit. Subtraction establishes the gap. The original analysis is needed to decide which value to amend.",
        531,
        10.6,
        15,
    )
    a.line(39, 329, 573, 329)
    a.cite(39, 353, "E807", "Li et al.", d)
    a.txt(39, 379, "The reported spread implies different counts", 15, "b")
    bee = d["cases"]["bee"]
    for i, (name, vals) in enumerate(
        [
            ("Group", range(1, 7)),
            ("Printed count", bee["printed"]),
            ("Implied count", bee["implied"]),
        ]
    ):
        y = 400 + i * 27
        a.txt(39, y + 16, name, 10, "b", SLATE)
        for j, v in enumerate(vals):
            col = RUST if i == 2 and v != bee["printed"][j] else NAVY
            if i:
                a.box(183 + 65 * j, y, 60, 24, "FBEADD" if col == RUST else PALE)
            a.txt(213 + 65 * j, y + 16, v, 10.5, "b", col, "center")
    a.wrap(
        39,
        501,
        "Four of six groups differ. Squaring the ratio of standard deviation to standard error recovers sample size for an ordinary independent mean. Shared cages or a model-based error can change that relationship.",
        531,
        10.6,
        15,
    )
    a.line(39, 554, 573, 554)
    a.cite(39, 578, "E240", "Dively et al.", d)
    a.txt(39, 604, "A publisher correction resolves the unit", 15, "b")
    a.box(39, 621, 534, 51, PALE)
    a.txt(55, 652, "mg", 21, "b", RUST)
    a.txt(111, 650, "original", 10, "s", SLATE)
    a.txt(195, 652, "→", 21, "b", NAVY)
    a.txt(250, 652, "µg", 21, "b", SEA)
    a.txt(300, 650, "corrected", 10, "s", SLATE)
    a.txt(554, 651, "1 mg = 1,000 µg", 11, "b", NAVY, "right")
    a.wrap(
        39,
        696,
        "The 2015 correction replaces milligrams with micrograms in the Results. Use the corrected unit when comparing doses. Correction DOI 10.1371/journal.pone.0126043.",
        533,
        10.5,
        15,
    )


def tests(doc, d):
    a = Plate(
        doc,
        6,
        "Numerical checks",
        "We selected 13 F tests in 11 papers because their probabilities appeared inconsistent. The comparison allows half a unit in the last printed decimal place for both F and p.",
    )
    rep = d["review"]["probabilities"]
    a.band(163, "Printed and recomputed probabilities", "Threshold 0.05")
    for x, c, t in [(170, RUST, "Printed p"), (275, SEA, "Recomputed p")]:
        a.dot(x + 4, 368, 4, c)
        a.txt(x + 15, 371, t, 9.3, "b", c)
    a.line(412, 361, 412, 375, NAVY, 1)
    a.txt(421, 371, "0.05", 9.3, "b")
    a.txt(39, 198, "Test rank", 9.5, "b", SLATE)
    for i, row in enumerate(rep["tests"]):
        a.txt(174 + i * 26, 198, row["rank"], 7.6, "b", SLATE, "center")
    for j, (title, ranks, color) in enumerate(
        [("Opposite sides", True, SEA), ("Same side", False, SLATE)]
    ):
        y = 214 + j * 31
        a.txt(39, y + 15, title, 10, "b")
        for i, row in enumerate(rep["tests"]):
            if row["opposite_sides"] == ranks:
                a.box(163 + i * 26, y, 22, 20, color)
        a.txt(
            573,
            y + 15,
            f"{sum(r['opposite_sides'] == ranks for r in rep['tests'])} of 13",
            11,
            "b",
            color,
            "right",
        )
    a.wrap(
        39,
        290,
        "All 13 pairs remain numerically different after allowing for rounding. Ten cross 0.05. The selection was deliberate, so these counts cannot estimate an error rate.",
        534,
        10.6,
        15,
    )
    a.band(342, "Two tests, two implications", "Linear scale from 0 to 0.8")
    for j, (key, who, msg) in enumerate(
        [
            ("E815", "Tian et al.", "The two probabilities straddle 0.05."),
            ("E636", "Thabet et al.", "Both probabilities exceed 0.05."),
        ]
    ):
        row = next(t for t in rep["tests"] if t["rank"] == key)
        y = 395 + j * 79
        a.cite(39, y, key, who, d)
        a.txt(39, y + 26, f"F({row['df'][0]}, {row['df'][1]}) = {row['F']}", 10, "b")
        a.line(171, y + 22, 566, y + 22, RULE, 2)
        threshold = 171 + 395 * rep["alpha"] / 0.8
        a.line(threshold, y + 10, threshold, y + 34, NAVY, 1)
        for v, c in [(float(row["reported"]), RUST), (row["upper_tail"], SEA)]:
            a.dot(171 + 395 * v / 0.8, y + 22, 4.5, c)
        a.txt(39, y + 50, row["reported"], 10, "b", RUST)
        a.txt(92, y + 50, f"{row['upper_tail']:.5f}", 10, "b", SEA)
        a.txt(171, y + 50, msg, 10)
    a.band(555, "Two further checks", "Different questions require different evidence")
    a.cite(39, 589, "E391", "Cornara et al.", d)
    a.wrap(
        39,
        610,
        d["review_notes"]["E391"].replace("on page 6", "on source PDF p. 6"),
        530,
        10.5,
        15,
    )
    a.line(39, 648, 573, 648)
    a.cite(39, 671, "M830", "Tukiainen et al.", d)
    a.wrap(39, 692, d["review_notes"]["M830"], 530, 10.5, 15)
    a.txt(
        39,
        737,
        "In the manuscript, select an author line to jump to the corresponding Results entry.",
        9.2,
        "b",
        SEA,
    )


def render():
    data = inputs()
    doc = pymupdf.open()
    for fn in [front, cohorts, signals, coverage, examples, tests]:
        fn(doc, data)
    doc.set_metadata(
        dict(
            title="Science Audit · Graphical abstracts",
            author="Tucker Chambers and Daniel Ari Friedman",
            subject=fingerprint(data),
        )
    )
    doc.set_toc([[1, h, n] for n, h in enumerate(HEADINGS, 1)])
    doc.subset_fonts()
    pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(3, 3))
    meta = PngImagePlugin.PngInfo()
    meta.add_text(
        "SummarySHA256",
        hashlib.sha256((DOCS / "summary.json").read_bytes()).hexdigest(),
    )
    meta.add_text("InputsSHA256", fingerprint(data))
    Image.frombytes("RGB", (pix.width, pix.height), pix.samples).save(
        COVER, pnginfo=meta
    )
    doc.save(ART, garbage=4, deflate=True, no_new_id=True)
    doc.close()


def check():
    digest = fingerprint(inputs())
    with Image.open(COVER) as cover, pymupdf.open(ART) as doc:
        if (
            cover.info.get("InputsSHA256") != digest
            or doc.metadata["subject"] != digest
            or len(doc) != 6
        ):
            raise ValueError("Regenerate the graphical abstracts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    if not parser.parse_args().check:
        render()
    check()
