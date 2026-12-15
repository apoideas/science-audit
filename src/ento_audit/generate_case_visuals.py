"""Generate 8 bespoke, crystal-clear inline forensic graphics for the revamped Phase 0 audit report & dashboard."""

from __future__ import annotations

import base64
import io
import json
import re
from pathlib import Path
import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd
from PIL import Image
from scipy import stats

ARTIFACT_DIR = Path("/Users/tuckerchambers/.gemini/antigravity/brain/e9d9e95d-5518-474c-9194-1d5b8ec61e04")
CASES_DIR = Path("reports/evidence/cases")

BG = "#0b1120"
CARD = "#162033"
BORDER = "#334155"
FG = "#f8fafc"
MUTED = "#94a3b8"
RED = "#f43f5e"
AMBER = "#f59e0b"
GREEN = "#22c55e"
BLUE = "#38bdf8"
PURPLE = "#a855f7"


def _style_ax(ax: plt.Axes) -> None:
    ax.set_facecolor(CARD)
    ax.tick_params(colors="#cbd5e1", labelsize=9)
    for sp in ax.spines.values():
        sp.set_color(BORDER)


def _save_both(fig: plt.Figure, filename: str) -> Path:
    CASES_DIR.mkdir(parents=True, exist_ok=True)
    p_local = CASES_DIR / filename
    p_art = ARTIFACT_DIR / filename
    fig.savefig(p_local, dpi=165, facecolor=fig.get_facecolor())
    fig.savefig(p_art, dpi=165, facecolor=fig.get_facecolor())
    plt.close(fig)
    return p_local


