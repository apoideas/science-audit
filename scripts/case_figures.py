"""Recompute the case atlas from published excerpts and released transcriptions."""

import argparse
import ast
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import re
import numpy as np
from scipy import stats

if __package__:
    from .figures import (
        canvas,
        label,
        rect,
        ROOT,
        TEAL,
        ORANGE,
        INK,
        MUTED,
        WHITE,
        save,
    )
else:
    from figures import canvas, label, rect, ROOT, TEAL, ORANGE, INK, MUTED, WHITE, save

PALE = "#E7F4F0"
GRAY = "#F1F5F7"
PEACH = "#FBECE5"
PAPERS = [
    "mao",
    "resistance",
    "interval",
    "silkworm",
    "bee",
    "pollen",
    "plants",
    "cricket",
    "rice",
    "cold",
]


def literal(source, variable):
    for node in ast.parse(source.read_text()).body:
        if (
            isinstance(node, ast.Assign)
            and getattr(node.targets[0], "id", None) == variable
        ):
            return ast.literal_eval(node.value)
    raise ValueError(variable)


def inputs():
    folders = sorted(Path("audits").glob("*/l3_cases/*/evidence.json"))
    records = {}
    for path, key in zip(folders, PAPERS, strict=True):
        doc = json.loads(path.read_text())
        records[key] = {
            "doi": doc["paper"]["doi"],
            "rank": doc["paper"]["citation_rank_in_cohort"],
            "source": str(path),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "finding_count": len(doc["confirmed_forensic_findings"]),
        }

    def quote(i, j):
        return json.loads(folders[i].read_text())["confirmed_forensic_findings"][j][
            "verbatim_quote"
        ]

    groups = quote(0, 1).split(" | ")
    values = [re.findall(r"([\w-]+) ([\d.]+)±([\d.]+)", s)[:7] for s in groups]
    if any(len(g) != 7 for g in values):
        raise ValueError("Recheck supplement transcriptions")
    records["mao"].update(values=values, matches=sum(x == y for x, y in zip(*values)))
    matrix = np.eye(10)
    for i, row in enumerate(literal(folders[1].with_name("verify.py"), "lower")):
        matrix[i, :i] = row
        matrix[:i, i] = row
    r = matrix[7, 1]
    p = 2 * stats.t.sf(abs(r) * np.sqrt(12 / (1 - r * r)), 12)
    records["resistance"].update(
        eigenvalues=np.linalg.eigvalsh(matrix).round(4).tolist(),
        r=float(r),
        n=14,
        p=round(float(p), 4),
        printed_p=0.034,
    )
    mid, lo, hi = map(
        float, re.search(r"(\d+\.\d+) \(([\d.]+)–([\d.]+)\)", quote(2, 3)).groups()
    )
    records["interval"].update(estimate=mid, lower=lo, upper=hi, gap=round(lo - mid, 2))
    q = quote(3, 0)
    groups = [
        [float(re.search(cell + r"=([\d.]+)", q)[1]) for cell in cells]
        for cells in (("C4", "D4"), ("F4", "G4"))
    ]
    augmented = [g + [float(np.mean(g))] for g in groups]
    records["silkworm"].update(
        groups=groups,
        augmented=augmented,
        p_values=[
            round(float(stats.ttest_ind(*pair, equal_var=True).pvalue), 5)
            for pair in (groups, augmented)
        ],
    )
    rows = literal(folders[4].with_name("verify.py"), "s1_rows")
    records["bee"].update(
        printed=[row[1] for row in rows],
        implied=[round((row[3] / row[4]) ** 2) for row in rows],
    )
    # Visual check of the journal PDF, Table 2. See docs/atlas.md for the source binding.
    rutin = float(re.search(r"(\d+\.\d+) ± 309\.08", quote(5, 1))[1])
    rows = json.loads(Path("docs/pollen-check.json").read_text())["rows"]
    location = json.loads(folders[5].read_text())["confirmed_forensic_findings"][2][
        "location"
    ]
    records["pollen"].update(
        rutin_micrograms=rutin,
        rutin_mg=round(rutin / 1000, 5),
        scale=1000,
        conversion_exponent=-3,
        sections=[float(v) for v in re.findall(r"Section (\d+\.\d+)", location)],
        matches=sum(max(row["pattern_hits"]) for row in rows),
        detections=sum(row["detected"] for row in rows),
    )
    records["plants"].update(
        proposed_pairs=[["oeL2", "WT"], ["oeL1", "pL1-1"], ["opr3", "pL2-5"]]
    )
    m, s, n = 0.01, 0.17, 3
    records["cricket"].update(
        n=n, mean=m, sd=s, upper=round((m + 0.005) * np.sqrt(n), 4), lower=s - 0.005
    )
    pair = ["1.0524319856266", "1.319856266"]
    match = SequenceMatcher(None, *pair, autojunk=False).find_longest_match()
    records["rice"].update(
        pair=pair, shared=pair[0][match.a : match.a + match.size], digits=match.size
    )
    samples = folders[9].with_name("verify.py")
    deltas = []
    for temp in ("22", "4"):
        left = literal(samples, "dopa_" + temp)
        right = (
            literal(samples, "norad_" + temp)[:3]
            + literal(samples, "adren_" + temp)[3:]
        )
        deltas.append(np.max(abs(np.array(left) - right), axis=1).round(2).tolist())
    records["cold"].update(
        deltas=deltas,
        exact=int(np.sum(np.array(deltas) == 0)),
        near=int(np.sum(np.array(deltas) == 0.01)),
    )
    return json.loads(json.dumps(records))


