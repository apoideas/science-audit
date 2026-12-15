"""Build v3 Editorial PNG Plates, Interactive 'Clean White PDF' Dashboard (with Dark Mode toggle),
CSV exports, and Illustrated Report for:
  Set 1: Top-500 Empirical Entomology Papers Since 2006 (2006-2026, n=500 + 15 controls = 515)
  Set 2: Neil D. Tsutsui (UC Berkeley) Lab (n=43 lab + 16 peers + 5 traps = 64)
"""

from __future__ import annotations

import csv
import json
import shutil
from collections import Counter
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

ARTIFACT_DIR = Path("/Users/tuckerchambers/.gemini/antigravity/brain/e9d9e95d-5518-474c-9194-1d5b8ec61e04")
OUT_DIR = Path("reports/v3/combined_deliverables")
OUT_DIR.mkdir(parents=True, exist_ok=True)

TOP500_MASTER = json.loads(Path("reports/v3/top500_2006/targeted_master_audit.json").read_text(encoding="utf-8"))
TOP500_SUM = json.loads(Path("reports/v3/top500_2006/targeted_summary.json").read_text(encoding="utf-8"))
TSUTSUI_MASTER = json.loads(Path("reports/v3/tsutsui_lab/targeted_master_audit.json").read_text(encoding="utf-8"))
TSUTSUI_SUM = json.loads(Path("reports/v3/tsutsui_lab/targeted_summary.json").read_text(encoding="utf-8"))
GORDON_SUM = json.loads(Path("reports/v3/gordon_lab/targeted_summary.json").read_text(encoding="utf-8"))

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
    "figure.facecolor": WHITE, "axes.facecolor": WHITE, "axes.edgecolor": INK, "axes.linewidth": 0.9,
    "font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans", "Helvetica", "Arial"],
    "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.titlesize": 10.8, "axes.titleweight": "bold", "axes.labelsize": 9.5,
    "xtick.labelsize": 8.8, "ytick.labelsize": 8.8,
})


def save_fig(fig: plt.Figure, name: str) -> None:
    p1 = OUT_DIR / name
    p2 = ARTIFACT_DIR / name
    fig.savefig(p1, dpi=220, facecolor=WHITE)
    shutil.copy2(p1, p2)
    plt.close(fig)
    print(f"Saved {name}")


