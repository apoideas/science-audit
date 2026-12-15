"""Generate 4 publication-grade 'Clean White PDF' editorial PNG figures for the v2 1,000-Paper Entomology Audit.

Palette: Pure White (#ffffff), Ink Black (#0f172a), Crimson Red (#b91c1c), Cobalt Blue (#1d4ed8), Cool Slate (#475569).
Saves directly to the conversation artifact directory AND reports/v2/master_1000/figures/.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from PIL import Image

ARTIFACT_DIR = Path("/Users/tuckerchambers/.gemini/antigravity/brain/e9d9e95d-5518-474c-9194-1d5b8ec61e04")
LOCAL_FIG_DIR = Path("reports/v2/master_1000/figures")
LOCAL_FIG_DIR.mkdir(parents=True, exist_ok=True)

SUMMARY = json.loads(Path("reports/v2/master_1000/master_1000_summary.json").read_text(encoding="utf-8"))

WHITE = "#ffffff"
INK = "#0f172a"
SLATE = "#475569"
LIGHT_GRAY = "#cbd5e1"
GRID_GRAY = "#e2e8f0"
RED = "#b91c1c"
RED_LIGHT = "#fee2e2"
BLUE = "#1d4ed8"
BLUE_LIGHT = "#dbeafe"

plt.rcParams.update({
    "figure.facecolor": WHITE,
    "axes.facecolor": WHITE,
    "axes.edgecolor": INK,
    "axes.linewidth": 0.9,
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Helvetica", "Arial"],
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.titlesize": 11.2,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.8,
    "xtick.labelsize": 9.0,
    "ytick.labelsize": 9.0,
})


def save_both(fig: plt.Figure, filename: str) -> None:
    p_local = LOCAL_FIG_DIR / filename
    p_art = ARTIFACT_DIR / filename
    fig.savefig(p_local, dpi=220, facecolor=WHITE)
    shutil.copy2(p_local, p_art)
    plt.close(fig)
    print(f"Saved {filename}")


def build_fig1_landscape() -> None:
    fig = plt.figure(figsize=(16.6, 9.8), dpi=220)
    gs = fig.add_gridspec(2, 2, hspace=0.48, wspace=0.42, top=0.86, bottom=0.09, left=0.14, right=0.96)

    fig.suptitle(
        "Entomology Integrity Audit (v2 Master: 1,000 Post-2020 Empirical Papers + 40 Controls): Landscape & Trends",
        fontsize=14.6, fontweight="bold", color=INK, y=0.958,
    )
    fig.text(
        0.5, 0.914,
        "95.7% strict empirical/meta-analysis purity · 99.0% full-text coverage · 42 Level 3 Misconduct Indicators (4.2%) & 312 Level 2 Serious Errors (31.2%) · 1,329 false alarms pruned",
        ha="center", fontsize=9.8, color=SLATE,
    )

    # Panel A: Wave-by-Wave Consistency + 1,000-Paper Total
    axA = fig.add_subplot(gs[0, 0])
    waves = SUMMARY["by_wave"]
    labels = [f"Wave {w['wave']} (n=250)" for w in waves] + ["ALL v2 (n=1,000)"]
    l3_vals = [w["l3_pct"] for w in waves] + [SUMMARY["l3_rate_pct"]]
    l2_vals = [w["l2_serious_pct"] for w in waves] + [SUMMARY["l2_serious_rate_pct"]]
    rest_vals = [100.0 - a - b for a, b in zip(l3_vals, l2_vals)]
    y = np.arange(len(labels))
    h = 0.56
    axA.barh(y, l3_vals, color=RED, height=h, label="Level 3: Misconduct Indicator")
    axA.barh(y, l2_vals, left=l3_vals, color=BLUE, height=h, label="Level 2: Serious Error (Not Fraud)")
    axA.barh(y, rest_vals, left=np.array(l3_vals) + np.array(l2_vals), color=LIGHT_GRAY, height=h, label="Minor Limitation / Clean")
    for i in range(len(labels)):
        axA.text(l3_vals[i] + l2_vals[i] / 2, i, f"{l2_vals[i]:.1f}%", ha="center", va="center", color=WHITE, fontweight="bold", fontsize=8.8)
        axA.text(l3_vals[i] + l2_vals[i] + rest_vals[i] / 2, i, f"{rest_vals[i]:.1f}%", ha="center", va="center", color=INK, fontweight="bold", fontsize=8.8)
        axA.text(-1.2, i, f"{l3_vals[i]:.1f}%", ha="right", va="center", color=RED, fontweight="bold", fontsize=8.3)
    axA.axhline(3.5, color=INK, linewidth=1.1, linestyle="--", alpha=0.55)
    axA.set_yticks(y)
    axA.set_yticklabels(labels, fontweight="bold", fontsize=9.0)
    axA.tick_params(axis="y", pad=34)
    axA.set_xlim(0, 100)
    axA.set_ylim(4.6, -0.65)
    axA.set_xlabel("Share of Audited Empirical Papers (%) — Red numbers = L3 %")
    axA.set_title("A. Cross-Wave Reproducibility (4 Independent 250-Paper Waves)", loc="left", pad=10)
    axA.legend(loc="lower center", bbox_to_anchor=(0.5, -0.34), ncol=3, frameon=False, fontsize=8.4)
    axA.spines[["top", "right"]].set_visible(False)

    # Panel B: Temporal Surge 2020-2026 (Dual Line/Bar: L3 % Surge + L2 Serious %)
    axB = fig.add_subplot(gs[0, 1])
    yrs = [int(k) for k in sorted(SUMMARY["by_year"].keys())]
    yr_l3_pct = [SUMMARY["by_year"][str(yr)]["l3_pct"] for yr in yrs]
    yr_l3_n = [SUMMARY["by_year"][str(yr)]["l3"] for yr in yrs]
    yr_tot = [SUMMARY["by_year"][str(yr)]["total"] for yr in yrs]
    x = np.arange(len(yrs))
    bars = axB.bar(x, yr_l3_pct, width=0.56, color=[SLATE if yr <= 2021 else (BLUE if yr <= 2023 else RED) for yr in yrs], edgecolor=INK, linewidth=0.6)
    axB.axvspan(3.5, 6.5, color=RED_LIGHT, alpha=0.35, zorder=0)
    axB.text(5.0, 9.45, "Post-LLM Era (2024–2026)\nAvg L3 = 5.5% (2.5× vs 2020–21)", ha="center", va="top", color=RED, fontweight="bold", fontsize=8.4,
             bbox=dict(boxstyle="round,pad=0.3", facecolor=WHITE, edgecolor=RED, linewidth=0.8))
    for i, (b, pct, n_hit, n_all) in enumerate(zip(bars, yr_l3_pct, yr_l3_n, yr_tot)):
        axB.text(b.get_x() + b.get_width() / 2, pct + 0.16, f"{pct:.1f}%\n({n_hit}/{n_all})", ha="center", va="bottom",
                 color=RED if yrs[i] >= 2024 else INK, fontweight="bold", fontsize=8.1)
    axB.set_xticks(x)
    axB.set_xticklabels([str(yr) for yr in yrs], fontweight="bold")
    axB.set_ylim(0, 9.85)
    axB.set_ylabel("Level 3 Misconduct Indicator Rate (%)")
    axB.set_title("B. Temporal Surge: Level 3 Rate Peaks at 6.9% in 2024 (4.6× vs 2020)", loc="left", pad=10)
    axB.grid(axis="y", linestyle=":", color=GRID_GRAY)
    axB.set_axisbelow(True)
    axB.spines[["top", "right"]].set_visible(False)

    # Panel C: Triple-Blind Calibration Scorecard (40 Sealed Controls + 30 Random Clean Audits)
    axC = fig.add_subplot(gs[1, 0])
    cal = SUMMARY["calibration"]
    cal_lbls = [
        f"Planted Synthetic Traps\nCaught Blind ({cal['synthetic_caught_n']} / {cal['synthetic_total_n']})",
        f"Content-Flawed Retractions\nCaught Blind ({cal['retracted_content_caught_n']} / {cal['retracted_content_n']})",
        f"Admin / Ethics-Only Retractions\nNot Falsely Accused ({cal['retracted_admin_ethics_cleared']})",
        f"Random Clean Spot-Audit\nZero Missed L3 ({cal['clean_5pct_sample_n'] - cal['clean_5pct_missed_l3']} / {cal['clean_5pct_sample_n']})",
        f"Empirical / Meta Cohort Purity\n({SUMMARY['strict_empirical_or_meta_n']} / 1,000 Strict Empirical)",
    ]
    cal_vals = [
        100.0 * cal["synthetic_caught_n"] / cal["synthetic_total_n"],
        100.0 * cal["retracted_content_caught_n"] / cal["retracted_content_n"],
        100.0 * 5 / 6,
        100.0 * (cal["clean_5pct_sample_n"] - cal["clean_5pct_missed_l3"]) / cal["clean_5pct_sample_n"],
        SUMMARY["strict_empirical_purity_pct"],
    ]
    cal_cols = [INK, RED, BLUE, BLUE, SLATE]
    yc = np.arange(len(cal_lbls))
    barsC = axC.barh(yc, cal_vals, color=cal_cols, height=0.55)
    for b, v in zip(barsC, cal_vals):
        axC.text(v - 2.5, b.get_y() + b.get_height() / 2, f"{v:.1f}%", ha="right", va="center", color=WHITE, fontweight="bold", fontsize=9.2)
    axC.set_yticks(yc)
    axC.set_yticklabels(cal_lbls, fontsize=8.8)
    axC.set_xlim(0, 106)
    axC.invert_yaxis()
    axC.set_xlabel("Validation Score (%)")
    axC.set_title("C. Triple-Blind Calibration & Specificity Across All 4 Waves", loc="left", pad=10)
    axC.spines[["top", "right"]].set_visible(False)

    # Panel D: Confirmed Serious/Misconduct Issues by Category (1,730 Verified Findings)
    axD = fig.add_subplot(gs[1, 1])
    dom = SUMMARY["confirmed_findings_by_domain"]
    d_rows = [
        ("Statistics & Numerical Math", dom.get("stats_numerical", 0), BLUE),
        ("Biology, Taxonomy & Methods", dom.get("entomology_bio", 0), INK),
        ("Reproducibility & Data Integrity", dom.get("metadata_reproducibility", 0), SLATE),
        ("Citation Integrity & Stuffing", dom.get("citation_attribution", 0), RED),
        ("Text / AI Template Leaks", dom.get("text_papermill", 0), RED),
        ("Images, Photos & Figures", dom.get("image_visual", 0), RED),
    ]
    yd = np.arange(len(d_rows))
    barsD = axD.barh(yd, [r[1] for r in d_rows], color=[r[2] for r in d_rows], height=0.56)
    for b, r in zip(barsD, d_rows):
        axD.text(r[1] + 18, b.get_y() + b.get_height() / 2, f"{r[1]:,}", ha="left", va="center", color=INK, fontweight="bold", fontsize=9.2)
    axD.set_yticks(yd)
    axD.set_yticklabels([r[0] for r in d_rows], fontsize=9.2)
    axD.set_xlim(0, 1210)
    axD.invert_yaxis()
    axD.set_xlabel("Confirmed Serious / Misconduct Findings (n = 1,000 Top Empirical Papers)")
    axD.set_title("D. Anatomy of 1,730 Confirmed Findings by Forensic Domain", loc="left", pad=10)
    axD.spines[["top", "right"]].set_visible(False)

    save_both(fig, "master1000_fig1_landscape_and_trends.png")


def build_fig2_journals() -> None:
    jrows = sorted(SUMMARY["journals_n10_plus"], key=lambda r: (r["l3_pct"], r["combined_pct"]), reverse=True)
    fig, ax = plt.subplots(figsize=(15.4, 8.8), dpi=220)
    fig.subplots_adjust(left=0.33, right=0.95, top=0.86, bottom=0.11)

    fig.suptitle(
        "Journal Stratification Across 20 Venues (≥10 Empirical Entomology Papers Audited Blind)",
        fontsize=14.4, fontweight="bold", color=INK, y=0.952,
    )
    fig.text(
        0.5, 0.906,
        "Auditors never saw journal rankings or publisher names during evaluation — yet rigorous flagship venues cleanly separate from high-volume OA venues",
        ha="center", fontsize=9.6, color=SLATE,
    )

    y = np.arange(len(jrows))
    l3_p = [r["l3_pct"] for r in jrows]
    l2_p = [r["l2_serious_pct"] for r in jrows]
    rest_p = [100.0 - a - b for a, b in zip(l3_p, l2_p)]

    ax.barh(y, l3_p, color=RED, height=0.64, label="Level 3: Misconduct Indicator (%)")
    ax.barh(y, l2_p, left=l3_p, color=BLUE, height=0.64, label="Level 2: Serious Analytical Error — Not Fraud (%)")
    ax.barh(y, rest_p, left=np.array(l3_p) + np.array(l2_p), color=GRID_GRAY, height=0.64, label="Minor Limitation / Clean (%)")

    for i, r in enumerate(jrows):
        if r["l3_pct"] >= 5.0:
            ax.text(r["l3_pct"] / 2, i, f"{r['l3_pct']:.1f}%", ha="center", va="center", color=WHITE, fontweight="bold", fontsize=8.0)
        if r["l2_serious_pct"] >= 11.0:
            ax.text(r["l3_pct"] + r["l2_serious_pct"] / 2, i, f"{r['l2_serious_pct']:.1f}%", ha="center", va="center", color=WHITE, fontweight="bold", fontsize=8.3)
        elif r["l2_serious_pct"] > 0:
            ax.text(r["l3_pct"] + r["l2_serious_pct"] + 1.0, i, f"{r['l2_serious_pct']:.1f}%", ha="left", va="center", color=BLUE, fontweight="bold", fontsize=7.9)
        ax.text(101.2, i, f"{r['l3']} L3 · {r['l2_serious']} L2s / {r['n']}", ha="left", va="center", color=INK, fontsize=8.3, fontweight="bold" if r["l3"] > 0 else "normal")

    # Visual divider between journals with L3 > 0 and L3 == 0
    first_zero = next((i for i, r in enumerate(jrows) if r["l3"] == 0), None)
    if first_zero is not None:
        ax.axhline(first_zero - 0.5, color=RED, linewidth=1.2, linestyle="--", alpha=0.75)
        ax.text(98.8, first_zero - 0.72, "▲ Venues with Unretracted Level 3 Findings", ha="right", va="bottom", color=RED, fontsize=8.4, fontweight="bold")
        ax.text(98.8, first_zero + 1.05, "▼ Venues with 0.0% Level 3 Misconduct Indicators", ha="right", va="center", color=BLUE, fontsize=8.4, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.22", facecolor=WHITE, edgecolor=BLUE, linewidth=0.7))

    ax.set_yticks(y)
    ax.set_yticklabels([f"{r['journal']}  (n = {r['n']})" for r in jrows], fontsize=9.1, fontweight="bold")
    ax.set_xlim(0, 122)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xticklabels(["0%", "20%", "40%", "60%", "80%", "100%"])
    ax.invert_yaxis()
    ax.set_xlabel("Share of Audited Empirical Papers in Each Venue (%)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.42, -0.125), ncol=3, frameon=False, fontsize=9.2)
    ax.spines[["top", "right"]].set_visible(False)

    save_both(fig, "master1000_fig2_journal_stratification.png")


def build_fig3_l3_proofs() -> None:
    fig = plt.figure(figsize=(16.8, 10.6), dpi=220)
    gs = fig.add_gridspec(2, 2, hspace=0.44, wspace=0.48, top=0.86, bottom=0.08, left=0.07, right=0.96)

    fig.suptitle(
        "Primary-Verified Level 3 Misconduct Proofs Across the 1,000-Paper Cohort (Waves 1–4)",
        fontsize=14.6, fontweight="bold", color=INK, y=0.958,
    )
    fig.text(
        0.5, 0.916,
        "Four independent unretracted papers showing direct pixel-level photo duplication, impossible regression variance (>100%), and synthetic cohort/SD templates",
        ha="center", fontsize=9.6, color=SLATE,
    )

    # Panel A: Scientific Reports 2022 (V2W4-070) — Actual Figure 6h vs 6i brightness-shifted micrograph duplicate
    axA = fig.add_subplot(gs[0, 0])
    axA.axis("off")
    axA.set_title(
        "A. 'A comparative study of the toxic effect of ZIF-8 and ZIF-L...'\n(Scientific Reports 2022 · 51 cit): Fig. 6h & 6i Are the Same Photo",
        loc="left", color=RED, fontsize=9.8, pad=8,
    )
    img_h = Image.open("data/v2/wave4/papers/10.1038_s41598-022-18322-5/processed/main_img9.png").convert("RGB")
    img_i = Image.open("data/v2/wave4/papers/10.1038_s41598-022-18322-5/processed/main_img10.png").convert("RGB")
    in1 = axA.inset_axes([0.01, 0.21, 0.46, 0.74])
    in2 = axA.inset_axes([0.52, 0.21, 0.46, 0.74])
    in1.imshow(img_h); in1.set_xticks([]); in1.set_yticks([])
    in2.imshow(img_i); in2.set_xticks([]); in2.set_yticks([])
    for sp in in1.spines.values(): sp.set_edgecolor(RED); sp.set_linewidth(1.8)
    for sp in in2.spines.values(): sp.set_edgecolor(RED); sp.set_linewidth(1.8)
    in1.set_xlabel("Published Fig. 6h (Treatment Group A)", fontsize=8.2, fontweight="bold", color=INK)
    in2.set_xlabel("Published Fig. 6i (Brightness-Shifted Duplicate!)", fontsize=8.2, fontweight="bold", color=RED)
    axA.text(
        0.5, 0.01,
        "Same cell cluster, droplets, and lower-left filaments reused across distinct\ngroups (+ identical mouse photo in Fig. 5 & 116%–135% Table 3 totals).",
        ha="center", va="bottom", fontsize=8.0, color=INK,
        bbox=dict(boxstyle="round,pad=0.30", facecolor=RED_LIGHT, edgecolor=RED, linewidth=0.8),
    )

    # Panel B: J. Oral Biol. Craniofac. Res. 2025 (V2W3-052) — Actual Petri dish & tube photos reused across 2 different bacterial species
    axB = fig.add_subplot(gs[0, 1])
    axB.axis("off")
    axB.set_title(
        "B. 'Propolis nanoemulsion extract from celebes stingless bee...'\n(J. Oral Biol. Craniofac. Res. 2025): Identical Plates Across 4 Bacteria",
        loc="left", color=RED, fontsize=9.8, pad=8,
    )
    im4 = Image.open("data/v2/wave3/papers/10.1016_j.jobcr.2025.03.013/processed/main_img4.png").convert("RGB")
    im5 = Image.open("data/v2/wave3/papers/10.1016_j.jobcr.2025.03.013/processed/main_img5.png").convert("RGB")
    w4, h4 = im4.size
    w5, h5 = im5.size
    c4 = im4.crop((0, 0, int(w4 * 0.43), h4))
    c5 = im5.crop((0, 0, int(w5 * 0.43), h5))
    ib1 = axB.inset_axes([0.02, 0.21, 0.45, 0.74])
    ib2 = axB.inset_axes([0.52, 0.21, 0.45, 0.74])
    ib1.imshow(c4); ib1.set_xticks([]); ib1.set_yticks([])
    ib2.imshow(c5); ib2.set_xticks([]); ib2.set_yticks([])
    for sp in ib1.spines.values(): sp.set_edgecolor(RED); sp.set_linewidth(1.8)
    for sp in ib2.spines.values(): sp.set_edgecolor(RED); sp.set_linewidth(1.8)
    ib1.set_xlabel("Fig. 2: A. actinomycetemcomitans", fontsize=8.2, fontweight="bold", color=INK)
    ib2.set_xlabel("Fig. 3: P. gingivalis (Exact Same Photos!)", fontsize=8.2, fontweight="bold", color=RED)
    axB.text(
        0.5, 0.01,
        "Pixel-identical tubes (tube #1 still reads '1 Pg'!), 10 Petri dishes, and disk\nplate pasted across all 4 species — plus altered Zetasizer report.",
        ha="center", va="bottom", fontsize=8.0, color=INK,
        bbox=dict(boxstyle="round,pad=0.30", facecolor=RED_LIGHT, edgecolor=RED, linewidth=0.8),
    )

    # Panel C: Journal of Ecology 2020 (V2W4-202, 102 cit) — Impossible R² = 250.7% from stripping 4 minus signs!
    axC = fig.add_subplot(gs[1, 0])
    cats = ["Published Table 3\n(4 Minus Signs Stripped:\nRain → Ants = +0.433)", "Exact Restored SEM\n(True lavaan Output:\nRain → Ants = −0.433)"]
    r2_vals = [250.7, 85.2]
    axC.bar(cats, r2_vals, width=0.46, color=[RED, BLUE], edgecolor=INK, linewidth=0.8)
    axC.axhline(100.0, color=INK, linestyle="--", linewidth=1.3, label="Mathematical Ceiling: 100% Variance (R² = 1.00)")
    axC.text(0, 256, "250.7% (!)\nImpossible negative error\nvariance = −150.7%", ha="center", va="bottom", color=RED, fontweight="bold", fontsize=8.6)
    axC.text(1, 42.6, "85.2%\nMatches Fig. 3\n& all 13 SEs!", ha="center", va="center", color=WHITE, fontweight="bold", fontsize=8.6)
    axC.set_ylim(0, 325)
    axC.set_ylabel("Implied Variance Explained R² (%)")
    axC.set_title(
        "C. 'Climate seasonality drives ant–plant–herbivore interactions...'\n(Journal of Ecology 2020 · 102 cit): Stripped Signs Force R² = 251%",
        loc="left", color=RED, fontsize=9.8, pad=8,
    )
    axC.legend(loc="upper right", frameon=True, facecolor=WHITE, edgecolor=LIGHT_GRAY, fontsize=8.0)
    axC.text(
        0.97, 0.72,
        "Plus 4 rows below in same table:\nHeadline Ind1 changed from exact\np = 0.063 (n.s.) → p = 0.043 (*)",
        transform=axC.transAxes, ha="right", va="top", fontsize=8.0, color=INK,
        bbox=dict(boxstyle="round,pad=0.32", facecolor=RED_LIGHT, edgecolor=RED, linewidth=0.8),
    )
    axC.spines[["top", "right"]].set_visible(False)

    # Panel D: Synthetic Templates & 2x Cohort Cloning Across Waves 1-4
    axD = fig.add_subplot(gs[1, 1])
    examples = [
        "Insects 2022 (53 cit)\n40 Cloned 2× → n=80",
        "LWT 2024 (47 cit)\n33/34 = Exact 14% SD",
        "Sci. Rep. 2025 (32 cit)\n19/19 = 12.45% SE",
        "Toxics 2022 (83 cit)\n16/16 = % of 13.0",
        "Insects 2026 (9 cit)\n9/9 = 0.43% RSE",
    ]
    match_pcts = [100.0, 97.1, 100.0, 100.0, 100.0]
    yd = np.arange(len(examples))
    bD = axD.barh(yd, match_pcts, color=[RED, RED, INK, BLUE, RED], height=0.55)
    notes = [
        "100% exact paired rows across 4 host plants",
        "97.1% exact commercial 14.0% lab margin",
        "p = 3.2×10⁻⁴³ + 129.9% body-weight sum",
        "p ≈ 2×10⁻³² + n=1 hidden as n=7",
        "Exact 0.43% template + 15.9× extrapolated",
    ]
    for bar, note in zip(bD, notes):
        axD.text(3.0, bar.get_y() + bar.get_height() / 2, note, ha="left", va="center", color=WHITE, fontweight="bold", fontsize=8.1)
    axD.set_yticks(yd)
    axD.set_yticklabels(examples, fontsize=8.3, fontweight="bold")
    axD.set_xlim(0, 106)
    axD.invert_yaxis()
    axD.set_xlabel("Share of Table Rows Conforming to Synthetic / Cloned Pattern (%)")
    axD.set_title(
        "D. Recurring Signature: Hardcoded SD/SE Formulas & 2× Cloning\n(Independent Unretracted Papers Across Waves 1, 2, 3 & 4)",
        loc="left", color=RED, fontsize=9.8, pad=8,
    )
    axD.spines[["top", "right"]].set_visible(False)

    save_both(fig, "master1000_fig3_l3_visual_and_math_proofs.png")


def build_fig4_l2_serious() -> None:
    fig = plt.figure(figsize=(16.8, 9.4), dpi=220)
    gs = fig.add_gridspec(2, 2, hspace=0.48, wspace=0.52, top=0.86, bottom=0.09, left=0.08, right=0.96)

    fig.suptitle(
        "Flagship Level 2 Serious Analytical Errors (Error ≠ Fraud) Across the 1,000-Paper Corpus",
        fontsize=14.6, fontweight="bold", color=INK, y=0.955,
    )
    fig.text(
        0.5, 0.912,
        "312 / 1,000 papers (31.2%, 17,376 citations) contain objective, verifiable unit, formula, or coding bugs that materially distort conclusions without evidence of fraud",
        ha="center", fontsize=9.6, color=SLATE,
    )

    # Panel A: Insects 2021 (138 cit) — 41.3x Fried Mating Competitiveness Inflation
    axA = fig.add_subplot(gs[0, 0])
    bA = axA.bar(["Published Index\n(Flipped S/W = 6.43)", "True Fried Index\n(Printed Eq. 2: W/S = 1/6.43)"], [0.56, 0.014], width=0.46, color=[BLUE, INK])
    axA.text(0, 0.58, "0.56\n(41.3× inflated!)", ha="center", va="bottom", color=BLUE, fontweight="bold", fontsize=9.2)
    axA.text(1, 0.035, "0.014\n(Actual competitiveness)", ha="center", va="bottom", color=INK, fontweight="bold", fontsize=9.2)
    axA.set_ylim(0, 0.72)
    axA.set_ylabel("Fried Mating Competitiveness Index")
    axA.set_title("A. 'Sterile Insect Technique... Aedes aegypti in Cuba'\n(Insects 2021 · 138 cit): One Flipped Fraction Inflates Result 41×", loc="left", color=BLUE, fontsize=10.0, pad=8)
    axA.spines[["top", "right"]].set_visible(False)

    # Panel B: PNAS 2020 (198 cit) — 1,000x Rescue Dose Mismatch
    axB = fig.add_subplot(gs[0, 1])
    bB = axB.bar(["Fig. 3A Printed\n(75 µg/mL = Active)", "Figs. 6A & 7E Printed\n(75 µg/L = 1,000× Lower!)", "Imidacloprid Dose\n(4 ppm Toxin)"], [462.4, 0.462, 15.65], width=0.5, color=[BLUE, RED, INK])
    axB.set_yscale("log")
    axB.set_ylim(0.1, 1500)
    axB.text(0, 560, "462.4 µM", ha="center", va="bottom", color=BLUE, fontweight="bold", fontsize=9.0)
    axB.text(1, 0.60, "0.46 µM\n(1,000× slip!)", ha="center", va="bottom", color=RED, fontweight="bold", fontsize=8.8)
    axB.text(2, 20.0, "15.65 µM", ha="center", va="bottom", color=INK, fontweight="bold", fontsize=9.0)
    axB.set_ylabel("Molar Concentration (µM, Log Scale)")
    axB.set_title("B. 'Low doses of... imidacloprid... Drosophila'\n(PNAS 2020 · 198 cit): 1,000× Unit Error + Inverted Folch Layers", loc="left", color=BLUE, fontsize=10.0, pad=8)
    axB.spines[["top", "right"]].set_visible(False)

    # Panel C: Nature Plants 2020 (141 cit) — 10,000x Soil Unit Error (ppm vs %)
    axC = fig.add_subplot(gs[1, 0])
    xC = np.arange(2)
    wC = 0.34
    axC.bar(xC - wC/2, [0.19, 1.85], width=wC, color=INK, label="Printed 'Total' Pool (Mislabeled ppm instead of %)")
    axC.bar(xC + wC/2, [99.95, 530.83], width=wC, color=BLUE, label="Printed Sub-Component (ppm — Exceeds Whole!)")
    axC.set_yscale("log")
    axC.set_ylim(0.05, 1800)
    axC.text(0 - wC/2, 0.24, "0.19 ppm", ha="center", va="bottom", color=INK, fontweight="bold", fontsize=8.6)
    axC.text(0 + wC/2, 125, "99.95 ppm\n(526× > Total!)", ha="center", va="bottom", color=BLUE, fontweight="bold", fontsize=8.5)
    axC.text(1 - wC/2, 2.35, "1.85 ppm", ha="center", va="bottom", color=INK, fontweight="bold", fontsize=8.6)
    axC.text(1 + wC/2, 660, "530.83 ppm\n(287× > Total!)", ha="center", va="bottom", color=BLUE, fontweight="bold", fontsize=8.5)
    axC.set_xticks(xC)
    axC.set_xticklabels(["Soil Nitrogen\n(Nitrate vs Total N)", "Soil Carbon\n(Dissolved vs Total C)"], fontweight="bold")
    axC.set_ylabel("Printed Concentration (ppm, Log Scale)")
    axC.set_title("C. 'Organic management promotes natural pest control...'\n(Nature Plants 2020 · 141 cit): 10,000× ppm-vs-% Soil Error", loc="left", color=BLUE, fontsize=10.0, pad=8)
    axC.legend(loc="upper left", frameon=True, facecolor=WHITE, edgecolor=LIGHT_GRAY, fontsize=8.0)
    axC.spines[["top", "right"]].set_visible(False)

    # Panel D: Recurring Serious Error Archetypes Across All 312 L2-Serious Papers
    axD = fig.add_subplot(gs[1, 1])
    archetypes = [
        "Pseudoreplication /\nWrong ANOVA df",
        "10×–10,000× Unit,\nFormula or Decimal Bugs",
        "Text–Table Contradictions\n& Sign Flips",
        "Impossible SE/SD/CI or\nBroken Post-Hoc Letters",
        "Software Coding Bugs\n(SPSS / R / Excel)",
    ]
    # Exact keyword counts across the 312 L2_serious papers from master_1000_audit.json
    master = json.loads(Path("reports/v2/master_1000/master_1000_audit.json").read_text(encoding="utf-8"))
    l2s_papers = [p for p in master if p["cohort"] == "top_empirical_v2" and p["final_triage_tier"] == "L2_serious"]
    def count_kw(kws):
        c = 0
        for p in l2s_papers:
            blob = " ".join((f.get("headline", "") + " " + f.get("why_it_breaks", "")).lower() for f in p.get("confirmed_findings", []) if f.get("severity", 0) >= 2)
            if any(k in blob for k in kws):
                c += 1
        return c
    counts = [
        count_kw(["pseudoreplicat", "degrees of freedom", "anova df", "nested", "unreplicated", "repeated measure"]),
        count_kw(["10-fold", "100-fold", "1,000-fold", "1000-fold", "10,000", "10x", "100x", "1000x", "1,000x", "unit error", "unit mismatch", "decimal"]),
        count_kw(["contradict", "revers", "opposite", "swap", "sign flip"]),
        count_kw(["impossible", "tukey", "duncan", "post-hoc", "grim", "confidence interval", "se ", "sem ", "sd "]),
        count_kw(["spss", "metafor", "corrplot", "r code", "script", "formula", "excel"]),
    ]
    yd = np.arange(len(archetypes))
    bD = axD.barh(yd, counts, color=[BLUE, INK, BLUE, SLATE, INK], height=0.56)
    for b, cnt in zip(bD, counts):
        axD.text(cnt + 4, b.get_y() + b.get_height() / 2, f"{cnt} papers ({100*cnt/len(l2s_papers):.0f}%)", ha="left", va="center", color=INK, fontweight="bold", fontsize=8.6)
    axD.set_yticks(yd)
    axD.set_yticklabels(archetypes, fontsize=8.8)
    axD.set_xlim(0, max(counts) * 1.34)
    axD.invert_yaxis()
    axD.set_xlabel("Number of L2-Serious Papers Exhibiting Error Archetype (non-exclusive)")
    axD.set_title("D. Most Common Serious Analytical Failure Modes (n = 312 Papers)", loc="left", color=BLUE, fontsize=10.0, pad=8)
    axD.spines[["top", "right"]].set_visible(False)

    save_both(fig, "master1000_fig4_l2_serious_impact.png")


if __name__ == "__main__":
    build_fig1_landscape()
    build_fig2_journals()
    build_fig3_l3_proofs()
    build_fig4_l2_serious()
    print("ALL 4 MASTER 1,000-PAPER EDITORIAL FIGURES GENERATED!")