# ---------------------------------------------------------------------------
# 0. Self-Audit Diagnostic Visual
# ---------------------------------------------------------------------------
def build_case0_self_audit() -> Path:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.2), dpi=165, facecolor=BG)
    fig.subplots_adjust(left=0.165, right=0.97, top=0.80, bottom=0.16, wspace=0.25)
    _style_ax(ax1)
    _style_ax(ax2)

    # Panel A: Text truncation bias in Phase 0 Tier 1 (70k char cap!)
    papers = [
        ("E04 (Nat. Ecol. Evol.)", 5.0, RED),
        ("E11 (Nature 2023)", 20.7, RED),
        ("E02 (Nature 2021)", 21.9, RED),
        ("E13 (Cell 2025)", 29.3, RED),
        ("E14 (Nat. Comms 2026)", 46.5, AMBER),
        ("C01 (Sci. Rep. Ctrl)", 65.0, AMBER),
        ("E03 (Sci. Rep. 2022)", 77.0, BLUE),
        ("E01/E07/E08/E15 (Short)", 100.0, GREEN),
    ]
    labels = [p[0] for p in papers][::-1]
    pcts = [p[1] for p in papers][::-1]
    cols = [p[2] for p in papers][::-1]
    y = np.arange(len(labels))
    bars = ax1.barh(y, pcts, color=cols, height=0.62, alpha=0.9)
    ax1.axvline(100, color=GREEN, linestyle="--", linewidth=1.2, alpha=0.6)
    ax1.set_yticks(y)
    ax1.set_yticklabels(labels, color=FG, fontsize=8.5)
    ax1.set_xlim(0, 116)
    ax1.set_xlabel("% of Extracted Manuscript Text Seen by Tier 1 (70k Cap)", color=FG, fontsize=9.2)
    ax1.set_title("Blind Spot 1: 70k-Char Truncation Created Venue Bias\nLong Nature/Cell Methods Were Cut Off in Tier 1", color=FG, fontsize=10.2, fontweight="bold", pad=10)
    for bar, val in zip(bars, pcts):
        ax1.text(val + 2, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%", va="center", color=FG, fontsize=8.3, fontweight="bold")

    # Panel B: Blind Spots & Funnel Calibration Summary
    categories = [
        "Raw Flags\n(Tier 0+1)",
        "False Pos.\n(Cut Tier 2)",
        "Confirmed\n(Survived)",
        "Tier 0 APA\nStatcheck",
        "Tier 0 Auto\nGRIM (Bug)",
    ]
    vals = [163, 45, 118, 8, 0]
    bcols = [PURPLE, GREEN, BLUE, AMBER, RED]
    x = np.arange(len(categories))
    b2 = ax2.bar(x, vals, color=bcols, width=0.56, alpha=0.9)
    ax2.set_xticks(x)
    ax2.set_xticklabels(categories, color=FG, fontsize=7.8)
    ax2.set_ylim(0, 190)
    ax2.set_ylabel("Count of Flags / Parsed Tests", color=FG, fontsize=9.2)
    ax2.set_title("Blind Spot 2 & Strength: Weak Tier 0 Regexes vs.\nStrong Tier 2 Adversarial Skeptic Filtering (45 FPs Cut)", color=FG, fontsize=10.2, fontweight="bold", pad=10)
    notes = ["163 total", "45 cut\n(27.6%)", "118 real\n(72.4%)", "Only 1/20\npapers!", "0 auto\n(Bug!)"]
    for bar, val, nt in zip(b2, vals, notes):
        ax2.text(bar.get_x() + bar.get_width() / 2, val + 4, nt, ha="center", va="bottom", color=FG, fontsize=8.2, fontweight="bold")

    fig.suptitle("Self-Audit of Phase 0 Process: What Worked vs. Pipeline Blind Spots Fixed for Phase 1", color=FG, fontsize=13, fontweight="bold", y=0.95)
    return _save_both(fig, "case0_self_audit.png")


# ---------------------------------------------------------------------------
# 1. Case E03: Invalid 2x2 Yates Chi-Square Reversing Conclusions
# ---------------------------------------------------------------------------
def build_case1_e03() -> Path:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.2), dpi=165, facecolor=BG)
    fig.subplots_adjust(left=0.07, right=0.97, top=0.80, bottom=0.16, wspace=0.25)
    _style_ax(ax1)
    _style_ax(ax2)

    # Panel A: Actual Table 2 Chitin Yields (Mean +/- SD, n=3)
    stages = ["Larvae", "Pupal Exuviae", "Dead Adults"]
    unbl_m = [13.0, 31.0, 9.0]
    unbl_sd = [0.7, 1.6, 0.4]
    bl_m = [10.0, 23.0, 6.0]
    bl_sd = [0.7, 1.9, 0.1]

    # Exact Welch t-tests from actual Table 2 Means & SDs (n=3)!
    welch_ps = []
    for m1, s1, m2, s2 in zip(unbl_m, unbl_sd, bl_m, bl_sd):
        se = np.sqrt(s1**2 / 3 + s2**2 / 3)
        t_stat = abs(m1 - m2) / se
        # Welch-Satterthwaite df for n1=n2=3
        num = (s1**2 / 3 + s2**2 / 3) ** 2
        den = ((s1**2 / 3) ** 2) / 2 + ((s2**2 / 3) ** 2) / 2
        df = num / den
        welch_ps.append(float(2 * stats.t.sf(t_stat, df)))

    x = np.arange(len(stages))
    w = 0.34
    ax1.bar(x - w / 2, unbl_m, width=w, yerr=unbl_sd, capsize=5, color=BLUE, alpha=0.9, error_kw=dict(ecolor=FG, lw=1.6), label="Unbleached Chitin Yield (% ± SD, n=3)")
    ax1.bar(x + w / 2, bl_m, width=w, yerr=bl_sd, capsize=5, color=AMBER, alpha=0.9, error_kw=dict(ecolor=FG, lw=1.6), label="Bleached Chitin Yield (% ± SD, n=3)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(stages, color=FG, fontsize=9.5)
    ax1.set_ylabel("Chitin Yield (% of Raw Biomass)", color=FG, fontsize=9.5)
    ax1.set_ylim(0, 45.5)
    ax1.set_title("Actual Data in Table 2 (Tight Error Bars, n = 3)\nYield Drops 23%–33% With Zero Error-Bar Overlap", color=FG, fontsize=10.2, fontweight="bold", pad=10)
    for i in range(3):
        top_y = max(unbl_m[i] + unbl_sd[i], bl_m[i] + bl_sd[i]) + 1.8
        ax1.plot([x[i] - w / 2, x[i] + w / 2], [top_y, top_y], color=GREEN, lw=1.6)
        ax1.text(x[i], top_y + 0.8, f"True Welch p = {welch_ps[i]:.4f} (**)", ha="center", color=GREEN, fontsize=8.3, fontweight="bold")
    ax1.legend(loc="upper right", fontsize=8, facecolor=BG, edgecolor=BORDER, labelcolor=FG)

    # Panel B: Table 3 False Equivalence vs Commercial Chitin (Minerals %: 1.40±0.02 vs 2.20±0.10, etc.)
    comps = [
        ("Larvae Bleached\nvs. Commercial\n(Minerals %)", 1.40, 0.02, 2.20, 0.10, 0.99),
        ("Pupal Bleached\nvs. Commercial\n(Chitin Purity %)", 83.6, 1.0, 91.2, 0.5, 0.36),
        ("Larvae Unbl.\nvs. Bleached\n(Yield %)", 13.0, 0.7, 10.0, 0.7, 0.66),
        ("Exuviae Unbl.\nvs. Bleached\n(Yield %)", 31.0, 1.6, 23.0, 1.9, 0.26),
    ]
    xc = np.arange(len(comps))
    rep_p = [c[5] for c in comps]
    true_p = []
    for _, m1, s1, m2, s2, _ in comps:
        se = np.sqrt(s1**2 / 3 + s2**2 / 3)
        t_val = abs(m1 - m2) / se
        df = ((s1**2 / 3 + s2**2 / 3) ** 2) / (((s1**2 / 3) ** 2) / 2 + ((s2**2 / 3) ** 2) / 2)
        true_p.append(float(2 * stats.t.sf(t_val, df)))

    b_bad = ax2.bar(xc - 0.18, rep_p, width=0.34, color=RED, alpha=0.88, label="Published Invalid Yates χ² (treats % as N=100 counts)")
    b_good = ax2.bar(xc + 0.18, true_p, width=0.34, color=GREEN, alpha=0.92, label="Valid Welch's t-test (uses actual n=3 & SD)")
    ax2.axhline(0.05, color=AMBER, linestyle="--", lw=1.6, label="p = 0.05 significance cutoff")
    ax2.set_xticks(xc)
    ax2.set_xticklabels([c[0] for c in comps], color=FG, fontsize=7.8)
    ax2.set_ylim(0, 1.18)
    ax2.set_ylabel("p-value", color=FG, fontsize=9.5)
    ax2.set_title("Why Their Conclusions Flip: Fake N=100 Coin-Flip Test\nHides 13-SD Differences as 'Statistically Equivalent'", color=FG, fontsize=10.2, fontweight="bold", pad=10)
    for bar, v in zip(b_bad, rep_p):
        ax2.text(bar.get_x() + bar.get_width() / 2, v + 0.02, f"p={v:.2f}\n'No diff'", ha="center", color="#fda4af", fontsize=7.8, fontweight="bold")
    for bar, v in zip(b_good, true_p):
        ax2.text(bar.get_x() + bar.get_width() / 2, v + 0.06, f"p={v:.4f}\nSIG!", ha="center", color="#86efac", fontsize=7.8, fontweight="bold")
    ax2.legend(loc="upper right", fontsize=7.6, facecolor=BG, edgecolor=BORDER, labelcolor=FG)

    fig.suptitle("Case E03 (Scientific Reports 2022 · 393 Citations): Wrong Statistical Test Reverses Core Conclusions", color=FG, fontsize=13, fontweight="bold", y=0.95)
    return _save_both(fig, "case1_e03_chi2_reversal.png")


# ---------------------------------------------------------------------------
# 2. Case E06R (Nature Plants 2025): Source Data Interaction Failure + Duplicated 0h Baseline
# ---------------------------------------------------------------------------
def build_case2_e06r() -> Path:
    df6 = pd.read_excel("data/papers/10.1038_s41477-025-01987-x/41477_2025_1987_MOESM11_ESM.xlsx", sheet_name="Fig6")
    # Parse Fig6d shootbiomass (cols 1..5)
    sub = df6.iloc[2:, [1, 3, 5]].dropna()
    sub.columns = ["volatile", "geno", "biomass"]
    sub["biomass"] = pd.to_numeric(sub["biomass"], errors="coerce")
    sub = sub.dropna()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.4, 5.3), dpi=165, facecolor=BG)
    fig.subplots_adjust(left=0.07, right=0.97, top=0.80, bottom=0.15, wspace=0.24)
    _style_ax(ax1)
    _style_ax(ax2)

    genos = ["WT", "crk25_1", "crk25_2"]
    g_labels = ["Wild-Type\n(WT)", "ZmCRK25-KO\nLine 1 (crk25-1)", "ZmCRK25-KO\nLine 2 (crk25-2)"]
    con_m, con_se, hac_m, hac_se = [], [], [], []
    for g in genos:
        c = sub[(sub["geno"] == g) & (sub["volatile"] == "Con")]["biomass"].values
        h = sub[(sub["geno"] == g) & (sub["volatile"] == "HAC")]["biomass"].values
        con_m.append(c.mean()); con_se.append(c.std(ddof=1) / np.sqrt(len(c)))
        hac_m.append(h.mean()); hac_se.append(h.std(ddof=1) / np.sqrt(len(h)))

    x = np.arange(3)
    w = 0.33
    ax1.bar(x - w / 2, con_m, width=w, yerr=con_se, capsize=4, color="#64748b", alpha=0.9, error_kw=dict(ecolor=FG, lw=1.4), label="Control Soil (Con)")
    ax1.bar(x + w / 2, hac_m, width=w, yerr=hac_se, capsize=4, color=GREEN, alpha=0.9, error_kw=dict(ecolor=FG, lw=1.4), label="Volatile-Conditioned Soil (HAC)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(g_labels, color=FG, fontsize=8.8)
    ax1.set_ylabel("Shoot Biomass (g, Mean ± SE from MOESM11)", color=FG, fontsize=9.2)
    ax1.set_ylim(0, 0.258)
    ax1.set_title("Fig. 6d Source Data: All 3 Genotypes Shift Upward Together\nInteraction F(2,40) = 0.54, P = 0.590 (NO Knockout Difference!)", color=FG, fontsize=10, fontweight="bold", pad=10)
    p_notes = ["WT: p=0.044*\n(True FDR: 0.13 NS)", "KO-1: p=0.710\n(NS)", "KO-2: p=0.192\n(NS)"]
    for i, nt in enumerate(p_notes):
        col = AMBER if i == 0 else MUTED
        ax1.text(x[i], max(con_m[i], hac_m[i]) + 0.024, nt, ha="center", color=col, fontsize=7.9, fontweight="bold")
    ax1.text(1.0, 0.236, "Omnibus Genotype × Volatile Interaction: P = 0.590 (Flat!)", ha="center", color=RED, fontsize=8.5, fontweight="bold", bbox=dict(boxstyle="round,pad=0.3", facecolor=BG, edgecolor=RED))
    ax1.legend(loc="lower right", fontsize=8, facecolor=BG, edgecolor=BORDER, labelcolor=FG)

    # Panel B: Visual Proof Card of MOESM9 Duplicated t=0h Baseline + Impossible Modularity > 1.0
    ax2.axis("off")
    ax2.set_title("Two Additional Objective Breakdowns in Official Source Data\n(MOESM9 Duplicate Baseline & Extended Data Fig. 6l Q > 1.0)", color=FG, fontsize=10, fontweight="bold", pad=10)

    box1 = patches.FancyBboxPatch((0.02, 0.46), 0.96, 0.49, boxstyle="round,pad=0.02", facecolor=CARD, edgecolor=AMBER, lw=1.8, transform=ax2.transAxes)
    ax2.add_patch(box1)
    ax2.text(0.05, 0.88, "1. Shared t = 0 h Plants Copied Verbatim Into Both ANOVA Arms (MOESM9)", color=AMBER, fontsize=8.5, fontweight="bold", transform=ax2.transAxes)
    tbl_lines = [
        "Row| Arm | Time| Rep| OPDA(ng/g) |  JA(ng/g) | IAA(ng/g) ",
        "---+-----+-----+----+------------+-----------+-----------",
        "#2 | Con | 0h  |  1 |  0.305559  |  3.926002 | 22.777144 ",
        "#9 | HAC | 0h  |  1 |  0.305559  |  3.926002 | 22.777144  <-EXACT COPY",
        "#3 | Con | 0h  |  2 |  0.192221  |  2.720968 | 24.963544 ",
        "#10| HAC | 0h  |  2 |  0.192221  |  2.720968 | 24.963544  <-EXACT COPY",
    ]
    ax2.text(0.05, 0.50, "\n".join(tbl_lines), color=FG, fontsize=7.2, family="monospace", transform=ax2.transAxes, va="bottom")

    box2 = patches.FancyBboxPatch((0.02, 0.04), 0.96, 0.36, boxstyle="round,pad=0.02", facecolor=CARD, edgecolor=RED, lw=1.8, transform=ax2.transAxes)
    ax2.add_patch(box2)
    ax2.text(0.05, 0.33, "2. Mathematically Impossible Network Modularity (Extended Data Fig. 6l)", color=RED, fontsize=8.5, fontweight="bold", transform=ax2.transAxes)
    ax2.text(0.05, 0.22, "Newman–Girvan / Louvain Modularity Q is strictly bounded in [−0.5, +1.0] by definition.", color="#cbd5e1", fontsize=8.0, transform=ax2.transAxes)
    ax2.text(0.05, 0.10, "Reported: Bacteria Con Q = 2.993 | Bacteria HAC Q = 5.269 (>5× max!)", color=FG, fontsize=8.0, fontweight="bold", family="monospace", transform=ax2.transAxes)

    fig.suptitle("Case E06R (Nature Plants 2025 · 53 Citations): Re-Analyzing 19 Official Source Data Excel Workbooks", color=FG, fontsize=13, fontweight="bold", y=0.95)
    return _save_both(fig, "case2_e06r_nature_plants.png")


# ---------------------------------------------------------------------------
# 3. Case E05 (Scientific Reports 2024): Part-Whole Tautology Scatterplot From Supp Table 2
# ---------------------------------------------------------------------------
def build_case3_e05() -> Path:
    s_txt = Path("data/papers/10.1038_s41598-024-55603-7/processed/41598_2024_55603_MOESM1_ESM.docx.parsed.txt").read_text(errors="ignore")
    i2 = s_txt.find("Supplementary Table 2")
    block = s_txt[i2:]
    end_i = block.find("--- TABLE END ---")
    block = block[:end_i] if end_i != -1 else block

    pot_list, conf_list = [], []
    for line in block.splitlines():
        if not line.startswith("[Row "):
            continue
        cells = [c.strip() for c in line.split("]", 1)[1].split("|")]
        # Each row packs 4 side-by-side 5-column blocks: Continent | Country | Potential | Reported | Pct
        for offset in range(0, len(cells) - 4, 5):
            try:
                pot = int(float(cells[offset + 2]))
                conf = int(float(cells[offset + 3]))
                if pot >= conf and pot > 0:
                    pot_list.append(pot)
                    conf_list.append(conf)
            except ValueError:
                pass

    pot_arr = np.array(pot_list, dtype=float)
    conf_arr = np.array(conf_list, dtype=float)
    unconf_arr = pot_arr - conf_arr

    r_taut, _ = stats.pearsonr(pot_arr, conf_arr)
    r_real, _ = stats.pearsonr(unconf_arr, conf_arr)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.2), dpi=165, facecolor=BG)
    fig.subplots_adjust(left=0.07, right=0.97, top=0.80, bottom=0.15, wspace=0.25)
    _style_ax(ax1)
    _style_ax(ax2)

    # Left: Published Tautology (Y vs Y + U)
    ax1.scatter(pot_arr, conf_arr, color=RED, alpha=0.75, s=28, edgecolors="white", linewidth=0.4)
    m1, b1 = np.polyfit(pot_arr, conf_arr, 1)
    xs1 = np.linspace(0, pot_arr.max(), 100)
    ax1.plot(xs1, m1 * xs1 + b1, "--", color=AMBER, lw=2, label=f"Published Fit: R = {r_taut:.4f} (R² = {r_taut**2:.3f})")
    ax1.set_xlabel("X = 'Potentially Edible Species' (= Confirmed + Unconfirmed!)", color=FG, fontsize=9)
    ax1.set_ylabel("Y = Confirmed Edible Species", color=FG, fontsize=9.2)
    ax1.set_title(f"What the Paper Ran (n = {len(pot_arr)} Countries, Supp. Table 2)\nRegressing Y on (Y + U) Forces an Artificial R = {r_taut:.3f} Line!", color=FG, fontsize=10, fontweight="bold", pad=10)
    ax1.legend(loc="upper left", fontsize=8.4, facecolor=BG, edgecolor=RED, labelcolor=FG)
    ax1.text(0.50, 0.14, "CIRCULAR MATH:\nConfirmed makes up ~85% of X,\nso Y is mostly regressed on itself!", transform=ax1.transAxes, color="#fecdd3", fontsize=8.5, fontweight="bold", bbox=dict(boxstyle="round,pad=0.35", facecolor=BG, edgecolor=RED))

    # Right: Valid Non-Circular Test (Y vs U alone)
    ax2.scatter(unconf_arr, conf_arr, color=BLUE, alpha=0.78, s=28, edgecolors="white", linewidth=0.4)
    m2, b2 = np.polyfit(unconf_arr, conf_arr, 1)
    xs2 = np.linspace(0, unconf_arr.max(), 100)
    ax2.plot(xs2, m2 * xs2 + b2, "--", color=GREEN, lw=2, label=f"Non-Circular Fit: R = {r_real:.4f} (R² = {r_real**2:.3f})")
    ax2.set_xlabel("U = Unconfirmed Potential Species Alone (Potential − Confirmed)", color=FG, fontsize=9)
    ax2.set_ylabel("Y = Confirmed Edible Species", color=FG, fontsize=9.2)
    ax2.set_title("Valid Non-Circular Comparison (Removing Y From X)\nExplained Variance Drops From 99.1% Down to 39.9%!", color=FG, fontsize=10, fontweight="bold", pad=10)
    ax2.legend(loc="upper left", fontsize=8.4, facecolor=BG, edgecolor=GREEN, labelcolor=FG)

    fig.suptitle("Case E05 (Scientific Reports 2024 · 264 Citations): Visual Proof of Part-Whole Regression Tautology", color=FG, fontsize=13, fontweight="bold", y=0.95)
    return _save_both(fig, "case3_e05_tautology.png")


