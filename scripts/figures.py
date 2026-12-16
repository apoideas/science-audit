"""Build print-ready figures from the reconciled registries. Run from repository root."""

import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as Curve

from ento_audit.release import COHORTS, TIERS, summary

ROOT = Path("docs/manuscript")
INK = "#102C40"
TEAL = "#007771"
ORANGE = "#BF4C25"
MINT = "#64DFCA"
GOLD = "#FFB477"
WHITE = "#FFFFFF"
LIGHT = "#BCD4DB"
MUTED = "#486372"
LABELS = ["Clean", "Hygiene", "Minor L2", "Serious L2", "L3"]
NAMES = ["Entomology", "Nature and Science"]


def canvas(height, background=WHITE):
    fig = plt.figure(figsize=(7.2, height / 100), facecolor=background)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 720), ylim=(height, 0))
    ax.set_axis_off()
    return fig, ax


def label(ax, x, y, value, size=10, color=INK, weight="normal", align="left"):
    ax.text(
        x, y, value, fontsize=size, va="center", ha=align, color=color, weight=weight
    )


def rect(ax, x, y, w, h, color):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor="none"))


def save(fig, path, **metadata):
    fig.savefig(
        path,
        dpi=360,
        metadata={
            "Software": "Science Audit",
            **metadata,
            "SummarySHA256": hashlib.sha256(
                Path("docs/summary.json").read_bytes()
            ).hexdigest(),
        },
    )
    plt.close(fig)


def cover(data):
    pooled = data["pooled"]
    fig, ax = canvas(652, INK)
    label(ax, 29, 33, "GRAPHICAL ABSTRACT", 10, MINT, "bold")
    label(ax, 691, 33, "SCIENCE AUDIT    /    LEAN V3", 9, LIGHT, "bold", "right")
    rect(ax, 29, 56, 662, 1, "#456073")
    for x, value, caption in [
        (29, pooled["empirical"], "empirical entries"),
        (270, data["distinct_dois"], "distinct DOIs"),
        (515, pooled["controls"], "controls set aside"),
    ]:
        label(ax, x, 96, f"{value:,}", 27, WHITE, "bold")
        label(ax, x, 130, caption, 10, LIGHT)
    label(ax, 29, 184, "Which level-three signals became cases?", 18, WHITE, "bold")
    label(
        ax,
        29,
        215,
        "Ribbon width represents the number of empirical entries.",
        10,
        LIGHT,
    )
    label(ax, 29, 257, "EVIDENCE FIELD", 9, MINT, "bold")
    label(ax, 467, 257, "FINAL TRIAGE", 9, MINT, "bold")
    counts = pooled["by_level"]["3"]
    total = sum(counts.values())
    label(ax, 29, 349, str(total), 37, WHITE, "bold")
    label(ax, 29, 394, "Level 3", 12, LIGHT)
    rect(ax, 142, 295, 8, total * 5, WHITE)
    start = 295
    for key, name, end, color in [
        ("L3_misconduct", "L3 cases", 286, GOLD),
        ("L2_serious", "Serious L2", 361, MINT),
        ("L2_minor", "Minor L2", 501, LIGHT),
    ]:
        count = counts[key]
        h = count * 5
        verts = [
            (150, start),
            (280, start),
            (298, end),
            (439, end),
            (439, end + h),
            (298, end + h),
            (280, start + h),
            (150, start + h),
            (150, start),
        ]
        ax.add_patch(
            PathPatch(
                Curve(verts, [1, 4, 4, 4, 2, 4, 4, 4, 79]),
                facecolor=color,
                edgecolor="none",
                alpha=0.86,
            )
        )
        rect(ax, 439, end, 7, h, color)
        label(ax, 467, end + h / 2, str(count), 22, color, "bold")
        label(ax, 535, end + h / 2, name, 13, WHITE, "bold")
        start += h
    rect(ax, 29, 560, 662, 1, "#456073")
    label(ax, 29, 592, "The case index follows final triage.", 15, WHITE, "bold")
    label(
        ax,
        29,
        623,
        "A screening label alone cannot establish the cause of a discrepancy.",
        10,
        LIGHT,
    )
    save(fig, ROOT / "assets/graphical-abstract.png")


def matrix(data):
    fig, ax = canvas(193)
    label(ax, 4, 17, "Evidence level", 10, INK, "bold")
    for j, name in enumerate(LABELS):
        label(ax, 191 + j * 117, 17, name, 10, INK, "bold", "center")
    for i, (level, row) in enumerate(sorted(data["pooled"]["by_level"].items())):
        y = 35 + i * 39
        label(ax, 5, y + 17, f"Level {level}", 10, INK, "bold")
        for j, tier in enumerate(TIERS):
            n = row.get(tier, 0)
            x = 135 + 117 * j
            color = (
                "#EDF2F4"
                if not n
                else ORANGE
                if i == 3 and j < 4
                else TEAL
                if i == TIERS[tier]
                else "#D2E7E4"
            )
            rect(ax, x, y, 112, 35, color)
            label(
                ax,
                x + 56,
                y + 17,
                str(n),
                11,
                WHITE if color in (TEAL, ORANGE) else INK,
                "bold" if n else "normal",
                "center",
            )
    save(fig, ROOT / "figures/levels.png")