def frame(title, subtitle):
    fig, ax = canvas(300)
    rect(ax, 0, 0, 720, 60, INK)
    label(ax, 17, 20, title, 13, WHITE, "bold")
    label(ax, 17, 43, subtitle, 9, "#CAECE7")
    return fig, ax


def line(ax, x1, y1, x2, y2, color=MUTED, width=1):
    ax.plot([x1, x2], [y1, y2], color=color, lw=width, solid_capstyle="round")


def center(ax, x, y, value, size=11, color=INK, bold=False):
    label(ax, x, y, value, size, color, "bold" if bold else "normal", "center")


def note(ax, text):
    rect(ax, 0, 268, 720, 32, GRAY)
    label(ax, 13, 284, text, 9, INK, "bold")


def mao(d):
    f, a = frame(
        "Five of seven printed pairs recur",
        "Supplementary Tables 2 and 5   /   Each pair is mean ± SD at the printed precision",
    )
    for j, (u, v) in enumerate(zip(*d["values"])):
        x = 135 + j * 83
        center(a, x + 40, 93, u[0], 9, INK, True)
        for i, row in enumerate((u, v)):
            y = 111 + 70 * i
            rect(a, x, y, 79, 64, PALE if u == v else PEACH)
            center(a, x + 39, y + 21, row[1], 11, TEAL if u == v else ORANGE, True)
            center(a, x + 39, y + 44, "± " + row[2], 10)
    for y, name in [(143, "WT · day 16"), (213, "Vigor · day 14")]:
        label(a, 4, y, name, 10, INK, "bold")
    note(
        a,
        "Teal marks equal pairs. Orange marks the two compounds with different values.",
    )
    return f


def resistance(d):
    f, a = frame(
        "Can these correlations share one sample?",
        "Table 4   /   Eigenvalues of the symmetric matrix reconstructed from its lower triangle",
    )
    vals = d["eigenvalues"]
    for tick in [0, 1, 2, 3]:
        y = 225 - tick * 34
        line(a, 35, y, 710, y, INK if tick == 0 else "#DCE5E8")
        label(a, 10, y, str(tick), 9)
    for j, v in enumerate(vals):
        x = 52 + j * 66
        rect(a, x, 225 - 34 * v, 38, 34 * v, ORANGE if v < 0 else TEAL)
        center(
            a,
            x + 19,
            246 if v < 0 else 212 - 34 * v,
            f"{v:.3f}",
            9,
            ORANGE if v < 0 else INK,
            True,
        )
    note(
        a,
        "The negative value rules out an exact common-sample correlation matrix as transcribed.",
    )
    return f