# ---------------------------------------------------------------------------
# 4. Case E14 (Nature Comms 2026): 3-Panel Fraud Refuted + 100x p-Typo + 409.9 nm Aphid Scale Bar
# ---------------------------------------------------------------------------
def build_case4_e14() -> Path:
    img2 = cv2.cvtColor(cv2.imread("data/papers/10.1038_s41467-026-72502-9/processed/main_img3.png"), cv2.COLOR_BGR2RGB)
    img3 = cv2.cvtColor(cv2.imread("data/papers/10.1038_s41467-026-72502-9/processed/main_img4.png"), cv2.COLOR_BGR2RGB)
    h2, w2 = img2.shape[:2]
    h3, w3 = img3.shape[:2]

    crop_water = img2[int(0.50 * h2) : int(0.65 * h2), int(0.02 * w2) : int(0.99 * w2)]
    crop_f = img3[int(0.30 * h3) : int(0.62 * h3), int(0.36 * w3) : int(0.82 * w3)]
    crop_g = img3[int(0.65 * h3) : h3, int(0.70 * w3) : w3]

    fig = plt.figure(figsize=(13.6, 5.6), dpi=165, facecolor=BG)
    gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1.0], height_ratios=[0.85, 1.15], left=0.03, right=0.97, top=0.78, bottom=0.05, wspace=0.08, hspace=0.28)

    ax_top = fig.add_subplot(gs[0, 0])
    ax_top.imshow(crop_water)
    ax_top.axis("off")
    ax_top.set_title("1. SKEPTIC REFUTED FRAUD (Fig. 2d Water Contact Angle)\nStationary sessile drop over 0–120s (NCC 0.96–0.99) — NOT copy-paste fraud!", color=GREEN, fontsize=9.2, fontweight="bold", pad=6)

    ax_bot = fig.add_subplot(gs[1, 0])
    ax_bot.imshow(crop_f)
    ax_bot.axis("off")
    ch, cw = crop_f.shape[:2]
    ax_bot.add_patch(patches.Rectangle((cw * 0.56, ch * 0.15), cw * 0.14, ch * 0.36, fill=False, edgecolor=AMBER, lw=2.5))
    ax_bot.set_title("2. CONFIRMED 100× EXPONENT TYPO (Fig. 3f, 120 min)\nPrints 'p = 5.15×10⁻¹' (0.515 NS) above '**' | Source Data recalc: p = 5.15×10⁻³", color=AMBER, fontsize=9.2, fontweight="bold", pad=6)

    ax_right = fig.add_subplot(gs[:, 1])
    ax_right.imshow(crop_g)
    ax_right.axis("off")
    gh, gw = crop_g.shape[:2]
    ax_right.add_patch(patches.Rectangle((gw * 0.71, gh * 0.36), gw * 0.28, gh * 0.10, fill=False, edgecolor=RED, lw=2.6))
    ax_right.add_patch(patches.Rectangle((gw * 0.71, gh * 0.88), gw * 0.28, gh * 0.11, fill=False, edgecolor=RED, lw=2.6))
    ax_right.set_title("3. CONFIRMED ≥1,000× SCALE-BAR ERROR (Fig. 3g)\nWhole ~1.5 mm Aphids Labeled '409.9 nm' & '387.9 nm'\n(400 nm is smaller than a single bacterium / violet light!)", color=AMBER, fontsize=9.4, fontweight="bold", pad=8)

    fig.suptitle("Case E14 (Nature Communications 2026): Downgraded L3 → L2 (Image Fraud Disproven, 3 Real Errors Verified)", color=FG, fontsize=12.8, fontweight="bold", y=0.95)
    return _save_both(fig, "case4_e14_natcomms_2026.png")