def rank(data):
    fig, ax = canvas(205)
    label(ax, 4, 14, "Rank block ends at", 9, MUTED, "bold")
    for j in range(10):
        label(ax, 208 + 53.5 * j, 14, f"{(j + 1) * 100:,}", 9, MUTED, "bold", "center")
    for i, (name, key) in enumerate(zip(NAMES, COHORTS)):
        y = 31 + i * 87
        blocks = data["cohorts"][key]["rank_blocks"]
        for k, (field, color) in enumerate([("serious", TEAL), ("l3", ORANGE)]):
            top = y + 36 * k
            label(ax, 4, top + 16, name if k == 0 else "", 9, INK, "bold")
            label(
                ax, 173, top + 16, "L2" if k == 0 else "L3", 9, color, "bold", "right"
            )
            for j, b in enumerate(blocks):
                x = 183 + 53.5 * j
                n = b[field]
                rect(ax, x, top, 50, 32, "#EEF3F5")
                rect(ax, x, top + 32 - 2.25 * n, 50, 2.25 * n, color)
                label(ax, x + 25, top + 9, str(n), 10, INK, "bold", "center")
    save(fig, ROOT / "figures/ranks.png")


def signals(data):
    """One square per numerical level-three entry, grouped by final tier."""
    fig, ax = canvas(207)
    rect(ax, 0, 0, 720, 46, INK)
    label(ax, 14, 23, "Where did the level-three signals go?", 13, WHITE, "bold")
    label(ax, 706, 23, "One square per entry", 10, MINT, "bold", "right")
    groups = [
        ("L3_misconduct", "L3", TEAL),
        ("L2_serious", "Serious L2", MUTED),
        ("L2_minor", "Minor L2", ORANGE),
    ]
    for i, (cohort, name) in enumerate(zip(COHORTS, NAMES, strict=True)):
        counts = data["cohorts"][cohort]["by_level"]["3"]
        y = 71 + i * 43
        label(ax, 9, y, name, 9.5, INK, "bold")
        x = 171
        for tier, _, color in groups:
            for _ in range(counts[tier]):
                rect(ax, x, y - 7, 13, 15, color)
                x += 15
            x += 4
        label(ax, 706, y, str(sum(counts.values())), 11, INK, "bold", "right")
    rect(ax, 0, 143, 720, 63, "#EEF3F5")
    for j, (tier, name, color) in enumerate(groups):
        x = 20 + j * 237
        rect(ax, x, 166, 15, 15, color)
        label(
            ax,
            x + 25,
            173,
            f"{name}   {data['pooled']['by_level']['3'][tier]}",
            11,
            color,
            "bold",
        )
    save(fig, ROOT / "figures/signals.png")


def yearmix():
    from ento_audit.standardize import run

    data = run(
        Path("configs/all.toml"), "publication_year", ["L2_serious", "L3_misconduct"]
    )
    if data != json.loads(Path("docs/standardized.json").read_text()):
        raise ValueError("Stale standardization results")
    result = data["comparison"]
    pairs = sorted(result["omit_one_gap_pp"].items())
    fig, ax = canvas(230)
    label(
        ax,
        4,
        14,
        "Serious L2 or L3   /   Entomology minus Nature and Science",
        11,
        INK,
        "bold",
    )
    label(ax, 715, 14, "Omitted year", 10, MUTED, "bold", "right")

    def y(v):
        return 184 - (v - 4) * 149

    for tick in (4, 4.2, 4.4, 4.6, 4.8):
        label(ax, 32, y(tick), f"{tick:.1f}", 9, MUTED, "normal", "right")
        rect(ax, 44, y(tick), 668, 1, "#d9e5eb")
    baseline = result["standardized"]["gap_pp"]
    ax.plot([44, 712], [y(baseline)] * 2, color=INK, lw=1, ls="--")
    for j, (yr, value) in enumerate(pairs):
        x = 56 + 35.7 * j
        color = TEAL if value >= baseline else ORANGE
        ax.plot([x, x], [y(baseline), y(value)], color=color, lw=1.35)
        ax.scatter([x], [y(value)], s=28, color=color, zorder=3)
        if value in result["range_pp"]:
            label(
                ax,
                x,
                y(value) + (-14 if value > baseline else 14),
                f"{value:.3f}",
                9,
                color,
                "bold",
                "center",
            )
        if j % 2 == 0 or value in result["range_pp"]:
            label(ax, x, 205, yr, 8, INK, "normal", "center")
    save(
        fig,
        ROOT / "figures/yearmix.png",
        AnalysisSHA256=hashlib.sha256(
            Path("docs/standardized.json").read_bytes()
        ).hexdigest(),
    )


if __name__ == "__main__":
    report = summary(Path("audits"))
    if report != json.loads(Path("docs/summary.json").read_text()):
        raise SystemExit("Reconcile the registry summary before drawing figures.")
    cover(report)
    matrix(report)
    rank(report)
    signals(report)
    yearmix()