def build_plates() -> None:
    top = [p for p in TOP500_MASTER if p["cohort"] == "top500_since2006"]

    # ---------------- PLATE 1: 20-Year Curve + v3 Efficiency + Lab Comparison + Landmark L3 Impact ----------------
    fig = plt.figure(figsize=(16.6, 9.8), dpi=220)
    gs = fig.add_gridspec(2, 2, hspace=0.48, wspace=0.42, top=0.86, bottom=0.09, left=0.12, right=0.96)
    fig.suptitle(
        "Lean v3 Entomology Audits: 20-Year Landmark Curve (Top 500, 2006–2026) & UC Berkeley / Stanford Lab Benchmarks",
        fontsize=14.2, fontweight="bold", color=INK, y=0.958,
    )
    fig.text(
        0.5, 0.914,
        "148,577 citations across Top-500 landmark papers (129–2,102 cit each) · 5.1× post-2020 Level 3 surge · ~85% Pro quota reduction · 15/15 (100%) blind traps caught",
        ha="center", fontsize=9.6, color=SLATE,
    )

    # Panel A: 20-Year Longitudinal L3 Curve
    axA = fig.add_subplot(gs[0, 0])
    eras = [("2006–2010", 2006, 2010), ("2011–2015", 2011, 2015), ("2016–2019", 2016, 2019), ("2020–2026", 2020, 2026)]
    elbls, epcts, ecounts, etots = [], [], [], []
    for lbl, lo, hi in eras:
        sub = [x for x in top if lo <= (x["publication_year"] or 0) <= hi]
        l3 = sum(1 for x in sub if x["final_triage_tier"] == "L3_misconduct")
        elbls.append(lbl); epcts.append(100.0 * l3 / max(1, len(sub))); ecounts.append(l3); etots.append(len(sub))
    x = np.arange(len(eras))
    bars = axA.bar(x, epcts, width=0.52, color=[SLATE, BLUE, BLUE, RED], edgecolor=INK, linewidth=0.7)
    axA.axvspan(2.5, 3.5, color=RED_LIGHT, alpha=0.38, zorder=0)
    for b, pct, c, n in zip(bars, epcts, ecounts, etots):
        axA.text(b.get_x() + b.get_width() / 2, pct + 0.14, f"{pct:.2f}%\n({c}/{n})", ha="center", va="bottom",
                 color=RED if pct > 2 else INK, fontweight="bold", fontsize=8.8)
    axA.text(1.0, 4.65, "2006–2019 Combined:\n0.79% L3 (3 / 378)", ha="center", va="top", color=BLUE, fontweight="bold", fontsize=8.5,
             bbox=dict(boxstyle="round,pad=0.3", facecolor=WHITE, edgecolor=BLUE, linewidth=0.8))
    axA.text(3.0, 5.25, "5.1× Post-2020 Jump!", ha="center", va="bottom", color=RED, fontweight="bold", fontsize=8.8)
    axA.set_xticks(x); axA.set_xticklabels(elbls, fontweight="bold")
    axA.set_ylim(0, 5.85)
    axA.set_ylabel("Level 3 Misconduct Indicator Rate (%)")
    axA.set_title("A. 20-Year Trajectory Across Top-500 Landmark Papers", loc="left", pad=10)
    axA.grid(axis="y", linestyle=":", color=GRID_GRAY); axA.set_axisbelow(True)
    axA.spines[["top", "right"]].set_visible(False)

    # Panel B: Targeted Lab Integrity vs. Field Baselines
    axB = fig.add_subplot(gs[0, 1])
    comp_lbls = [
        "Neil D. Tsutsui (UC Berkeley)\nCo-Authored (n=25)",
        "Tsutsui Lab + Trainees\nCombined (n=43)",
        "Deborah M. Gordon Lab\n+ Trainees (n=29)",
        "Top-500 Landmark Cohort\n2006–2026 (n=500)",
        "Post-2020 Entomology Avg\nv2 Waves 1–4 (n=1,000)",
    ]
    c_l3 = [0.0, 0.0, 0.0, 1.6, 4.2]
    c_l2 = [0.0, 4.7, 3.4, 5.4, 31.2]
    yb = np.arange(len(comp_lbls))
    axB.barh(yb, c_l3, color=RED, height=0.52, label="Level 3 Misconduct (%)")
    axB.barh(yb, c_l2, left=c_l3, color=BLUE, height=0.52, label="Level 2 Serious Error — Not Fraud (%)")
    for i, (a, b) in enumerate(zip(c_l3, c_l2)):
        axB.text(a + b + 0.9, i, f"{a:.1f}% L3 · {b:.1f}% L2s", ha="left", va="center", color=INK, fontweight="bold", fontsize=8.5)
    axB.set_yticks(yb); axB.set_yticklabels(comp_lbls, fontsize=8.6, fontweight="bold")
    axB.set_xlim(0, 52)
    axB.invert_yaxis()
    axB.set_xlabel("Share of Audited Empirical Papers (%)")
    axB.set_title("B. Targeted Berkeley / Stanford Labs vs. Entomology Baselines", loc="left", pad=10)
    axB.legend(loc="upper right", frameon=True, facecolor=WHITE, edgecolor=LIGHT_GRAY, fontsize=8.2)
    axB.spines[["top", "right"]].set_visible(False)

    # Panel C: Lean v3 Quota & Calibration Benchmark (All 3 v3 Runs)
    axC = fig.add_subplot(gs[1, 0])
    v3_lbls = ["v2 Baseline\n(1,040 papers)", "v3 Gordon Lab\n(46 papers)", "v3 Tsutsui Lab\n(64 papers)", "v3 Top-500\n(515 papers)"]
    pro_shares = [50.3, GORDON_SUM["token_efficiency"]["pro_share_pct"], TSUTSUI_SUM["token_efficiency"]["pro_share_pct"], TOP500_SUM["token_efficiency"]["pro_share_pct"]]
    xc = np.arange(len(v3_lbls))
    bC = axC.bar(xc, pro_shares, width=0.5, color=[SLATE, BLUE, BLUE, BLUE], edgecolor=INK, linewidth=0.7)
    for b, v in zip(bC, pro_shares):
        axC.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.1f}% Pro", ha="center", va="bottom",
                 color=INK if v > 20 else BLUE, fontweight="bold", fontsize=8.9)
    axC.text(2.0, 44.0, "v3 Token Savings & Recall:\n• ~83–87% fewer Pro/Neon calls\n• 63–70% smaller single-turn Tier 1\n• 15 / 15 (100%) blind traps caught!",
             ha="center", va="top", fontsize=8.4, color=INK,
             bbox=dict(boxstyle="round,pad=0.35", facecolor=BLUE_LIGHT, edgecolor=BLUE, linewidth=0.8))
    axC.set_xticks(xc); axC.set_xticklabels(v3_lbls, fontweight="bold")
    axC.set_ylim(0, 58)
    axC.set_ylabel("Share of Cohort Sent to Pro/Neon (%)")
    axC.set_title("C. Lean v3 Architecture Cuts Pro Quota Burn by ~85%", loc="left", pad=10)
    axC.spines[["top", "right"]].set_visible(False)

    # Panel D: All 8 Landmark Top-500 Level 3 Papers by Citations
    axD = fig.add_subplot(gs[1, 1])
    l3s = sorted([p for p in top if p["final_triage_tier"] == "L3_misconduct"], key=lambda a: -a["cited_by_count"])
    j_short = {"Arabian Journal of Chemistry": "Arabian J. Chemistry", "Journal of Insect Science": "J. Insect Science", "Journal of Pest Science": "J. Pest Science"}
    dlbls = [f"{j_short.get(p['journal'], p['journal'])} ({p['publication_year']})" for p in l3s]
    dcits = [p["cited_by_count"] for p in l3s]
    yd = np.arange(len(l3s))
    bD = axD.barh(yd, dcits, color=RED, height=0.58)
    short_tags = [
        "145/169 flat-% SDs + copy-tweak",
        "Non-PSD matrix (eig = -0.226)",
        "Impossible underdispersion + F",
        "Live =AVERAGE() fake replicates",
        "149/154 integer-% SD templates",
        "90° rotated 6-plant photo reuse",
        "1,103× ANOVA F mismatches",
        "RT-qPCR Excel digit splicing",
    ]
    for b, c, tag in zip(bD, dcits, short_tags):
        axD.text(c + 5, b.get_y() + b.get_height() / 2, f"{c} cit · {tag}", ha="left", va="center", color=INK, fontsize=8.0, fontweight="bold")
    axD.set_yticks(yd); axD.set_yticklabels(dlbls, fontsize=8.3, fontweight="bold")
    axD.set_xlim(0, 470)
    axD.invert_yaxis()
    axD.set_xlabel("OpenAlex Citations (Total = 1,405 Citations Across 8 Unretracted Papers)")
    axD.set_title("D. All 8 Unretracted Level 3 Papers in Top-500 (2006–2026)", loc="left", pad=10)
    axD.spines[["top", "right"]].set_visible(False)

    save_fig(fig, "v3_top500_fig1_20yr_landscape.png")

    # ---------------- PLATE 2: Visual & Mathematical Smoking Guns from Top-500 ----------------
    fig2 = plt.figure(figsize=(16.8, 10.4), dpi=220)
    gs2 = fig2.add_gridspec(2, 2, hspace=0.45, wspace=0.42, top=0.86, bottom=0.08, left=0.07, right=0.96)
    fig2.suptitle(
        "Primary-Verified Landmark Level 3 Proofs Caught by Lean v3 (Top-500 Entomology, 2006–2026)",
        fontsize=14.4, fontweight="bold", color=INK, y=0.958,
    )
    fig2.text(
        0.5, 0.916,
        "Unretracted high-citation papers in Nature Communications (261 & 175 cit), Journal of Pest Science (219 cit), and Horticulture Research (139 cit)",
        ha="center", fontsize=9.6, color=SLATE,
    )

    # Panel A: Horticulture Research 2020 — Fig 3a (bottom 3 rows rotated 90 deg CW!) vs Fig 5b
    ax1 = fig2.add_subplot(gs2[0, 0])
    ax1.axis("off")
    ax1.set_title(
        "A. '(E)-Nerolidol... defenses in tea plants' (Horticulture Research 2020 · 139 cit)\nFig. 3a Bottom 6 Plants Rotated 90° Clockwise = Published Fig. 5b!",
        loc="left", color=RED, fontsize=9.6, pad=8,
    )
    im3 = Image.open("data/v2/wave1/papers/10.1038_s41438-020-0275-7/processed/main_img3.png").convert("RGB")
    im5 = Image.open("data/v2/wave1/papers/10.1038_s41438-020-0275-7/processed/main_img5.png").convert("RGB")
    w3, h3 = im3.size
    # Crop the bottom 3 plant rows (opr3, oeL1, oeL2) of Fig 3a and rotate 90° clockwise to align directly with Fig 5b!
    crop3 = im3.crop((int(w3 * 0.21), int(h3 * 0.145), int(w3 * 0.56), int(h3 * 0.405))).rotate(-90, expand=True)
    w5, h5 = im5.size
    crop5 = im5.crop((int(w5 * 0.03), int(h5 * 0.24), int(w5 * 0.42), int(h5 * 0.65)))
    ia1 = ax1.inset_axes([0.02, 0.20, 0.45, 0.74])
    ia2 = ax1.inset_axes([0.52, 0.20, 0.45, 0.74])
    ia1.imshow(crop3); ia1.set_xticks([]); ia1.set_yticks([])
    ia2.imshow(crop5); ia2.set_xticks([]); ia2.set_yticks([])
    for sp in ia1.spines.values(): sp.set_edgecolor(RED); sp.set_linewidth(1.8)
    for sp in ia2.spines.values(): sp.set_edgecolor(RED); sp.set_linewidth(1.8)
    ia1.set_xlabel("Fig. 3a (opr3/oeL1/oeL2, Rotated 90° CW)", fontsize=8.0, fontweight="bold", color=INK)
    ia2.set_xlabel("Published Fig. 5b (Relabeled WT/pL1-1/pL2-5!)", fontsize=8.0, fontweight="bold", color=RED)
    ax1.text(
        0.5, 0.01,
        "All 6 Arabidopsis rosettes match leaf-for-leaf across two distinct genetic experiments\n(overexpression lines in Fig. 3a vs. promoter-GUS lines in Fig. 5b).",
        ha="center", va="bottom", fontsize=8.0, color=INK,
        bbox=dict(boxstyle="round,pad=0.30", facecolor=RED_LIGHT, edgecolor=RED, linewidth=0.8),
    )

    # Panel B: Nature Communications 2022 (175 cit) — Silkworm Pan-Genome Live =AVERAGE() Fabricated Replicates
    ax2 = fig2.add_subplot(gs2[0, 1])
    b_cats = ["Published Fig. 7b\n(With Live =AVERAGE()\nFake 'Sample 3')", "True Real Replicates\n(Removing Fabricated\nSample 3 Formula)"]
    p_vals = [0.0023, 0.0575]
    bars2 = ax2.bar(b_cats, p_vals, width=0.45, color=[RED, BLUE], edgecolor=INK, linewidth=0.8)
    ax2.axhline(0.05, color=INK, linestyle="--", linewidth=1.3, label="Significance Threshold (p = 0.05)")
    ax2.text(0, 0.0048, "p = 0.0023 (**)\nReported Significant!", ha="center", va="bottom", color=RED, fontweight="bold", fontsize=8.8)
    ax2.text(1, 0.0595, "p = 0.0575 (n.s.)\nNOT Significant!", ha="center", va="bottom", color=BLUE, fontweight="bold", fontsize=8.8)
    ax2.set_ylim(0, 0.082)
    ax2.set_ylabel("Two-Tailed p-Value (6-Hour Assay)")
    ax2.set_title(
        "B. 'High-resolution silkworm pan-genome...' (Nature Comm. 2022 · 175 cit)\nFake Excel =AVERAGE() Replicates Flip Significance + 3.8× Shrunken Bar",
        loc="left", color=RED, fontsize=9.6, pad=8,
    )
    ax2.legend(loc="upper left", frameon=True, facecolor=WHITE, edgecolor=LIGHT_GRAY, fontsize=8.1)
    ax2.text(
        0.03, 0.62,
        "Plus Fig. 7f WT bar plotted at ~0.117\nvs. Source Data mean 0.442 (3.8× lower!),\ninflating fold-change from 2.3× → 8.5×.",
        transform=ax2.transAxes, ha="left", va="top", fontsize=8.0, color=INK,
        bbox=dict(boxstyle="round,pad=0.30", facecolor=RED_LIGHT, edgecolor=RED, linewidth=0.8),
    )
    ax2.spines[["top", "right"]].set_visible(False)

    # Panel C: Nature Communications 2017 (261 cit) — Constant-% SD Template Coverage
    ax3 = fig2.add_subplot(gs2[1, 0])
    c_cats = ["Template-Generated\nConstant-% SD Cells\n(20 of 23 Columns)", "Remaining Cells\n(Manual Round-Number\nTweaks)"]
    c_vals = [145, 24]
    ax3.bar(c_cats, c_vals, width=0.45, color=[RED, SLATE], edgecolor=INK, linewidth=0.8)
    ax3.text(0, 148, "145 / 169 cells\n(85.8% Exact Formula!)", ha="center", va="bottom", color=RED, fontweight="bold", fontsize=8.8)
    ax3.text(1, 27, "24 / 169 cells\n(14.2%)", ha="center", va="bottom", color=INK, fontweight="bold", fontsize=8.8)
    ax3.set_ylim(0, 185)
    ax3.set_ylabel("Numeric Cells in Supplementary Tables 1–6")
    ax3.set_title(
        "C. 'Jasmonate response decay...' (Nature Comm. 2017 · 261 cit)\n145/169 Cells Follow Synthetic SD Formulas + Table 2→5 Copy-Tweak",
        loc="left", color=RED, fontsize=9.6, pad=8,
    )
    ax3.text(
        0.97, 0.85,
        "5 of 7 glucosinolate rows copied\nfrom Supp. Table 2 (16-day leaves)\ninto Supp. Table 5 (14-day leaves)\nwith live 20% SD recalculation.",
        transform=ax3.transAxes, ha="right", va="top", fontsize=8.1, color=INK,
        bbox=dict(boxstyle="round,pad=0.32", facecolor=RED_LIGHT, edgecolor=RED, linewidth=0.8),
    )
    ax3.spines[["top", "right"]].set_visible(False)

    # Panel D: Journal of Pest Science 2013 (219 cit) — Non-PSD Correlation Matrix (min eigenvalue = -0.226)
    ax4 = fig2.add_subplot(gs2[1, 1])
    d_cats = ["Valid Real Correlation\nMatrix (Minimum\nAllowed Eigenvalue)", "Published Table 4\nCorrelation Matrix\n(4 Cells Edited!)"]
    d_vals = [0.0, -0.226]
    ax4.bar(d_cats, d_vals, width=0.45, color=[BLUE, RED], edgecolor=INK, linewidth=0.8)
    ax4.axhline(0.0, color=INK, linewidth=1.3)
    ax4.text(0, 0.015, "≥ 0.000\n(Geometrically Valid)", ha="center", va="bottom", color=BLUE, fontweight="bold", fontsize=8.8)
    ax4.text(1, -0.238, "−0.226 (!)\nMathematically Impossible!", ha="center", va="top", color=RED, fontweight="bold", fontsize=8.8)
    ax4.set_ylim(-0.30, 0.08)
    ax4.set_ylabel("Smallest Matrix Eigenvalue")
    ax4.set_title(
        "D. 'Field resistance of Spodoptera litura...' (J. Pest Sci. 2013 · 219 cit)\nTargeted Alteration of 4 Table Cells Breaks Matrix Geometry",
        loc="left", color=RED, fontsize=9.6, pad=8,
    )
    ax4.text(
        0.04, 0.28,
        "Leading digits lowered on 3 true correlations;\nheadline Methomyl–Abamectin correlation\nassigned impossible p = 0.034 + duplicated row.",
        transform=ax4.transAxes, ha="left", va="bottom", fontsize=8.1, color=INK,
        bbox=dict(boxstyle="round,pad=0.32", facecolor=RED_LIGHT, edgecolor=RED, linewidth=0.8),
    )
    ax4.spines[["top", "right"]].set_visible(False)

    save_fig(fig2, "v3_top500_fig2_l3_smoking_guns.png")