# ---------------------------------------------------------------------------
# 5. Cases E07 & E15: Visual Number-Line Proof of GRIM Mathematical Impossibility
# ---------------------------------------------------------------------------
def build_case5_grim() -> Path:
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13.0, 5.4), dpi=165, facecolor=BG)
    fig.subplots_adjust(left=0.06, right=0.96, top=0.82, bottom=0.12, hspace=0.58)
    _style_ax(ax1)
    _style_ax(ax2)

    # Top: E07 (PLoS Pathogens 2026) - N = 39 Varroa mites
    ks = [15, 16, 17, 18, 19, 20]
    pcts = [100 * k / 39 for k in ks]
    ax1.hlines(0, 37.5, 52.5, color=BORDER, lw=3)
    ax1.scatter(pcts, np.zeros_like(pcts), s=150, color=BLUE, zorder=4)
    for k, p in zip(ks, pcts):
        lbl = f"{k}/39\n({p:.2f}%)"
        col = GREEN if k == 16 else FG
        ax1.text(p, 0.18, lbl, ha="center", va="bottom", color=col, fontsize=8.6, fontweight="bold")
    # Highlight 16/39 (Methods) vs 46.8% (Results)
    ax1.scatter([100 * 16 / 39], [0], s=210, color=GREEN, zorder=5)
    ax1.annotate("Stated in Methods:\n16 perished / 39 = 41.03%", (100 * 16 / 39, -0.12), xytext=(40.5, -0.58), ha="center", color=GREEN, fontsize=8.5, fontweight="bold", arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.6))
    ax1.scatter([46.8], [0], s=230, marker="X", color=RED, zorder=6)
    ax1.axvspan(100 * 18 / 39, 100 * 19 / 39, color=RED, alpha=0.13)
    ax1.annotate("Reported in Results: 46.8%\nIMPOSSIBLE FOR N=39 WHOLE MITES!", (46.8, -0.08), xytext=(47.8, -0.58), ha="center", color=RED, fontsize=8.7, fontweight="bold", arrowprops=dict(arrowstyle="->", color=RED, lw=1.8))
    ax1.set_xlim(37.5, 52.5)
    ax1.set_ylim(-0.78, 0.65)
    ax1.set_yticks([])
    ax1.set_xlabel("Percentage of Screened Varroa Mites (N = 39)", color=FG, fontsize=9)
    ax1.set_title("E07 (PLoS Pathogens 2026): GRIM Impossibility — No Whole Number of Mites Out of 39 Equals 46.8%", color=FG, fontsize=10.3, fontweight="bold", pad=8)

    # Bottom: E15 (Insects 2020, 297 Cites) - n = 21 whole-day counts around 2.70 + Kruskal-Wallis N=139 vs 664 eggs
    ks2 = [54, 55, 56, 57, 58, 59]
    means2 = [k / 21 for k in ks2]
    ax2.hlines(0, 2.54, 2.84, color=BORDER, lw=3)
    ax2.scatter(means2, np.zeros_like(means2), s=150, color=BLUE, zorder=4)
    for k, m in zip(ks2, means2):
        ax2.text(m, 0.18, f"Sum={k}\n({m:.2f} d)", ha="center", va="bottom", color=FG, fontsize=8.5, fontweight="bold")
    ax2.scatter([2.70], [0], s=230, marker="X", color=RED, zorder=6)
    ax2.axvspan(56 / 21, 57 / 21, color=RED, alpha=0.13)
    ax2.annotate("Table 1 (30°C, n=21): 2.70 ± 0.08 d\nExact copy of 32°C cell & GRIM-impossible!", (2.70, -0.08), xytext=(2.69, -0.60), ha="center", color=RED, fontsize=8.6, fontweight="bold", arrowprops=dict(arrowstyle="->", color=RED, lw=1.8))
    ax2.text(2.835, -0.35, "PLUS Egg Kruskal–Wallis Bug:\nTable 3 lists N = 664 eggs,\nyet text reports N = 139, H = 138.00\n(pasted from 139-larva sheet!)", ha="right", va="center", color=AMBER, fontsize=8.2, fontweight="bold", bbox=dict(boxstyle="round,pad=0.3", facecolor=BG, edgecolor=AMBER))
    ax2.set_xlim(2.54, 2.845)
    ax2.set_ylim(-0.78, 0.65)
    ax2.set_yticks([])
    ax2.set_xlabel("Mean Instar-1 Duration (Days, Measured Every 24 h at n = 21)", color=FG, fontsize=9)
    ax2.set_title("E15 (Insects 2020 · 297 Citations): GRIM-Impossible Duplicate Cell (2.70 ± 0.08) & Wrong Worksheet N", color=FG, fontsize=10.3, fontweight="bold", pad=8)

    fig.suptitle("Granularity-Related Inconsistency of Means (GRIM): Catching Impossible Averages by Simple Arithmetic", color=FG, fontsize=12.8, fontweight="bold", y=0.95)
    return _save_both(fig, "case5_e07_e15_grim.png")