def interval(d):
    f, a = frame(
        "The estimate lies below the printed interval",
        "Table 3   /   Palmitic acid concentration in milligrams per litre",
    )

    def x(v):
        return 45 + (v - 33) * 69

    for t in range(33, 43):
        line(a, x(t), 174, x(t), 189, "#ACBCC2")
        center(a, x(t), 207, str(t), 10)
    line(a, x(33), 181, x(42), 181)
    left, r, m = [x(d[k]) for k in ("lower", "upper", "estimate")]
    line(a, left, 139, r, 139, TEAL, 5)
    for px, val in [(left, d["lower"]), (r, d["upper"])]:
        line(a, px, 127, px, 151, TEAL, 2)
        center(a, px, 109, f"{val:.2f}", 12, TEAL, True)
    a.scatter([m], [139], s=115, color=ORANGE)
    center(a, m, 109, f"{d['estimate']:.2f}", 12, ORANGE, True)
    center(a, (left + r) / 2, 239, "Reported confidence limits", 10, TEAL, True)
    center(a, m, 239, "Point estimate", 10, ORANGE, True)
    note(
        a,
        f"The lower limit exceeds the estimate by {d['gap']:.2f} mg/L. Check the fitted output and table layout.",
    )
    return f


def silkworm(d):
    f, a = frame(
        "An average adds no independent information",
        "Source Data · Fig. 7b   /   Six-hour row, two groups, equal-variance two-sided t tests",
    )
    for j, h in enumerate(("Input 1", "Input 2", "Computed mean")):
        center(a, 135 + 165 * j, 94, h, 10, MUTED, True)
    for i, row in enumerate(d["augmented"]):
        y = 112 + 69 * i
        for j, k in enumerate(("CDE", "FGH")[i]):
            x = 59 + j * 165
            rect(a, x, y, 153, 53, PALE if j < 2 else PEACH)
            label(a, x + 7, y + 26, k + "4", 9, MUTED)
            label(a, x + 37, y + 26, f"{row[j]:.8f}", 10, INK, "bold")
    for i, txt in enumerate(("Inputs alone", "With means")):
        label(a, 566, 117 + i * 74, txt, 9, MUTED)
        label(
            a,
            566,
            142 + i * 74,
            f"p = {d['p_values'][i]:.5f}",
            12,
            TEAL if not i else ORANGE,
            "bold",
        )
    note(
        a,
        "Orange shows the counterfactual test that treats calculated means as independent observations.",
    )
    return f