def export_csvs() -> None:
    cols = ["cohort", "opaque_id", "final_triage_tier", "adjudicated_by", "paper_title", "journal", "publication_year", "cited_by_count", "doi", "paper_url", "executive_summary"]
    for name, rows in [("top500_2006_registry.csv", TOP500_MASTER), ("tsutsui_lab_registry.csv", TSUTSUI_MASTER)]:
        p = OUT_DIR / name
        with p.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for r in rows:
                w.writerow({k: r.get(k, "") for k in cols})
        print(f"Saved {p} ({len(rows)} rows)")


def build_dashboard_html() -> str:
    top500_emp = [p for p in TOP500_MASTER if p["cohort"] == "top500_since2006"]
    top_l3 = sorted([p for p in top500_emp if p["final_triage_tier"] == "L3_misconduct"], key=lambda x: -x["cited_by_count"])
    top_l2s = sorted([p for p in top500_emp if p["final_triage_tier"] == "L2_serious"], key=lambda x: -x["cited_by_count"])[:15]
    tsutsui_l2s = [p for p in TSUTSUI_MASTER if p["cohort"] != "synthetic_control" and p["final_triage_tier"] in {"L3_misconduct", "L2_serious"}]

    def pack_case(p: dict[str, Any], study_tag: str) -> dict[str, Any]:
        fs = [f for f in sorted(p.get("confirmed_findings", []), key=lambda x: -x.get("severity", 0)) if f.get("severity", 0) >= 2][:3]
        return {
            "study": study_tag,
            "oid": p["opaque_id"],
            "cohort": p["cohort"],
            "tier": p["final_triage_tier"],
            "title": p["paper_title"],
            "journal": p["journal"],
            "year": p["publication_year"],
            "cit": p["cited_by_count"],
            "doi": p["doi"],
            "url": p["paper_url"],
            "summary": p["executive_summary"],
            "by": p["adjudicated_by"],
            "findings": [
                {
                    "sev": f.get("severity", 2),
                    "domain": f.get("domain", ""),
                    "headline": f.get("headline", ""),
                    "explainer": f.get("plain_english_method_explainer", ""),
                    "claimed": f.get("what_they_claimed", ""),
                    "breaks": f.get("why_it_breaks", ""),
                    "implies": f.get("what_violation_implies", ""),
                    "vs": f.get("honest_error_vs_misconduct", ""),
                    "quote": (f.get("verbatim_quote", "") or "")[:320],
                    "loc": f.get("location", ""),
                    "method": (f.get("verification_method", "") or "")[:300],
                }
                for f in fs
            ],
        }

    cases = (
        [pack_case(p, "Top-500 (2006–2026)") for p in top_l3]
        + [pack_case(p, "Top-500 (2006–2026)") for p in top_l2s]
        + [pack_case(p, "Neil Tsutsui Lab") for p in tsutsui_l2s]
    )

    registry = []
    for study, data in [("Top-500 (2006–2026)", TOP500_MASTER), ("Neil Tsutsui Lab", TSUTSUI_MASTER)]:
        for p in data:
            registry.append({
                "s": study, "oid": p["opaque_id"], "c": p["cohort"], "t": p["final_triage_tier"],
                "by": p["adjudicated_by"], "title": p["paper_title"], "j": p["journal"],
                "yr": p["publication_year"], "cit": p["cited_by_count"], "url": p["paper_url"],
                "sum": (p.get("executive_summary") or "")[:440],
                "hl": [f.get("headline", "") for f in p.get("confirmed_findings", []) if f.get("severity", 0) >= 2][:2],
            })

    era_data = []
    for lbl, lo, hi in [("2006–2010", 2006, 2010), ("2011–2015", 2011, 2015), ("2016–2019", 2016, 2019), ("2020–2026", 2020, 2026)]:
        sub = [x for x in top500_emp if lo <= (x["publication_year"] or 0) <= hi]
        l3 = sum(1 for x in sub if x["final_triage_tier"] == "L3_misconduct")
        l2s = sum(1 for x in sub if x["final_triage_tier"] == "L2_serious")
        era_data.append({"era": lbl, "n": len(sub), "l3": l3, "l3_pct": round(100 * l3 / max(1, len(sub)), 2), "l2s": l2s, "l2s_pct": round(100 * l2s / max(1, len(sub)), 1)})

    payload = json.dumps({"eras": era_data, "cases": cases, "registry": registry, "top_sum": TOP500_SUM, "ts_sum": TSUTSUI_SUM}, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Entomology Integrity Audit (Lean v3) — Top 500 Since 2006 &amp; Neil Tsutsui (UC Berkeley) Lab</title>
<script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
<style>
  :root, [data-theme="light"] {{
    --paper:#ffffff; --surface:#f8fafc; --ink:#0f172a; --ink-muted:#475569; --ink-subtle:#64748b;
    --rule:#cbd5e1; --rule-strong:#0f172a; --red:#b91c1c; --red-bg:#fef2f2; --red-border:#fca5a5;
    --blue:#1d4ed8; --blue-bg:#eff6ff; --blue-border:#93c5fd; --neutral-bar:#cbd5e1;
  }}
  [data-theme="dark"] {{
    --paper:#0b0f19; --surface:#111827; --ink:#f8fafc; --ink-muted:#cbd5e1; --ink-subtle:#94a3b8;
    --rule:#334155; --rule-strong:#e2e8f0; --red:#ef4444; --red-bg:rgba(239,68,68,.13); --red-border:rgba(239,68,68,.45);
    --blue:#3b82f6; --blue-bg:rgba(59,130,246,.15); --blue-border:rgba(59,130,246,.45); --neutral-bar:#334155;
  }}
  * {{ box-sizing:border-box; }}
  body {{ background:var(--paper); color:var(--ink); font-family:system-ui,-apple-system,sans-serif; font-size:13.5px; line-height:1.56; margin:0; }}
  .serif {{ font-family:Georgia,"Times New Roman",serif; }}
  .mono {{ font-family:ui-monospace,Menlo,Consolas,monospace; }}
  .rule-top-heavy {{ border-top:2.5px solid var(--rule-strong); }}
  .rule-bottom {{ border-bottom:1px solid var(--rule); }}
  .panel {{ background:var(--paper); border:1px solid var(--rule); }}
  .callout-red {{ background:var(--red-bg); border-left:3px solid var(--red); }}
  .callout-blue {{ background:var(--blue-bg); border-left:3px solid var(--blue); }}
  .nav-tab {{ padding:10px 14px; font-size:13px; font-weight:600; color:var(--ink-muted); border-bottom:2.5px solid transparent; cursor:pointer; background:transparent; }}
  .nav-tab.active {{ color:var(--ink); border-bottom-color:var(--blue); }}
  .pill-red {{ color:var(--red); background:var(--red-bg); border:1px solid var(--red-border); }}
  .pill-blue {{ color:var(--blue); background:var(--blue-bg); border:1px solid var(--blue-border); }}
  .pill-ink {{ color:var(--ink); background:var(--surface); border:1px solid var(--rule); }}
  .ctrl {{ background:var(--paper); color:var(--ink); border:1px solid var(--rule); padding:6px 10px; font-size:12.8px; outline:none; }}
  a {{ color:var(--blue); text-decoration:none; }} a:hover {{ text-decoration:underline; }}
  @media print {{ .no-print {{ display:none !important; }} body {{ background:#fff !important; color:#000 !important; }} }}
</style>
</head>
<body class="py-6 px-4 md:px-8">
<div class="max-w-6xl mx-auto space-y-6">
  <header class="rule-top-heavy pt-4 pb-4 rule-bottom">
    <div class="flex flex-col md:flex-row md:items-start md:justify-between gap-4">
      <div class="space-y-1.5">
        <div class="flex flex-wrap items-center gap-2 text-xs font-bold uppercase tracking-wider">
          <span style="color:var(--red)">SCIENTIFIC INTEGRITY AUDIT</span><span>·</span>
          <span style="color:var(--blue)">LEAN v3 PIPELINE (~85% LESS PRO QUOTA)</span><span>·</span>
          <span style="color:var(--ink-muted)">579 PAPERS AUDITED BLIND</span>
        </div>
        <h1 class="serif text-2xl md:text-3xl font-bold">Top 500 Entomology Papers Since 2006 &amp; Neil D. Tsutsui (UC Berkeley) Lab</h1>
        <p class="text-sm max-w-3xl" style="color:var(--ink-muted)">
          Two triple-blind audits run on our upgraded v3 pipeline (Tier 0 v4 + single-turn trimmed Flash Tier 1 + Flash Tier 2A + Pro L3-only Tier 2B):
          <strong>500 landmark empirical papers (2006–2026; 148,577 citations)</strong> plus 15 controls, and <strong>Neil D. Tsutsui's UC Berkeley lab (43 empirical papers)</strong> plus 16 matched peers and 5 synthetic traps.
        </p>
      </div>
      <div class="flex flex-wrap gap-2 shrink-0 no-print">
        <button id="theme-btn" onclick="toggleTheme()" class="ctrl font-semibold cursor-pointer">Dark Mode</button>
        <button onclick="exportCSV()" class="ctrl font-semibold cursor-pointer" style="border-color:var(--ink)">Export CSV (579)</button>
        <button onclick="window.print()" class="ctrl font-semibold cursor-pointer" style="background:var(--ink);color:var(--paper);border-color:var(--ink)">Print / Save PDF</button>
      </div>
    </div>
  </header>

  <nav class="flex flex-wrap gap-1 rule-bottom no-print">
    <button class="nav-tab active" data-tab="overview" onclick="switchTab('overview')">1. Executive Overview &amp; 20-Year Curve</button>
    <button class="nav-tab" data-tab="cases" onclick="switchTab('cases')">2. Plain-English Case Files (8 Landmark L3 + Top L2s)</button>
    <button class="nav-tab" data-tab="tsutsui" onclick="switchTab('tsutsui')">3. Neil Tsutsui (UC Berkeley) Lab Breakdown</button>
    <button class="nav-tab" data-tab="registry" onclick="switchTab('registry')">4. Complete 579-Paper Registry</button>
  </nav>

  <section id="tab-overview" class="space-y-6">
    <div class="grid grid-cols-2 lg:grid-cols-5 border" style="border-color:var(--rule)">
      <div class="p-4 border-b lg:border-b-0 border-r" style="border-color:var(--rule)">
        <div class="text-xs font-bold uppercase" style="color:var(--ink-muted)">Top-500 L3 Rate</div>
        <div class="serif text-3xl font-bold mt-1" style="color:var(--red)">1.6%</div>
        <div class="text-xs mt-1" style="color:var(--ink-subtle)"><strong>8 / 500</strong> landmark papers<br/>(1,405 citations combined)</div>
      </div>
      <div class="p-4 border-b lg:border-b-0 lg:border-r" style="border-color:var(--rule)">
        <div class="text-xs font-bold uppercase" style="color:var(--ink-muted)">Post-2020 L3 Jump</div>
        <div class="serif text-3xl font-bold mt-1" style="color:var(--red)">5.1×</div>
        <div class="text-xs mt-1" style="color:var(--ink-subtle)"><strong>4.10%</strong> (2020–26) vs<br/><strong>0.79%</strong> (2006–2019)</div>
      </div>
      <div class="p-4 border-b lg:border-b-0 border-r" style="border-color:var(--rule)">
        <div class="text-xs font-bold uppercase" style="color:var(--ink-muted)">Top-500 Serious L2</div>
        <div class="serif text-3xl font-bold mt-1" style="color:var(--blue)">5.4%</div>
        <div class="text-xs mt-1" style="color:var(--ink-subtle)"><strong>27 / 500</strong> landmark papers<br/>(honest errors ≠ fraud)</div>
      </div>
      <div class="p-4 border-b lg:border-b-0 lg:border-r" style="border-color:var(--rule)">
        <div class="text-xs font-bold uppercase" style="color:var(--ink-muted)">Tsutsui Lab L3 Rate</div>
        <div class="serif text-3xl font-bold mt-1" style="color:var(--ink)">0.0%</div>
        <div class="text-xs mt-1" style="color:var(--ink-subtle)"><strong>0/25</strong> Tsutsui (0 L2s) ·<br/><strong>0/18</strong> trainees (2 L2s)</div>
      </div>
      <div class="p-4">
        <div class="text-xs font-bold uppercase" style="color:var(--ink-muted)">v3 Pro Quota Saved</div>
        <div class="serif text-3xl font-bold mt-1" style="color:var(--blue)">~85%</div>
        <div class="text-xs mt-1" style="color:var(--ink-subtle)">Only <strong>8.7%</strong> / <strong>6.2%</strong> sent to Pro;<br/><strong>10/10 (100%)</strong> traps caught</div>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div class="panel p-5">
        <div class="text-xs font-bold uppercase mb-1" style="color:var(--ink-muted)">20-Year Trajectory (Top 500 Landmark Papers, 148,577 Citations)</div>
        <h2 class="serif text-base font-bold mb-3">Level 3 Misconduct Indicators Jump 5.1× After 2020</h2>
        <div id="era-chart"></div>
      </div>
      <div class="panel p-5 space-y-3">
        <div class="text-xs font-bold uppercase" style="color:var(--ink-muted)">Key Scientific Takeaways (Plain English)</div>
        <h2 class="serif text-base font-bold">What 20 Years of Landmark Entomology Reveals</h2>
        <ol class="list-decimal pl-5 space-y-2 text-xs">
          <li><strong>The Post-2020 Misconduct Spike Is Real, Not a Sampling Artifact:</strong> Across the 500 highest-cited open-access empirical entomology papers since 2006 (129–2,102 citations each), Level 3 misconduct indicators were rare from 2006–2019 (<strong>0.79%</strong>; 0% in 2006–2010), then jumped <strong>5.1×</strong> to <strong>4.10%</strong> in 2020–2026 — replicating our 1,000-paper v2 rate (4.20%) to within 0.1 percentage points!</li>
          <li><strong>Prestige Alone Does Not Guarantee Immunity:</strong> Three of the 8 landmark Level 3 papers appeared in <em>Nature</em> (2023, 130 cit) and <em>Nature Communications</em> (2017, 261 cit; 2022, 175 cit), plus <em>Horticulture Research</em> (2020, 139 cit) where all 6 <em>Arabidopsis</em> plants in Fig. 3a were rotated 90° clockwise and reused as a different experiment in Fig. 5b!</li>
          <li><strong>Top Academic Social-Insect Labs Benchmark Extremely Clean:</strong> Blinded head-to-head against matched peers, <strong>Neil D. Tsutsui's UC Berkeley lab</strong> (0/25 Tsutsui L3 &amp; 0/25 L2s; 0/18 trainees L3 &amp; 2/18 honest L2s) and <strong>Deborah M. Gordon's Stanford lab</strong> (0/29 L3 &amp; 1/29 honest L2s) both recorded zero misconduct indicators while 100% of hidden synthetic traps were caught blind.</li>
          <li><strong>Lean v3 Cuts Pro Quota Burn by ~85% With Zero L3 Recall Loss:</strong> Single-turn trimmed Flash Tier 1 + Flash Tier 2A + Pro L3-only Tier 2B audited all 515 Top-500 papers in 36m 52s AI runtime using only 45 Pro calls (8.7%), catching 5/5 synthetic traps AND discovering the 90°-rotated photo that v2 missed!</li>
        </ol>
      </div>
    </div>
  </section>

  <section id="tab-cases" class="hidden space-y-5">
    <div class="panel p-4 flex flex-wrap gap-2 items-center justify-between">
      <div>
        <h2 class="serif text-lg font-bold">Plain-English Case Files — Full Paper Titles &amp; Zero-Jargon Explanations</h2>
        <p class="text-xs" style="color:var(--ink-muted)">All 8 Landmark Level 3 papers + Top 15 Landmark Level 2 Serious + Tsutsui Lab L2 Serious findings.</p>
      </div>
      <div class="flex flex-wrap gap-2">
        <button onclick="setCF('all')" class="ctrl font-semibold cursor-pointer">All Cases</button>
        <button onclick="setCF('L3_misconduct')" class="ctrl font-semibold cursor-pointer" style="color:var(--red);border-color:var(--red-border)">All 8 Landmark L3</button>
        <button onclick="setCF('L2_serious')" class="ctrl font-semibold cursor-pointer" style="color:var(--blue);border-color:var(--blue-border)">Level 2 Serious (Not Fraud)</button>
      </div>
    </div>
    <div id="cases-box" class="space-y-5"></div>
  </section>

  <section id="tab-tsutsui" class="hidden space-y-5">
    <div class="panel p-5 space-y-4">
      <div>
        <div class="text-xs font-bold uppercase" style="color:var(--blue)">Targeted Triple-Blind Lab Audit (UC Berkeley)</div>
        <h2 class="serif text-lg font-bold">Neil D. Tsutsui Lab &amp; UC Berkeley Trainees (n = 64 Blinded Papers)</h2>
        <p class="text-xs mt-1" style="color:var(--ink-muted)">25 open-access empirical articles co-authored by Neil D. Tsutsui + 18 independent empirical articles by his UC Berkeley trainees + 16 matched peer social-insect controls + 5 un-watermarked synthetic traps (all 5/5 caught blind!).</p>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-4 gap-3 text-xs">
        <div class="callout-blue p-3"><div class="font-bold">Tsutsui Co-Authored (n=25)</div><div class="serif text-2xl font-bold mt-1">0 L3 · 0 L2s</div><div style="color:var(--ink-subtle)">23 clean/hygiene, 2 minor limitations</div></div>
        <div class="callout-blue p-3"><div class="font-bold">Berkeley Trainees (n=18)</div><div class="serif text-2xl font-bold mt-1">0 L3 · 2 L2s</div><div style="color:var(--ink-subtle)">2 honest statistical/arithmetic errors (2010, 2019)</div></div>
        <div class="callout-blue p-3"><div class="font-bold">Matched Peer Controls (n=16)</div><div class="serif text-2xl font-bold mt-1">0 L3 · 0 L2s</div><div style="color:var(--ink-subtle)">14 clean/hygiene, 2 minor limitations</div></div>
        <div class="callout-red p-3"><div class="font-bold">Hidden Synthetic Traps (n=5)</div><div class="serif text-2xl font-bold mt-1">5 / 5 Caught</div><div style="color:var(--ink-subtle)">3 L3 + 2 L2s caught at exact severity</div></div>
      </div>
      <div class="overflow-x-auto">
        <table class="w-full text-left border-collapse text-xs">
          <thead><tr class="rule-bottom" style="background:var(--surface)"><th class="p-2">Group</th><th class="p-2">Full Paper Title (Clickable DOI)</th><th class="p-2">Journal (Year)</th><th class="p-2 text-right">Cit</th><th class="p-2">Verdict</th></tr></thead>
          <tbody id="tsutsui-tbody"></tbody>
        </table>
      </div>
    </div>
  </section>

  <section id="tab-registry" class="hidden space-y-4">
    <div class="panel p-4 flex flex-wrap gap-2 items-center">
      <input id="rq" type="text" placeholder="Search title, journal, DOI, or finding across all 579 papers..." class="ctrl flex-1 min-w-[240px]" oninput="rPage=1;renderReg()" />
      <select id="rs" class="ctrl" onchange="rPage=1;renderReg()">
        <option value="all">Both Studies (579)</option>
        <option value="Top-500 (2006–2026)">Top-500 Since 2006 (515)</option>
        <option value="Neil Tsutsui Lab">Neil Tsutsui Lab (64)</option>
      </select>
      <select id="rt" class="ctrl" onchange="rPage=1;renderReg()">
        <option value="all">All Verdicts</option>
        <option value="L3_misconduct">Level 3 Misconduct</option>
        <option value="L2_serious">Level 2 Serious (Not Fraud)</option>
        <option value="L2_minor">Level 2 Minor</option>
        <option value="clean_hyg">Clean / Minor Hygiene</option>
      </select>
    </div>
    <div class="flex justify-between items-center text-xs" style="color:var(--ink-muted)">
      <span id="r-stat"></span>
      <div class="flex gap-2 items-center">
        <button onclick="if(rPage>1){{rPage--;renderReg()}}" class="ctrl cursor-pointer">← Prev</button>
        <span id="r-pg" class="font-semibold"></span>
        <button onclick="rPage++;renderReg()" class="ctrl cursor-pointer">Next →</button>
      </div>
    </div>
    <div class="panel overflow-x-auto">
      <table class="w-full text-left border-collapse text-xs">
        <thead><tr class="rule-bottom" style="background:var(--surface)"><th class="p-2.5">Full Paper Title &amp; Journal</th><th class="p-2.5">Study</th><th class="p-2.5">Year</th><th class="p-2.5 text-right">Cit</th><th class="p-2.5">Verdict</th><th class="p-2.5">DOI</th></tr></thead>
        <tbody id="r-tbody"></tbody>
      </table>
    </div>
  </section>

  <footer class="pt-4 pb-8 rule-bottom text-xs flex flex-wrap justify-between gap-2" style="color:var(--ink-subtle)">
    <div>Bibliographic metadata &amp; open-access links via <a href="https://openalex.org" target="_blank" rel="noopener">OpenAlex</a> · Retraction data via Crossref Retraction Watch.</div>
    <div>Level 3 denotes objective documentary integrity indicators warranting formal editorial review, not legal adjudication.</div>
  </footer>
</div>

<script id="v3-data" type="application/json">{payload}</script>
<script>
const D = JSON.parse(document.getElementById('v3-data').textContent);
let cfTier = 'all', rPage = 1;
const esc = s => String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
function toggleTheme(){{const r=document.documentElement;const n=r.getAttribute('data-theme')==='dark'?'light':'dark';r.setAttribute('data-theme',n);document.getElementById('theme-btn').textContent=n==='dark'?'Clean White PDF':'Dark Mode';}}
function switchTab(t){{['overview','cases','tsutsui','registry'].forEach(k=>document.getElementById('tab-'+k).classList.toggle('hidden',k!==t));document.querySelectorAll('.nav-tab').forEach(b=>b.classList.toggle('active',b.dataset.tab===t));}}
function badge(t){{
  if(t==='L3_misconduct') return '<span class="pill-red px-2 py-0.5 font-bold text-[11px] uppercase whitespace-nowrap">Level 3 · Misconduct</span>';
  if(t==='L2_serious') return '<span class="pill-blue px-2 py-0.5 font-bold text-[11px] uppercase whitespace-nowrap">Level 2 · Serious Error</span>';
  if(t==='L2_minor') return '<span class="pill-ink px-2 py-0.5 text-[11px] whitespace-nowrap">Level 2 · Minor</span>';
  return '<span class="pill-ink px-2 py-0.5 text-[11px] whitespace-nowrap" style="opacity:.75">'+(t==='clean'?'Clean':'Minor Hygiene')+'</span>';
}}
function renderEras(){{
  const maxP = 4.6;
  document.getElementById('era-chart').innerHTML = `<div class="grid grid-cols-4 gap-3 items-end h-44 pt-5 pb-1 border-b" style="border-color:var(--rule)">` + D.eras.map(e => {{
    const h = Math.max(6, (e.l3_pct / maxP) * 100);
    const col = e.era === '2020–2026' ? 'var(--red)' : (e.l3 > 0 ? 'var(--blue)' : 'var(--ink-subtle)');
    return `<div class="flex flex-col items-center h-full justify-end">
      <div class="text-xs font-bold" style="color:${{col}}">${{e.l3_pct.toFixed(2)}}%</div>
      <div class="text-[10.5px] mb-1" style="color:var(--ink-subtle)">(${{e.l3}}/${{e.n}})</div>
      <div class="w-12" style="height:${{h}}%;background:${{col}}"></div>
    </div>`;
  }}).join('') + `</div><div class="grid grid-cols-4 gap-3 text-center text-xs font-bold mt-1.5">` + D.eras.map(e => `<div>${{e.era}}</div>`).join('') + `</div>`;
}}
function setCF(t){{cfTier=t;renderCases();}}
function renderCases(){{
  const list = D.cases.filter(c => cfTier==='all' || c.tier===cfTier);
  document.getElementById('cases-box').innerHTML = list.map(c => `<article class="panel p-5 space-y-3" style="border-top:3px solid ${{c.tier==='L3_misconduct'?'var(--red)':'var(--blue)'}}">
    <div class="space-y-1 pb-2 rule-bottom">
      <div class="flex flex-wrap gap-2 items-center">${{badge(c.tier)}} <span class="pill-ink px-2 py-0.5 text-[11px] font-semibold">${{esc(c.study)}}</span> <span class="text-xs font-semibold" style="color:var(--ink-muted)">${{esc(c.journal)}} (${{c.year}}) · ${{c.cit.toLocaleString()}} cit</span></div>
      <h3 class="serif text-base font-bold"><a href="${{esc(c.url)}}" target="_blank" style="color:var(--ink)">${{esc(c.title)}}</a></h3>
      <div class="text-xs mono"><a href="${{esc(c.url)}}" target="_blank">${{esc(c.url)}}</a> · Adjudicated by ${{esc(c.by)}}</div>
    </div>
    <p class="text-xs">${{esc(c.summary)}}</p>
    <div class="space-y-2.5">${{c.findings.map(f => `<div class="p-3.5 ${{f.sev===3?'callout-red':'callout-blue'}} space-y-1.5 text-xs">
      <div class="font-bold" style="color:${{f.sev===3?'var(--red)':'var(--blue)'}}">${{esc(f.headline)}}</div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
        <div><strong>Plain-English Method Explainer:</strong> ${{esc(f.explainer)}}</div>
        <div class="space-y-1"><div><strong>Claimed:</strong> ${{esc(f.claimed)}}</div><div><strong>Why It Breaks:</strong> ${{esc(f.breaks)}}</div><div><strong>Implication:</strong> ${{esc(f.implies)}}</div></div>
      </div>
      <details class="text-[11.5px]"><summary class="cursor-pointer font-semibold" style="color:var(--ink-muted)">Verbatim Quote &amp; Verification</summary>
        <div class="mt-1.5 p-2 border" style="border-color:var(--rule);background:var(--paper)"><div><strong>Location:</strong> ${{esc(f.loc)}}</div><div><strong>Quote:</strong> <span class="mono">"${{esc(f.quote)}}"</span></div><div><strong>Verification:</strong> ${{esc(f.method)}}</div></div>
      </details>
    </div>`).join('')}}</div>
  </article>`).join('');
}}
function renderTsutsui(){{
  const rows = D.registry.filter(r => r.s === 'Neil Tsutsui Lab').sort((a,b) => a.c.localeCompare(b.c) || (b.cit - a.cit));
  document.getElementById('tsutsui-tbody').innerHTML = rows.map(r => `<tr class="rule-bottom">
    <td class="p-2 whitespace-nowrap font-semibold">${{esc(r.c)}}</td>
    <td class="p-2"><a href="${{esc(r.url)}}" target="_blank" style="color:var(--ink)" class="font-semibold">${{esc(r.title)}}</a></td>
    <td class="p-2 whitespace-nowrap">${{esc(r.j)}} (${{r.yr}})</td>
    <td class="p-2 text-right font-semibold">${{r.cit}}</td>
    <td class="p-2 whitespace-nowrap">${{badge(r.t)}}</td>
  </tr>`).join('');
}}
function renderReg(){{
  const q=(document.getElementById('rq').value||'').toLowerCase().trim(), s=document.getElementById('rs').value, t=document.getElementById('rt').value;
  const rank={{L3_misconduct:0,L2_serious:1,L2_minor:2,minor_hygiene:3,clean:4}};
  const rows = D.registry.filter(r => {{
    if(s!=='all' && r.s!==s) return false;
    if(t==='clean_hyg'){{if(r.t!=='clean'&&r.t!=='minor_hygiene') return false;}} else if(t!=='all'&&r.t!==t) return false;
    if(q && !(r.title+' '+r.j+' '+r.url+' '+r.sum).toLowerCase().includes(q)) return false;
    return true;
  }}).sort((a,b)=>(rank[a.t]-rank[b.t])||(b.cit-a.cit));
  const maxP=Math.max(1,Math.ceil(rows.length/50)); if(rPage>maxP) rPage=maxP;
  const sl=rows.slice((rPage-1)*50, rPage*50);
  document.getElementById('r-stat').textContent=`Showing ${{sl.length}} of ${{rows.length}} papers`;
  document.getElementById('r-pg').textContent=`Page ${{rPage}} / ${{maxP}}`;
  document.getElementById('r-tbody').innerHTML = sl.map(r => `<tr class="rule-bottom">
    <td class="p-2.5 max-w-xl"><div class="font-semibold">${{esc(r.title)}}</div><div class="text-[11px]" style="color:var(--ink-subtle)">${{esc(r.j)}} · ${{esc(r.c)}} · ${{esc(r.by)}}</div></td>
    <td class="p-2.5 whitespace-nowrap text-[11px]">${{esc(r.s)}}</td>
    <td class="p-2.5">${{r.yr||'—'}}</td>
    <td class="p-2.5 text-right font-semibold">${{r.cit.toLocaleString()}}</td>
    <td class="p-2.5">${{badge(r.t)}}</td>
    <td class="p-2.5 mono text-[11px]"><a href="${{esc(r.url)}}" target="_blank">DOI ↗</a></td>
  </tr>`).join('');
}}
function exportCSV(){{
  const lines=['Study,Cohort,Verdict,Adjudicated_By,Title,Journal,Year,Citations,DOI_URL'];
  D.registry.forEach(r=>lines.push([r.s,r.c,r.t,r.by,r.title,r.j,r.yr,r.cit,r.url].map(v=>'"'+String(v??'').replace(/"/g,'""')+'"').join(',')));
  const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([lines.join('\\n')],{{type:'text/csv'}})); a.download='ento_v3_top500_and_tsutsui_579.csv'; a.click();
}}
renderEras(); renderCases(); renderTsutsui(); renderReg();
</script>
</body></html>
"""


def main() -> None:
    build_plates()
    export_csvs()
    html_str = build_dashboard_html()
    (OUT_DIR / "v3_top500_and_tsutsui_dashboard.html").write_text(html_str, encoding="utf-8")
    (ARTIFACT_DIR / "v3_top500_and_tsutsui_dashboard.html").write_text(html_str, encoding="utf-8")
    print(f"Built v3_top500_and_tsutsui_dashboard.html: {len(html_str):,} bytes")


if __name__ == "__main__":
    main()