# ---------------------------------------------------------------------------
# 6. Blinded Control C01 (Sci Rep 2022): Histology Clone + Shuffled Identical Tables + Tortured Text
# ---------------------------------------------------------------------------
def build_case6_c01() -> Path:
    # Load original clean cropped Fig 6 from C01 processed dir
    img6 = cv2.cvtColor(cv2.imread("data/papers/10.1038_s41598-022-05979-1/processed/main_img6.png"), cv2.COLOR_BGR2RGB)
    h, w = img6.shape[:2]
    # 3x3 grid (a b c / d e f / g h [blank]): panel d is row 1 col 0; panel h is row 2 col 1
    panel_d = img6[int(0.335 * h) : int(0.662 * h), int(0.005 * w) : int(0.330 * w)]
    panel_h = img6[int(0.670 * h) : int(0.995 * h), int(0.335 * w) : int(0.665 * w)]

    fig = plt.figure(figsize=(13.6, 5.8), dpi=165, facecolor=BG)
    gs = fig.add_gridspec(2, 3, width_ratios=[0.85, 0.85, 1.55], height_ratios=[1.15, 0.85], left=0.02, right=0.98, top=0.82, bottom=0.05, wspace=0.10, hspace=0.24)

    ax_d = fig.add_subplot(gs[:, 0])
    ax_d.imshow(panel_d)
    ax_d.axis("off")
    dh, dw = panel_d.shape[:2]
    ax_d.add_patch(patches.Rectangle((dw * 0.25, dh * 0.25), dw * 0.55, dh * 0.55, fill=False, edgecolor=RED, lw=2.5))
    ax_d.set_title("Fig. 6 Panel (d)\nClaimed: 'Irradiated + Propolis'\n(Red box = duplicated central vein)", color=RED, fontsize=9.2, fontweight="bold", pad=6)

    ax_h = fig.add_subplot(gs[:, 1])
    ax_h.imshow(panel_h)
    ax_h.axis("off")
    hh, hw = panel_h.shape[:2]
    ax_h.add_patch(patches.Rectangle((hw * 0.18, hh * 0.18), hw * 0.65, hh * 0.65, fill=False, edgecolor=AMBER, lw=2.5))
    ax_h.set_title("Fig. 6 Panel (h)\nClaimed: 'Normal + Propolis + Bee Venom'\nSAME MICROGRAPH (Zoomed + Arrow Added!)", color=AMBER, fontsize=9.2, fontweight="bold", pad=6)

    # Top-Right: Shuffled Identical Table 3 Urea vs Table 4 IL-6
    ax_tbl = fig.add_subplot(gs[0, 2])
    ax_tbl.axis("off")
    box_t = patches.FancyBboxPatch((0.01, 0.02), 0.98, 0.94, boxstyle="round,pad=0.02", facecolor=CARD, edgecolor=RED, lw=1.8, transform=ax_tbl.transAxes)
    ax_tbl.add_patch(box_t)
    ax_tbl.text(0.04, 0.84, "2. Identical Numbers Reused & Shuffled Across Two Unrelated Assays!", color=RED, fontsize=9.2, fontweight="bold", transform=ax_tbl.transAxes)
    lines = [
        "Assay (Unit)        | Grp 1  |  Grp 2  | Grp 3  | Grp 4  | Grp 5  | Grp 6  | Grp 7  | Grp 8",
        "--------------------+--------+---------+--------+--------+--------+--------+--------+-------",
        "Table 3 Urea (mg/dl)| 30.02  | 103.45  | 42.31  | 46.08  | 38.31  | 34.31  | 32.24  | 51.31",
        "Table 4 IL-6 (pg/ml)| 30.02  | 103.45  | 42.31  |[51.31] | 38.31  |[32.24] |[46.08] |[34.31]",
        "Standard Errors (±) | ±0.53  | ±11.22  | ±5.63  |(same 4 SEs shuffled to match!)             ",
    ]
    ax_tbl.text(0.04, 0.12, "\n".join(lines), color=FG, fontsize=7.6, family="monospace", transform=ax_tbl.transAxes)

    # Bottom-Right: Synonym-Spun Tortured Phrases Decoded
    ax_txt = fig.add_subplot(gs[1, 2])
    ax_txt.axis("off")
    box_p = patches.FancyBboxPatch((0.01, 0.04), 0.98, 0.92, boxstyle="round,pad=0.02", facecolor=CARD, edgecolor=PURPLE, lw=1.8, transform=ax_txt.transAxes)
    ax_txt.add_patch(box_p)
    ax_txt.text(0.04, 0.78, "3. Paper-Mill Synonym-Spinner ('Tortured Phrases') Caught by Tier 0:", color="#d8b4fe", fontsize=9.0, fontweight="bold", transform=ax_txt.transAxes)
    dec = (
        'Verbatim p.11: "...compute the relativistic quality articulation or overlay change\n'
        '                in target quality. The specific quantity limit (Ct)..."\n'
        'Decoded:  "quality articulation" = gene expression | "overlay change" = fold change'
    )
    ax_txt.text(0.04, 0.14, dec, color=FG, fontsize=7.9, family="monospace", transform=ax_txt.transAxes)

    fig.suptitle("Blinded Control C01 (Scientific Reports 2022 · 66 Cites · Retracted): Multi-Vector Paper-Mill Fraud", color=FG, fontsize=12.8, fontweight="bold", y=0.95)
    return _save_both(fig, "case6_c01_papermill_anatomy.png")


