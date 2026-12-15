"""Generate 3 'Clean White PDF' editorial forensic graphics (White / Pure Black / Crimson Red / Cobalt Blue) for v2 Wave 1."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pymupdf

ART_DIR = Path("/Users/tuckerchambers/.gemini/antigravity/brain/e9d9e95d-5518-474c-9194-1d5b8ec61e04")
MASTER = json.loads(Path("reports/v2/wave1/wave1_master_audit.json").read_text(encoding="utf-8"))
MMAP = {p["opaque_id"]: p for p in MASTER}

# Clean White PDF Editorial Styling: Pure White, Deep Ink Black, Crimson Red, Cobalt Blue
RED = "#b91c1c"
BLUE = "#1d4ed8"
INK = "#0f172a"
SLATE = "#475569"
LIGHT = "#e2e8f0"
MID_BLUE = "#93c5fd"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.8,
    "axes.titlesize": 11.2,
    "axes.titleweight": "bold",
    "axes.edgecolor": INK,
    "axes.linewidth": 0.85,
    "figure.facecolor": "#ffffff",
    "axes.facecolor": "#ffffff",
    "text.color": INK,
})


def _crop_pdf(pdf_path: Path, page_1idx: int, rect_frac: tuple[float, float, float, float], dpi: int = 240) -> np.ndarray:
    doc = pymupdf.open(str(pdf_path))
    page = doc[page_1idx - 1]
    r = page.rect
    clip = pymupdf.Rect(
        r.x0 + rect_frac[0] * r.width,
        r.y0 + rect_frac[1] * r.height,
        r.x0 + rect_frac[2] * r.width,
        r.y0 + rect_frac[3] * r.height,
    )
    pix = page.get_pixmap(dpi=dpi, clip=clip)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    if pix.n == 4:
        arr = arr[:, :, :3]
    doc.close()
    return arr.copy()


def build_fig1_landscape() -> None:
    top = [p for p in MASTER if p["cohort"] == "top_empirical_v2"]
    fig = plt.figure(figsize=(16.2, 9.2), dpi=220)
    gs = fig.add_gridspec(2, 2, hspace=0.45, wspace=0.46, top=0.86, bottom=0.09, left=0.16, right=0.96)

    fig.suptitle(
        "v2 Wave 1 Entomology Audit (250 Empirical Papers + 10 Sealed Controls): Verdict Landscape & Validation",
        fontsize=14.8, fontweight="bold", color=INK, y=0.955,
    )
    fig.text(
        0.5, 0.912,
        "95.2% strict original empirical & meta-analysis purity · Focused triage on Misconduct Indicators (Red) & Serious Analytical Errors (Blue) · 336 false alarms pruned",
        ha="center", fontsize=10, color=SLATE,
    )

    # Panel A: Wave 1 (n=250) vs Cumulative Phase 1 + Wave 1 (n=350)
    axA = fig.add_subplot(gs[0, 0])
    labels = ["v2 Wave 1 Only\n(250 Empirical Papers)", "Cumulative Audit\n(Phase 1 + Wave 1 = 350)"]
    l3_p = [9 / 250 * 100, (12 + 9) / 350 * 100]
    l2s_p = [73 / 250 * 100, (49 + 73) / 350 * 100]
    rest_p = [100 - l3_p[0] - l2s_p[0], 100 - l3_p[1] - l2s_p[1]]
    y = np.arange(2)
    axA.barh(y, l3_p, color=RED, height=0.46, label="Level 3: Misconduct Indicator")
    axA.barh(y, l2s_p, left=l3_p, color=BLUE, height=0.46, label="Level 2: Serious Error (Not Fraud)")
    axA.barh(y, rest_p, left=np.array(l3_p) + np.array(l2s_p), color="#cbd5e1", height=0.46, label="Minor Limitation / Clean")
    for i in range(2):
        axA.text(l3_p[i] / 2, i - 0.30, f"{l3_p[i]:.1f}% L3", ha="left", va="bottom", color=RED, fontweight="bold", fontsize=8.8)
        axA.text(l3_p[i] + l2s_p[i] / 2, i, f"{l2s_p[i]:.1f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=10)
        axA.text(l3_p[i] + l2s_p[i] + rest_p[i] / 2, i, f"{rest_p[i]:.1f}%", ha="center", va="center", color=INK, fontweight="bold", fontsize=10)
    axA.set_yticks(y); axA.set_yticklabels(labels, fontweight="bold")
    axA.set_xlim(0, 100); axA.set_xlabel("Share of Audited Papers (%)")
    axA.set_title("A. Prevalence: 3.6% L3 & 29.2% Serious L2 in Wave 1", loc="left", pad=12)
    axA.set_ylim(1.55, -0.62)
    axA.legend(loc="lower center", bbox_to_anchor=(0.5, -0.34), ncol=3, frameon=False, fontsize=8.6)
    axA.spines[["top", "right"]].set_visible(False)

    # Panel B: Triple-Blind Calibration Scorecard
    axB = fig.add_subplot(gs[0, 1])
    cal_lbls = [
        "Planted Synthetic Traps\nCaught Blind (5 / 5)",
        "Content-Flawed Retractions\nCaught Blind (3 / 3)",
        "Publisher Admin Removals\nCleared as Clean (2 / 2)",
        "Random Clean Spot-Audit\nZero Missed L3/L2-Serious (8 / 8)",
        "Empirical Cohort Purity\n(238 / 250 Strict Empirical)",
    ]
    cal_vals = [100.0, 100.0, 100.0, 100.0, 95.2]
    cal_cols = [INK, RED, BLUE, BLUE, SLATE]
    yb = np.arange(len(cal_lbls))
    bars = axB.barh(yb, cal_vals, color=cal_cols, height=0.52)
    for b, v in zip(bars, cal_vals):
        axB.text(v - 3.0, b.get_y() + b.get_height() / 2, f"{v:.1f}%", ha="right", va="center", color="white", fontweight="bold", fontsize=9.5)
    axB.set_yticks(yb); axB.set_yticklabels(cal_lbls, fontsize=9.0)
    axB.set_xlim(0, 106); axB.set_xlabel("Validation Score (%)")
    axB.set_title("B. Triple-Blind Controls & Specificity Proof", loc="left")
    axB.invert_yaxis()
    axB.spines[["top", "right"]].set_visible(False)

    # Panel C: Annual Wave 1 Distribution (2020-2026)
    axC = fig.add_subplot(gs[1, 0])
    yrs = [2020, 2021, 2022, 2023, 2024, 2025, 2026]
    c_l3 = [sum(1 for p in top if p["publication_year"] == yr and p["final_triage_tier"] == "L3_misconduct") for yr in yrs]
    c_l2s = [sum(1 for p in top if p["publication_year"] == yr and p["final_triage_tier"] == "L2_serious") for yr in yrs]
    c_rest = [sum(1 for p in top if p["publication_year"] == yr and p["final_triage_tier"] not in {"L3_misconduct", "L2_serious"}) for yr in yrs]
    x = np.arange(len(yrs))
    axC.bar(x, c_l3, color=RED, width=0.56, label="L3 Misconduct")
    axC.bar(x, c_l2s, bottom=c_l3, color=BLUE, width=0.56, label="L2 Serious Error")
    axC.bar(x, c_rest, bottom=np.array(c_l3) + np.array(c_l2s), color="#cbd5e1", width=0.56, label="Minor / Clean")
    for i in range(len(yrs)):
        if c_l3[i] > 0:
            axC.text(i, c_l3[i] / 2, str(c_l3[i]), ha="center", va="center", color="white", fontweight="bold", fontsize=9.0)
        axC.text(i, c_l3[i] + c_l2s[i] / 2, str(c_l2s[i]), ha="center", va="center", color="white", fontweight="bold", fontsize=9.2)
        axC.text(i, c_l3[i] + c_l2s[i] + c_rest[i] / 2, str(c_rest[i]), ha="center", va="center", color=INK, fontweight="bold", fontsize=9.2)
    axC.set_xticks(x); axC.set_xticklabels([str(yr) for yr in yrs], fontweight="bold")
    axC.set_ylabel("Papers Audited per Year")
    axC.set_ylim(0, 44)
    axC.set_title("C. Year-Stratified Verdicts Across 2020–2026 (n = 250)", loc="left")
    axC.spines[["top", "right"]].set_visible(False)

    # Panel D: Confirmed L3 + L2_serious Findings by Domain
    axD = fig.add_subplot(gs[1, 1])
    dom_cnt = Counter()
    for p in top:
        if p["final_triage_tier"] in {"L3_misconduct", "L2_serious"}:
            for f in p.get("confirmed_findings", []):
                if f.get("severity", 0) >= 2:
                    dom_cnt[f["domain"]] += 1
    dom_rows = [
        ("Statistics & Numbers", dom_cnt.get("stats_numerical", 0), BLUE),
        ("Biology & Methods", dom_cnt.get("entomology_bio", 0), INK),
        ("Citation Integrity", dom_cnt.get("citation_attribution", 0), RED),
        ("Reproducibility / Data", dom_cnt.get("metadata_reproducibility", 0), SLATE),
        ("Images & Figures", dom_cnt.get("image_visual", 0), RED),
        ("Text / AI Leaks", dom_cnt.get("text_papermill", 0), RED),
    ]
    dom_rows.sort(key=lambda t: t[1], reverse=True)
    yd = np.arange(len(dom_rows))
    barsD = axD.barh(yd, [t[1] for t in dom_rows], color=[t[2] for t in dom_rows], height=0.54)
    for b, (_, cnt, _) in zip(barsD, dom_rows):
        axD.text(cnt + 2.0, b.get_y() + b.get_height() / 2, str(cnt), va="center", fontweight="bold", fontsize=9.8, color=INK)
    axD.set_yticks(yd); axD.set_yticklabels([t[0] for t in dom_rows], fontsize=9.6)
    axD.set_xlim(0, max(t[1] for t in dom_rows) * 1.15)
    axD.set_xlabel("Verified Serious / Misconduct Findings (Wave 1 Top-250)")
    axD.set_title("D. Breakdown of Confirmed Issues by Category", loc="left")
    axD.invert_yaxis()
    axD.spines[["top", "right"]].set_visible(False)

    fig.savefig(ART_DIR / "v2w1_fig1_editorial_landscape.png", dpi=220)
    plt.close(fig)


def build_fig2_l3_spotlights() -> None:
    fig = plt.figure(figsize=(16.0, 9.2), dpi=220)
    gs = fig.add_gridspec(2, 2, hspace=0.44, wspace=0.28, top=0.86, bottom=0.08, left=0.07, right=0.96)
    fig.suptitle(
        "v2 Wave 1 Level 3 Misconduct Indicators — Primary Visual & Mathematical Proofs",
        fontsize=14.8, fontweight="bold", color=INK, y=0.955,
    )
    fig.text(
        0.5, 0.912,
        "Four independent unretracted empirical papers (2022–2025) exhibiting impossible formulas, mismatched chemical structures, or synthetic error templates",
        ha="center", fontsize=10, color=SLATE,
    )

    # Panel A: V2W1-239 (Frontiers in Microbiology 2024) Fig. 4A linear chain vs Fig. 4C-D multi-ring molecule!
    axA = fig.add_subplot(gs[0, 0])
    p239_pdf = Path(MMAP["V2W1-239"]["local_dir"]) / "main.pdf"
    crop_f4 = _crop_pdf(p239_pdf, 7, (0.085, 0.095, 0.485, 0.282), dpi=250)
    axA.imshow(crop_f4)
    axA.set_xticks([]); axA.set_yticks([])
    for sp in axA.spines.values():
        sp.set_edgecolor(RED); sp.set_linewidth(2.0)
    axA.set_title("A. 'Biocontrol effects of chemical molecules...' (Front. Microbiol. 2024)\nPanel A = Straight Chain; Panel D = Bulky Multi-Ring Molecule!", fontsize=9.8, color=RED, loc="left")
    axA.text(0.5, -0.05, "Plus: mislabels fish protein (PDB 1H22) as moth enzyme, cites US pharmacy diabetes paper,\nand leaks ChatGPT prompt reply ('Clarified the information...') directly into Discussion!",
             transform=axA.transAxes, ha="center", va="top", fontsize=8.3, color=INK,
             bbox=dict(boxstyle="round,pad=0.32", facecolor="#fef2f2", edgecolor=RED, lw=0.8))

    # Panel B: V2W1-131 (LWT 2024) Single-Lab 14% Uncertainty Fabricated as 3 Replicates
    axB = fig.add_subplot(gs[0, 1])
    aa_names = ["Aspartic", "Glutamic", "Glycine", "Histidine", "Isoleucine"]
    cricket_cv = [0.70/4.98*100, 0.90/6.39*100, 0.44/3.17*100, 0.20/1.44*100, 0.31/2.24*100]
    locust_cv  = [0.69/4.93*100, 1.00/7.16*100, 0.54/3.83*100, 0.21/1.52*100, 0.34/2.45*100]
    mealworm_cv = [0.06/4.86*100, 0.21/6.48*100, 0.11/3.18*100, 0.07/1.88*100, 0.08/2.49*100]
    xb = np.arange(len(aa_names)); w = 0.25
    axB.bar(xb - w, cricket_cv, width=w, color=RED, label="House Cricket (Flat 14.0% Lab Margin!)")
    axB.bar(xb, locust_cv, width=w, color="#7f1d1d", label="Migratory Locust (Flat 14.0% Lab Margin!)")
    axB.bar(xb + w, mealworm_cv, width=w, color=BLUE, label="Yellow Mealworm (Natural 1–4% Scatter)")
    axB.axhline(14.0, color=INK, ls="--", lw=1.3, label="Exact 14.0% Commercial Lab Spec")
    axB.set_xticks(xb); axB.set_xticklabels(aa_names, fontweight="bold")
    axB.set_ylim(0, 21.5); axB.set_ylabel("Standard Deviation ÷ Average (%)")
    axB.set_title("B. 'Evaluating protein quality in edible insects...' (LWT 2024)\n33/34 Cricket & Locust Rows = Exact 14% Template", fontsize=9.8, color=RED, loc="left")
    axB.legend(loc="upper right", fontsize=7.6, frameon=True)
    axB.spines[["top", "right"]].set_visible(False)

    # Panel C: V2W1-026 (Scientific Reports 2025) Impossible >100% Body Weight Sum + Constant 12.45% Fat Error
    axC = fig.add_subplot(gs[1, 0])
    diets = ["Diet 3\n(129.9%!)", "Diet 10\n(101.2%!)", "Diet 15\n(100.8%!)"]
    prot = np.array([49.26, 11.45, 25.43])
    carb = np.array([40.75, 74.83, 54.71])
    fat  = np.array([39.91, 14.90, 20.64])
    xc = np.arange(3)
    axC.bar(xc, prot, width=0.45, color=INK, label="Protein (%)")
    axC.bar(xc, carb, bottom=prot, width=0.45, color=BLUE, label="Carbohydrates (%)")
    axC.bar(xc, fat, bottom=prot + carb, width=0.45, color=RED, label="Fat (%)")
    axC.axhline(100.0, color=RED, ls="--", lw=1.8, label="Physical Ceiling: 100% of Body Weight")
    for i, tot in enumerate(prot + carb + fat):
        axC.text(i, tot + 2.5, f"{tot:.1f}%", ha="center", fontweight="bold", color=RED, fontsize=10)
    axC.set_xticks(xc); axC.set_xticklabels(diets, fontweight="bold")
    axC.set_ylim(0, 146); axC.set_ylabel("Sum of Just 3 Nutrients (% of Weight)")
    axC.set_title("C. 'Evaluation of various diets... yellow mealworm' (Sci. Rep. 2025)\nBody Weight Sums to 129.9% + Constant 12.45% Fat SE (p = 3×10⁻⁴³)", fontsize=9.6, color=RED, loc="left")
    axC.legend(loc="upper right", fontsize=7.8, frameon=True)
    axC.spines[["top", "right"]].set_visible(False)

    # Panel D: V2W1-234 (Toxics 2022) Exact Integer Percentages of 13.000 (p = 2e-32)
    axD = fig.add_subplot(gs[1, 1])
    trts = ["Ctrl", "I", "F", "H", "IF", "IH", "FH", "IHF"]
    # Exact published Table S4 GST(h) means & SDs expressed as exact % of 13.000
    pct_means = [100, 93, 95, 105, 111, 104, 96, 102]
    pct_sds   = [12, 11, 25, 16, 9, 14, 18, 13]
    xd = np.arange(len(trts))
    axD.errorbar(xd, [m * 0.13 for m in pct_means], yerr=[s * 0.13 for s in pct_sds], fmt="o", color=RED, ecolor=INK, elinewidth=1.4, capsize=4, markersize=7)
    for i, (pm, ps) in enumerate(zip(pct_means, pct_sds)):
        axD.text(i, pm * 0.13 + ps * 0.13 + 0.22, f"{pm}±{ps}%", ha="center", fontsize=7.8, fontweight="bold", color=RED)
    axD.axhline(13.0, color=BLUE, ls=":", lw=1.2, label="Baseline = 13.000 exactly")
    axD.set_xticks(xd); axD.set_xticklabels(trts, fontweight="bold")
    axD.set_ylim(8.0, 18.2); axD.set_ylabel("Published Head GST Activity (Table S4)")
    axD.set_title("D. 'Toxicity of Pesticides... Winter Honey Bees' (Toxics 2022, 83 cit)\nAll 16 Means & SDs = Exact Integer % of 13.000 (p ≈ 2×10⁻³²)", fontsize=9.6, color=RED, loc="left")
    axD.text(0.5, 0.05, "Plus Table S5 conceals collapse to n = 1 bee (SD = 0.000 across all 10 enzymes) behind false 'n = 7' claim",
             transform=axD.transAxes, ha="center", va="bottom", fontsize=8.1, color=INK,
             bbox=dict(boxstyle="round,pad=0.28", facecolor="#f8fafc", edgecolor=INK, lw=0.7))
    axD.spines[["top", "right"]].set_visible(False)

    fig.savefig(ART_DIR / "v2w1_fig2_l3_spotlights.png", dpi=220)
    plt.close(fig)


def build_fig3_l2_spotlights() -> None:
    fig = plt.figure(figsize=(16.0, 8.8), dpi=220)
    gs = fig.add_gridspec(2, 2, hspace=0.45, wspace=0.30, top=0.86, bottom=0.09, left=0.08, right=0.96)
    fig.suptitle(
        "v2 Wave 1 Flagship Level 2 Serious Errors (Error ≠ Fraud): Reproducible Math, Unit & Software Bugs",
        fontsize=14.6, fontweight="bold", color=INK, y=0.955,
    )
    fig.text(
        0.5, 0.912,
        "Zero signs of data fabrication — each case is a transparent formula flip, unit conversion slip, or software coding bug that materially alters published conclusions",
        ha="center", fontsize=10, color=SLATE,
    )

    # Panel A: Insects 2021 (138 cit) 41.3x Fried Index Inversion
    axA = fig.add_subplot(gs[0, 0])
    vals_a = [0.56, 0.0136]
    bars_a = axA.bar([0, 1], vals_a, color=[BLUE, INK], width=0.45)
    axA.text(0, 0.58, "0.56\n(Printed: Swapped S/W)", ha="center", va="bottom", fontweight="bold", color=BLUE, fontsize=9.5)
    axA.text(1, 0.04, "0.014\n(True Formula W/S)", ha="center", va="bottom", fontweight="bold", color=INK, fontsize=9.5)
    axA.set_xticks([0, 1]); axA.set_xticklabels(["Published Index\n(Used 6.43 instead of 1/6.43)", "True Fried Index\n(Using Equation 2 as Printed)"], fontweight="bold")
    axA.set_ylim(0, 0.72); axA.set_ylabel("Fried Mating Competitiveness Index")
    axA.set_title("A. 'Sterile Insect Technique... Aedes aegypti in Cuba' (Insects 2021, 138 cit)\n41.3× Inflation From Flipping One Fraction in Equation 2", loc="left", fontsize=9.8, color=BLUE)
    axA.spines[["top", "right"]].set_visible(False)

    # Panel B: PNAS 2020 (198 cit) 1,000x Antioxidant Rescue Unit Mismatch (Log Scale)
    axB = fig.add_subplot(gs[0, 1])
    concs = [462.4, 0.4624, 15.65]
    lbls_b = ["Fig. 3A Printed\n(75 µg/mL = Active)", "Figs. 6A & 7E Printed\n(75 µg/L = 1,000× Lower!)", "Imidacloprid Poison\nDose (4 ppm)"]
    cols_b = [BLUE, RED, INK]
    axB.bar([0, 1, 2], concs, color=cols_b, width=0.48)
    axB.set_yscale("log"); axB.set_ylim(0.1, 1500)
    for i, v in enumerate(concs):
        axB.text(i, v * 1.25, f"{v:.2f} µM", ha="center", fontweight="bold", color=cols_b[i], fontsize=9.5)
    axB.set_xticks([0, 1, 2]); axB.set_xticklabels(lbls_b, fontweight="bold", fontsize=8.8)
    axB.set_ylabel("Molar Concentration (µM, Log Scale)")
    axB.set_title("B. 'Low doses of... imidacloprid... Drosophila' (PNAS 2020, 198 cit)\n1,000× Rescue Dose Discrepancy + Inverted Lipid Extraction Layers", loc="left", fontsize=9.8, color=BLUE)
    axB.spines[["top", "right"]].set_visible(False)

    # Panel C: Nature Plants 2020 (141 cit) Parts Exceed Whole by 72x to 555x
    axC = fig.add_subplot(gs[1, 0])
    # Nitrate-N (part) vs Total Nitrogen (whole) & Labile Carbon (part) vs Total Carbon (whole) in Supplemental Table 3
    x_c = np.arange(2); w = 0.32
    whole_vals = [0.19, 1.85]   # Max printed Total N & Total C (mislabeled ppm instead of %!)
    part_vals  = [99.95, 530.83] # Max printed Nitrate-N & Labile Carbon (ppm)
    axC.bar(x_c - w/2, whole_vals, width=w, color=INK, label="Printed 'Total' Pool (Mislabeled ppm instead of %!)")
    axC.bar(x_c + w/2, part_vals, width=w, color=BLUE, label="Printed Sub-Component (ppm — Exceeds Whole!)")
    axC.set_yscale("log"); axC.set_ylim(0.05, 1800)
    for i in range(2):
        axC.text(x_c[i] - w/2, whole_vals[i] * 1.3, f"{whole_vals[i]} ppm", ha="center", fontweight="bold", color=INK, fontsize=8.8)
        axC.text(x_c[i] + w/2, part_vals[i] * 1.2, f"{part_vals[i]} ppm", ha="center", fontweight="bold", color=BLUE, fontsize=8.8)
    axC.set_xticks(x_c); axC.set_xticklabels(["Soil Nitrogen\n(Part > Whole by 526×!)", "Soil Carbon\n(Part > Whole by 287×!)"], fontweight="bold")
    axC.set_ylabel("Printed Concentration (ppm, Log Scale)")
    axC.set_title("C. 'Organic management promotes natural pest control...' (Nat. Plants 2020)\n10,000× Soil Unit Error Makes Parts Exceed Wholes Across All 8 Columns", loc="left", fontsize=9.6, color=BLUE)
    axC.legend(loc="upper left", fontsize=8.0, frameon=True)
    axC.spines[["top", "right"]].set_visible(False)

    # Panel D: Food Science & Nutrition 2020 (139 cit) R Reported as R² (Overstating Explained Variance 2.6x)
    axD = fig.add_subplot(gs[1, 1])
    lbls_d = ["Claimed in Paper\n(Printed Multiple R as % Variance)", "Actual Variance Explained\n(True R² = R × R)"]
    vals_d = [40.0, 15.25]
    axD.bar([0, 1], vals_d, color=[BLUE, INK], width=0.45)
    axD.text(0, 41.5, "40.0%\n(Actually R = 0.391!)", ha="center", fontweight="bold", color=BLUE, fontsize=9.6)
    axD.text(1, 16.8, "15.3%\n(True R² = 0.391²)", ha="center", fontweight="bold", color=INK, fontsize=9.6)
    axD.set_xticks([0, 1]); axD.set_xticklabels(lbls_d, fontweight="bold")
    axD.set_ylim(0, 56); axD.set_ylabel("Variance Explained (%)")
    axD.set_title("D. 'Consumer acceptance... Dutch & German students' (Food Sci. Nutr. 2020)\nAll 8 ANOVAs Run Backwards in SPSS + R Misreported as R² (2.6× Overstatement)", loc="left", fontsize=9.4, color=BLUE)
    axD.text(0.98, 0.94, "Re-running all 8 ANOVAs backwards in SPSS\nreproduces 100% of printed F(4, 217) to 3 decimals!",
             transform=axD.transAxes, ha="right", va="top", fontsize=8.1, color=INK,
             bbox=dict(boxstyle="round,pad=0.3", facecolor="#eff6ff", edgecolor=BLUE, lw=0.8))
    axD.spines[["top", "right"]].set_visible(False)

    fig.savefig(ART_DIR / "v2w1_fig3_l2_serious_spotlights.png", dpi=220)
    plt.close(fig)


def main() -> None:
    build_fig1_landscape()
    print("Saved v2w1_fig1_editorial_landscape.png")
    build_fig2_l3_spotlights()
    print("Saved v2w1_fig2_l3_spotlights.png")
    build_fig3_l2_spotlights()
    print("Saved v2w1_fig3_l2_serious_spotlights.png")


if __name__ == "__main__":
    main()