def bee(d):
    f, a = frame(
        "Printed and implied sample sizes",
        "Supplementary S1   /   Assuming the usual standard error of an unweighted arithmetic mean",
    )
    for j, k in enumerate([21, 22, 23, 24]):
        x = 220 + j * 140
        center(a, x, 82, str(k), 10, INK, True)
        line(a, x, 98, x, 249, "#CEDCE1")
    for i, n in enumerate(d["implied"]):
        y = 108 + i * 26
        x = 220 + (n - 21) * 140
        label(a, 10, y, ["Day 3", "Day 7", "Day 11"][i // 2], 9, INK, "bold")
        label(a, 85, y, "Control" if i % 2 else "Treated", 9)
        line(a, x, y, 640, y, ORANGE, 1.8)
        a.scatter([640], [y], s=61, facecolors=WHITE, edgecolors=INK, zorder=4)
        a.scatter([x], [y], s=25, color=TEAL if n == 24 else ORANGE, zorder=5)
    note(
        a,
        "Open circles mark the printed N. Filled points show rounded (SD / SE)². Four rows differ.",
    )
    return f


def pollen(d):
    f, a = frame(
        "One glyph changes the scale by a factor of 1,000",
        "Table 2   /   Rutin in BB3, expressed per 100 g",
    )
    for i, (h, unit, val, col) in enumerate(
        [
            ("Rendered journal page", "µg", d["rutin_mg"], TEAL),
            ("Extracted PDF text", "mg", d["rutin_micrograms"], ORANGE),
        ]
    ):
        x = 5 + i * 361
        rect(a, x, 80, 348, 169, PALE if i == 0 else PEACH)
        center(a, x + 174, 111, h, 12, col, True)
        center(a, x + 174, 151, f"12,613.49 {unit} / 100 g", 14)
        center(a, x + 174, 184, "↓", 14, col)
        center(
            a, x + 174, 220, f"{val:,.5f}".rstrip("0") + " mg / 100 g", 14, col, True
        )
    note(
        a,
        "Use the rendered microgram label. The milligram reading is a text extraction error.",
    )
    return f


def plants(d):
    f, a = frame(
        "Which plant pairs would have to align?",
        "Schematic of the dossier hypothesis   /   No source pixels are reproduced",
    )
    for x, h in [(165, "Figure 3a · rows"), (558, "Figure 5b · columns")]:
        center(a, x, 87, h, 11, INK, True)
    for i, (src, dst) in enumerate(d["proposed_pairs"]):
        y = 111 + i * 48
        for x, name in [(45, src), (439, dst)]:
            rect(a, x, y, 240, 39, PALE if x == 45 else GRAY)
            center(a, x + 120, y + 19, name, 11, INK, True)
        a.annotate(
            "",
            xy=(431, y + 19),
            xytext=(294, y + 19),
            arrowprops=dict(arrowstyle="->", lw=1.6, color=ORANGE, linestyle="dashed"),
        )
    note(
        a,
        "Dashed arrows are proposed correspondences. Testing them requires the original photographs.",
    )
    return f


def cricket(d):
    f, a = frame(
        "Can three nonnegative values have this spread?",
        "Table 4   /   Vitamin B12, PB diet, milligrams per 100 g dry matter",
    )

    def x(v):
        return 39 + v * 3510

    for i, (val, title, col) in enumerate(
        [
            (d["upper"], "Largest admissible SD", TEAL),
            (d["lower"], "Smallest reported SD", ORANGE),
        ]
    ):
        y = 106 + i * 73
        label(a, 39, y - 17, title + "   " + f"{val:.4f}", 11, col, "bold")
        rect(a, 39, y, x(val) - 39, 20, col)
    line(a, 39, 220, x(0.18), 220)
    for k in range(7):
        center(a, x(k * 0.03), 240, f"{k * 0.03:.2f}", 9)
    note(
        a,
        "Both limits allow rounding by half a unit in the last printed decimal place.",
    )
    return f


def rice(d):
    f, a = frame(
        "A shared suffix in two reported values",
        "Source Data · Fig. 5e   /   Strings aligned at the last digit, not at the decimal point",
    )
    for j, value in enumerate(d["pair"]):
        y = 98 + j * 75
        label(a, 10, y + 25, ("D11", "F11")[j], 12, INK, "bold")
        for i, c in enumerate(reversed(value)):
            x = 674 - i * 40
            rect(a, x, y, 37, 53, PALE if i < d["digits"] else GRAY)
            center(a, x + 18, y + 26, c, 15, TEAL if i < d["digits"] else INK, True)
    note(
        a,
        "The nine highlighted digits coincide. A selected match alone gives no false-positive rate.",
    )
    return f


def cold(d):
    f, a = frame(
        "How close are the reported mean and error pairs?",
        "Supplementary Table 3   /   Larger absolute difference of the two components in each pair",
    )
    for j, name in enumerate(
        ("WT", "IL4/13 null", "STAT6 null", "IL4R control", "LysMCre")
    ):
        x = 93 + j * 124
        center(a, x + 58, 91, name, 10, INK, True)
        center(a, x + 58, 113, "Noradrenaline" if j < 3 else "Adrenaline", 9, MUTED)
        for i, row in enumerate(d["deltas"]):
            y = 134 + i * 60
            n = row[j]
            rect(a, x, y, 117, 52, PALE if n == 0 else GRAY if n <= 0.01 else PEACH)
            center(
                a,
                x + 58,
                y + 26,
                f"{n:.2f}",
                13,
                TEAL if n == 0 else INK if n <= 0.01 else ORANGE,
                True,
            )
    for y, h in [(160, "22 °C"), (220, "4 °C")]:
        label(a, 7, y, h, 11, INK, "bold")
    note(
        a,
        "Dopamine is compared with the named analyte. Four pairs match exactly and five differ by 0.01.",
    )
    return f


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify archived inputs without overwriting figures",
    )
    args = parser.parse_args()
    records = inputs()
    if args.check:
        if records != json.loads(Path("docs/case-data.json").read_text()):
            raise SystemExit("Stale docs/case-data.json")
    else:
        for draw in (
            mao,
            resistance,
            interval,
            silkworm,
            bee,
            pollen,
            plants,
            cricket,
            rice,
            cold,
        ):
            data = records[draw.__name__]
            digest = hashlib.sha256(
                json.dumps(data, sort_keys=True).encode()
            ).hexdigest()
            save(draw(data), ROOT / f"figures/{draw.__name__}.png", CaseSHA256=digest)
    print(json.dumps(records, indent=2, ensure_ascii=False))