# ---------------------------------------------------------------------------
# 7. Blinded Controls C02, C03 & C05 Visual Forensics Triptych
# ---------------------------------------------------------------------------
def build_case7_controls_triptych() -> Path:
    c02_eag = cv2.cvtColor(cv2.imread("data/papers/10.1038_s41598-021-03765-z/processed/main_img4.png"), cv2.COLOR_BGR2RGB)
    c05_gel = cv2.cvtColor(cv2.imread("data/papers/10.1155_2022_3097521/processed/main_img4.png"), cv2.COLOR_BGR2RGB)
    # Crop left half of C02 Fig 4 (the neon green waveforms!)
    eh, ew = c02_eag.shape[:2]
    c02_wave = c02_eag[:, : int(0.45 * ew)]

    fig = plt.figure(figsize=(13.8, 5.8), dpi=165, facecolor=BG)
    gs = fig.add_gridspec(2, 3, height_ratios=[1.15, 0.90], left=0.03, right=0.97, top=0.81, bottom=0.09, wspace=0.16, hspace=0.28)

    # Col 1: C02 Mosquito Blood Type
    ax_c02_top = fig.add_subplot(gs[0, 0])
    ax_c02_top.imshow(c02_wave)
    ax_c02_top.axis("off")
    ax_c02_top.set_title("C02 (Sci. Rep. 2021): Fake EAG Traces\nSymmetric Audio-Style Waveforms", color=RED, fontsize=9.5, fontweight="bold", pad=6)

    ax_c02_bot = fig.add_subplot(gs[1, 0])
    ax_c02_bot.axis("off")
    ax_c02_bot.add_patch(patches.FancyBboxPatch((0.02, 0.04), 0.96, 0.92, boxstyle="round,pad=0.03", facecolor=CARD, edgecolor=RED, lw=1.6, transform=ax_c02_bot.transAxes))
    c02_txt = (
        "Why It Is Physically Impossible:\n"
        "• Whole-antenna DC wires only record\n"
        "  slow mV dips—NEVER audio envelopes\n"
        "  or exact integer 'spikes/sec'!\n"
        "• Claims 40 gravid Anopheles females &\n"
        "  fertile eggs from DISTILLED WATER\n"
        "  (mosquitoes require blood protein!)."
    )
    ax_c02_bot.text(0.06, 0.50, c02_txt, va="center", color=FG, fontsize=8.0, transform=ax_c02_bot.transAxes)

    # Col 2: C03 UAV Forest Pest Synthetic Table 4 + 68% Fake Bibliography
    ax_c03_top = fig.add_subplot(gs[0, 1])
    _style_ax(ax_c03_top)
    mat = np.array([
        [-0.008, -0.009, -0.010, -0.011],
        [-0.008, -0.009, -0.010, -0.011],
        [-0.008, -0.009, -0.010, -0.011],
    ])
    ax_c03_top.imshow(np.abs(mat), cmap="Reds", vmin=0.006, vmax=0.012, aspect="auto")
    ax_c03_top.set_xticks(range(4))
    ax_c03_top.set_xticklabels(["ε=.05", "ε=.10", "ε=.15", "ε=.20"], color=FG, fontsize=8.5)
    ax_c03_top.set_yticks(range(3))
    ax_c03_top.set_yticklabels(["Faster R-CNN", "YOLOv5", "YOLOv8"], color=FG, fontsize=8.5)
    for r in range(3):
        for c in range(4):
            ax_c03_top.text(c, r, f"{mat[r,c]:.3f}", ha="center", va="center", color="white", fontsize=8.8, fontweight="bold")
    ax_c03_top.set_title("C03 (Sci. Rep. 2025): Table 4 (PGD−MIM)\nIdentical Manual Step Ramp Across 3 Models", color=AMBER, fontsize=9.3, fontweight="bold", pad=6)

    ax_c03_bot = fig.add_subplot(gs[1, 1])
    _style_ax(ax_c03_bot)
    ax_c03_bot.barh([0], [20], color=GREEN, height=0.45, label="Refs 1–20: On-topic (32%)")
    ax_c03_bot.barh([0], [42], left=[20], color=RED, height=0.45, label="Refs 21–62: Misattributed GAN/Malware (68%)")
    ax_c03_bot.set_xlim(0, 62)
    ax_c03_bot.set_yticks([])
    ax_c03_bot.set_xlabel("Bibliography Reference Index (1 to 62)", color=FG, fontsize=8.5)
    ax_c03_bot.set_title("42 Consecutive Fake/Irrelevant Citations!", color=RED, fontsize=9.0, fontweight="bold", pad=4)
    ax_c03_bot.legend(loc="upper center", fontsize=7.3, facecolor=BG, edgecolor=BORDER, labelcolor=FG)

    # Col 3: C05 Whitefly Elicitor Gel + Nymph Reproduction + Cloning Failure
    ax_c05_top = fig.add_subplot(gs[0, 2])
    ax_c05_top.imshow(c05_gel)
    ax_c05_top.axis("off")
    gh, gw = c05_gel.shape[:2]
    ax_c05_top.add_patch(patches.Rectangle((gw * 0.54, gh * 0.48), gw * 0.30, gh * 0.11, fill=False, edgecolor=AMBER, lw=2.2))
    ax_c05_top.set_title("C05 (BioMed Res Int 2022): Fig. 2 Gel\nPosterized Background + Boxed 29 kDa Band", color=AMBER, fontsize=9.3, fontweight="bold", pad=6)

    ax_c05_bot = fig.add_subplot(gs[1, 2])
    ax_c05_bot.axis("off")
    ax_c05_bot.add_patch(patches.FancyBboxPatch((0.02, 0.04), 0.96, 0.92, boxstyle="round,pad=0.03", facecolor=CARD, edgecolor=PURPLE, lw=1.6, transform=ax_c05_bot.transAxes))
    c05_txt = (
        "3 Independent Biological Breakdowns:\n"
        "• Claims immature whitefly NYMPHS laid\n"
        "  daily offspring days 1–7 (juveniles!).\n"
        "• Plots cotton housekeeping genes (GhACT4,\n"
        "  UBQ7) as jasmonic-acid defense genes!\n"
        "• GenBank OAA81333.1 has internal HindIII\n"
        "  & BamHI sites breaking claimed cloning!"
    )
    ax_c05_bot.text(0.06, 0.50, c05_txt, va="center", color=FG, fontsize=7.9, transform=ax_c05_bot.transAxes)

    fig.suptitle("Blinded Positive Controls C02, C03 & C05: Visual Proof of Impossible Biology, Synthetic Tables & Fake Citations", color=FG, fontsize=12.6, fontweight="bold", y=0.95)
    return _save_both(fig, "case7_c02_c03_c05_misconduct.png")


def main() -> None:
    paths = [
        build_case0_self_audit(),
        build_case1_e03(),
        build_case2_e06r(),
        build_case3_e05(),
        build_case4_e14(),
        build_case5_grim(),
        build_case6_c01(),
        build_case7_controls_triptych(),
    ]
    # Also export compact base64 map for embedding directly into phase0_dashboard.html!
    b64_map = {}
    for p in paths:
        im = Image.open(p).convert("RGB")
        if im.width > 1150:
            im = im.resize((1150, int(im.height * 1150 / im.width)), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=84, optimize=True)
        b64_map[p.stem] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
        print(f"Rendered {p.name}: PNG={p.stat().st_size//1024}KB, JPEG_b64={len(b64_map[p.stem])//1024}KB")
    Path("reports/case_visuals_b64.json").write_text(json.dumps(b64_map), encoding="utf-8")


if __name__ == "__main__":
    main()
