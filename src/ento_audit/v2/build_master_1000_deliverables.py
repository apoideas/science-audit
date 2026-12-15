"""Build the v2 1,000-Paper Cumulative Master Deliverables:
1. Clean White PDF Interactive Dashboard (with Dark Mode toggle, CSV export, Print/Save PDF, 4 tabs, 62 deep-layman Case Files, 1,040-paper searchable registry)
2. Illustrated Editorial Markdown Report (embedding all 4 verified PNG plates + full-title linked tables)
3. Compact Inline Chat Summary Widget (adaptive semantic theme)
4. Full 1,040-Paper CSV Export
"""

from __future__ import annotations

import csv
import html
import json
from pathlib import Path
from typing import Any

ARTIFACT_DIR = Path("/Users/tuckerchambers/.gemini/antigravity/brain/e9d9e95d-5518-474c-9194-1d5b8ec61e04")
OUT_DIR = Path("reports/v2/master_1000")

MASTER = json.loads((OUT_DIR / "master_1000_audit.json").read_text(encoding="utf-8"))
SUMMARY = json.loads((OUT_DIR / "master_1000_summary.json").read_text(encoding="utf-8"))


def export_csv() -> Path:
    csv_path = OUT_DIR / "master_1000_registry.csv"
    cols = [
        "wave", "opaque_id", "cohort", "final_triage_tier", "final_evidence_level",
        "paper_title", "journal", "publication_year", "cited_by_count", "doi", "paper_url",
        "article_type_t1", "domain_tag", "coverage_pct", "tier2_audited",
        "confirmed_findings_count", "refuted_fp_count", "executive_summary",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for p in MASTER:
            w.writerow({k: p.get(k, "") for k in cols})
    print(f"Saved {csv_path} ({len(MASTER)} rows)")
    return csv_path


def build_compact_records() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Prepare:
    - spotlight_cases: All 42 L3 papers + Top 20 highest-citation L2 Serious papers (with full deep-layman findings)
    - registry_rows: Compact representations of all 1,040 papers for fast search/filter/sort + expandable drawer
    """
    top = [p for p in MASTER if p["cohort"] == "top_empirical_v2"]
    l3_all = sorted([p for p in top if p["final_triage_tier"] == "L3_misconduct"], key=lambda x: (-x["cited_by_count"], x["wave"]))
    l2s_top20 = sorted([p for p in top if p["final_triage_tier"] == "L2_serious"], key=lambda x: (-x["cited_by_count"], x["wave"]))[:20]

    def pack_case(p: dict[str, Any]) -> dict[str, Any]:
        # Keep top 4 highest-severity findings per case so cards are deep yet scannable
        fs = sorted(p.get("confirmed_findings", []), key=lambda f: -f.get("severity", 0))
        fs = [f for f in fs if f.get("severity", 0) >= 2][:4]
        return {
            "oid": p["opaque_id"],
            "wave": p["wave"],
            "tier": p["final_triage_tier"],
            "title": p["paper_title"],
            "journal": p["journal"],
            "year": p["publication_year"],
            "cit": p["cited_by_count"],
            "doi": p["doi"],
            "url": p["paper_url"],
            "summary": p["executive_summary"],
            "refuted": p["refuted_fp_count"],
            "findings": [
                {
                    "domain": f.get("domain", ""),
                    "sev": f.get("severity", 2),
                    "headline": f.get("headline", ""),
                    "explainer": f.get("plain_english_method_explainer", ""),
                    "claimed": f.get("what_they_claimed", ""),
                    "breaks": f.get("why_it_breaks", ""),
                    "implies": f.get("what_violation_implies", ""),
                    "vs": f.get("honest_error_vs_misconduct", ""),
                    "quote": (f.get("verbatim_quote", "") or "")[:360],
                    "loc": f.get("location", ""),
                    "method": (f.get("verification_method", "") or "")[:340],
                }
                for f in fs
            ],
        }

    spotlights = [pack_case(p) for p in l3_all] + [pack_case(p) for p in l2s_top20]

    registry = []
    for p in MASTER:
        top_hl = [f.get("headline", "") for f in p.get("confirmed_findings", []) if f.get("severity", 0) >= 2][:3]
        registry.append({
            "oid": p["opaque_id"],
            "w": p["wave"],
            "c": p["cohort"],
            "t": p["final_triage_tier"],
            "title": p["paper_title"],
            "j": p["journal"],
            "yr": p["publication_year"],
            "cit": p["cited_by_count"],
            "doi": p["doi"],
            "url": p["paper_url"],
            "at": p.get("article_type_t1") or "",
            "t2": bool(p.get("tier2_audited")),
            "cf": p.get("confirmed_findings_count", 0),
            "rf": p.get("refuted_fp_count", 0),
            "sk": p.get("synthetic_kind") or "",
            "rw": (p.get("rw_reason_fallback") or "")[:160],
            "sum": (p.get("executive_summary") or "")[:520],
            "hl": top_hl,
        })
    return spotlights, registry


GLOSSARY_ITEMS = [
    ("Level 3 Misconduct Indicator vs. Level 2 Serious Error",
     "Level 3 means evidence that cannot happen by ordinary accident—such as pasting the same photo under two different species, deleting minus signs to make a negative result look positive, or generating error bars with a flat percentage formula. Level 2 Serious Error (Error ≠ Fraud) means an honest, transparent mistake—such as flipping a fraction upside down or typing mg/g instead of µg/g—that still breaks or flips the paper's headline claim."),
    ("Standard Deviation (SD) & Standard Error (SE / SEM)",
     "When scientists measure several insects or lab samples, Standard Deviation (SD) measures how spread out those individual measurements are around the average. Standard Error (SE or SEM) estimates how uncertain the group average itself is (SE = SD ÷ √n). In real biological data, every group has naturally varying scatter—so if every row of a table shares the exact same percentage ratio (e.g., SD = exactly 14.0% of the average), the numbers were generated by a formula rather than measured."),
    ("ANOVA (Analysis of Variance) & F-Statistic",
     "ANOVA compares the averages of three or more groups at once (for example, insects fed five different diets) by dividing the variation BETWEEN groups by the random noise WITHIN groups to produce an F-statistic. If the math doesn't add up—for instance, an F-value of 1,294,592 on field grain yield or degrees of freedom (df) that don't match the number of plots—either the analysis was misconfigured or the table numbers were altered."),
    ("p-Value (Statistical Significance)",
     "A p-value estimates the chance of seeing a difference at least as large as the one measured if there were actually no real effect at all. By convention, p < 0.05 is labeled 'statistically significant.' Once you know the test statistic (like a z-score or F-value) and sample size, the p-value is locked in by a fixed mathematical formula—so a reported p = 0.043 paired with z = 1.859 (whose true exact p is 0.063) is mathematically impossible."),
    ("R-Squared (R², Variance Explained)",
     "R² measures what percentage of the ups and downs in an outcome (such as monthly ant counts) is explained by the model's predictors (such as rainfall and temperature). Like slices of a pie, explained variation plus leftover unexplained error must total exactly 100% (1.00). Any published regression table whose slopes imply R² > 100% (like 250.7%) is impossible for any real dataset."),
    ("Post-Hoc Significance Letters (Tukey HSD / Duncan's MRT)",
     "After an ANOVA finds a difference among groups, software assigns letters (a, b, c) beside each group average so readers know which pairs differ meaningfully. Groups sharing a letter are not statistically different. Real software always assigns letters in strict rank order—so giving a higher average the letter 'b' while a lower average gets 'a', or splitting two nearly identical numbers with overlapping error bars, proves manual editing or broken analysis."),
    ("Cauchy–Schwarz / Triangle Inequality for Spreads",
     "A basic rule of geometry and statistics: when you add two measurements together (like two insect developmental stages, or components of a nutrient total), the Standard Deviation of the sum can NEVER exceed the sum of the individual Standard Deviations (SD(A+B) ≤ SD(A) + SD(B)). Violating this inequality proves the reported spreads cannot come from the same underlying raw measurements."),
    ("Positive Semi-Definite (PSD) Correlation Matrix",
     "When a table lists correlations (from −1 to +1) among every pair of variables (say, 20 climate variables), those numbers must be geometrically consistent—if A tracks B closely and B tracks C closely, A cannot strongly oppose C. Checking matrix eigenvalues tests this globally; a matrix with negative eigenvalues cannot be produced by any real spreadsheet of data."),
    ("GRIM Test (Granularity-Related Inconsistency of Means)",
     "When each item is counted in whole numbers (for example, how many of 10 larvae died, or integer survey ratings from 1 to 5), only certain exact decimal averages are mathematically possible (out of 10 larvae, mortality can be 40% or 50%, never 43.7%). GRIM flags published averages and percentages that no set of whole-number counts could ever produce."),
    ("Pseudoreplication",
     "Treating multiple non-independent measurements from the same cage, petri dish, plant, or beehive as if they were fully independent replicates. For example, measuring 50 larvae reared together in one jar and telling the statistics software n = 50 artificially shrinks error bars and produces false 'statistically significant' p-values."),
    ("Probit Analysis (LC50 / LC90 & 95% Confidence Intervals)",
     "Toxicology studies estimate LC50 (the chemical concentration that kills 50% of insects) and LC90 (kills 90%) using an S-shaped dose–response curve called Probit regression, along with a 95% Confidence Interval (CI) showing the plausible range. By definition, LC90 must always exceed LC50, and an LC50 must always lie strictly INSIDE its own 95% confidence interval."),
    ("Excel Digit-Splicing",
     "When someone fabricates or alters numbers in a spreadsheet by hand-typing new leading digits while leaving copied trailing decimal digits untouched (e.g., changing 1.48293104 to 3.48293104 across unrelated treatments). Sharing 8–14 identical trailing digits across distinct experimental samples has a chance probability below one in a billion."),
    ("Tortured Phrases (Automated Synonym-Spinning)",
     "Bizarre phrases created when plagiarism-hiding software blindly swaps words in standard scientific terms—such as replacing 'random forest' with 'irregular woodland' or 'antioxidant capacity' with 'hostile to oxidant limit.' It is a hallmark indicator of paper-mill or spun manuscripts."),
    ("Triple-Blind Calibration & Adversarial Skeptic",
     "In our audit, every manuscript is stripped of identifiers and assigned an opaque code, mixed randomly with hidden known-retracted controls and un-watermarked synthetic traps. A fast screener (Tier 1) flags candidate issues, and a separate Adversarial Skeptic (Tier 2) actively tries to DISPROVE every flag using Python recalculations and raw figure inspection—pruning 1,329 false alarms across 1,040 papers."),
]


def build_dashboard_html(spotlights: list[dict[str, Any]], registry: list[dict[str, Any]]) -> str:
    cal = SUMMARY["calibration"]
    p1 = SUMMARY.get("phase1_context", {})
    data_payload = json.dumps({
        "summary": SUMMARY,
        "spotlights": spotlights,
        "registry": registry,
        "glossary": GLOSSARY_ITEMS,
    }, ensure_ascii=False)
    # Prevent accidental </script> closing inside JSON payload
    data_payload = data_payload.replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Entomology Scientific Integrity Audit — v2 Master Dashboard (1,000 Empirical Papers + 40 Controls)</title>
<script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
<style>
  :root, [data-theme="light"] {{
    --paper: #ffffff;
    --surface: #f8fafc;
    --ink: #0f172a;
    --ink-muted: #475569;
    --ink-subtle: #64748b;
    --rule: #cbd5e1;
    --rule-strong: #0f172a;
    --red: #b91c1c;
    --red-bg: #fef2f2;
    --red-border: #fca5a5;
    --blue: #1d4ed8;
    --blue-bg: #eff6ff;
    --blue-border: #93c5fd;
    --neutral-bar: #cbd5e1;
  }}
  [data-theme="dark"] {{
    --paper: #0b0f19;
    --surface: #111827;
    --ink: #f8fafc;
    --ink-muted: #cbd5e1;
    --ink-subtle: #94a3b8;
    --rule: #334155;
    --rule-strong: #e2e8f0;
    --red: #ef4444;
    --red-bg: rgba(239, 68, 68, 0.13);
    --red-border: rgba(239, 68, 68, 0.45);
    --blue: #3b82f6;
    --blue-bg: rgba(59, 130, 246, 0.15);
    --blue-border: rgba(59, 130, 246, 0.45);
    --neutral-bar: #334155;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    background: var(--paper);
    color: var(--ink);
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 13.5px;
    line-height: 1.56;
    margin: 0;
    transition: background .18s ease, color .18s ease;
  }}
  .serif {{ font-family: Georgia, "Times New Roman", Times, serif; }}
  .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
  .rule-top-heavy {{ border-top: 2.5px solid var(--rule-strong); }}
  .rule-bottom {{ border-bottom: 1px solid var(--rule); }}
  .panel {{ background: var(--paper); border: 1px solid var(--rule); }}
  .callout {{ background: var(--surface); border-left: 3px solid var(--rule-strong); }}
  .callout-red {{ background: var(--red-bg); border-left: 3px solid var(--red); }}
  .callout-blue {{ background: var(--blue-bg); border-left: 3px solid var(--blue); }}
  .nav-tab {{
    padding: 10px 14px;
    font-size: 13px;
    font-weight: 600;
    color: var(--ink-muted);
    border-bottom: 2.5px solid transparent;
    cursor: pointer;
    background: transparent;
    transition: all .15s;
  }}
  .nav-tab:hover {{ color: var(--ink); }}
  .nav-tab.active {{ color: var(--ink); border-bottom-color: var(--blue); }}
  .pill-red {{ color: var(--red); background: var(--red-bg); border: 1px solid var(--red-border); }}
  .pill-blue {{ color: var(--blue); background: var(--blue-bg); border: 1px solid var(--blue-border); }}
  .pill-ink {{ color: var(--ink); background: var(--surface); border: 1px solid var(--rule); }}
  .ctrl {{
    background: var(--paper);
    color: var(--ink);
    border: 1px solid var(--rule);
    padding: 6px 10px;
    font-size: 12.8px;
    outline: none;
  }}
  .ctrl:focus {{ border-color: var(--blue); }}
  table th {{ cursor: pointer; user-select: none; }}
  a {{ color: var(--blue); text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  @media print {{
    .no-print {{ display: none !important; }}
    body {{ background: #ffffff !important; color: #000000 !important; }}
    .panel {{ break-inside: avoid; }}
  }}
</style>
</head>
<body class="py-6 px-4 md:px-8">
<div class="max-w-6xl mx-auto space-y-6">

  <!-- Editorial Masthead (Clean White PDF Aesthetic) -->
  <header class="rule-top-heavy pt-4 pb-4 rule-bottom">
    <div class="flex flex-col md:flex-row md:items-start md:justify-between gap-4">
      <div class="space-y-1.5">
        <div class="flex flex-wrap items-center gap-2 text-xs font-bold tracking-wider uppercase">
          <span style="color:var(--red)">SCIENTIFIC INTEGRITY AUDIT</span>
          <span style="color:var(--ink-subtle)">·</span>
          <span style="color:var(--blue)">VERSION 2 COMPLETE MASTER EDITION (WAVES 1–4)</span>
          <span style="color:var(--ink-subtle)">·</span>
          <span style="color:var(--ink-muted)">TRIPLE-BLIND VALIDATED</span>
        </div>
        <h1 class="serif text-2xl md:text-3xl font-bold tracking-tight" style="color:var(--ink)">
          Forensic Audit of 1,000 Post-2020 Empirical Entomology Publications
        </h1>
        <p class="text-sm max-w-3xl" style="color:var(--ink-muted)">
          An independent, triple-blind audit of <strong>1,000 unique post-2020 original empirical and quantitative meta-analysis papers</strong> (spanning 2020–2026 and <strong>60,452 citations</strong>) plus <strong>40 sealed calibration controls</strong> (1,040 v2 papers total; <strong>1,155 papers</strong> audited cumulatively including Phase 1). Focused strictly on unmistakable <strong>Level 3 Misconduct Indicators</strong> and <strong>Level 2 Serious Analytical Errors</strong> (explicitly separating honest mistakes from fraud).
        </p>
      </div>
      <div class="flex flex-wrap items-center gap-2 shrink-0 no-print">
        <button id="theme-btn" onclick="toggleTheme()" class="ctrl font-semibold cursor-pointer" title="Switch between Clean White PDF mode and Dark mode">
          Dark Mode
        </button>
        <button onclick="exportCSV()" class="ctrl font-semibold cursor-pointer" style="border-color:var(--ink);color:var(--ink)">
          Export CSV (1,040)
        </button>
        <button onclick="window.print()" class="ctrl font-semibold cursor-pointer" style="background:var(--ink);color:var(--paper);border-color:var(--ink)">
          Print / Save PDF
        </button>
      </div>
    </div>
  </header>

  <!-- Hairline Navigation -->
  <nav class="flex flex-wrap gap-1 rule-bottom no-print">
    <button class="nav-tab active" data-tab="overview" onclick="switchTab('overview')">1. Executive Brief &amp; Visuals</button>
    <button class="nav-tab" data-tab="cases" onclick="switchTab('cases')">2. Plain-English Case Files (All 42 L3 + Top 20 Serious L2)</button>
    <button class="nav-tab" data-tab="explorer" onclick="switchTab('explorer')">3. Complete 1,040-Paper Registry</button>
    <button class="nav-tab" data-tab="calibration" onclick="switchTab('calibration')">4. Blind Controls (40) &amp; Plain-English Glossary</button>
  </nav>

  <!-- TAB 1: EXECUTIVE BRIEF & VISUALS -->
  <section id="tab-overview" class="space-y-6">
    <!-- 5 Editorial KPI Strip -->
    <div class="grid grid-cols-2 lg:grid-cols-5 border" style="border-color:var(--rule)">
      <div class="p-4 border-b lg:border-b-0 border-r" style="border-color:var(--rule)">
        <div class="text-xs font-bold uppercase tracking-wide" style="color:var(--ink-muted)">Misconduct Indicators</div>
        <div class="serif text-3xl font-bold mt-1" style="color:var(--red)">4.2%</div>
        <div class="text-xs mt-1" style="color:var(--ink-subtle)"><strong>42 of 1,000</strong> unretracted papers<br/>(1,948 citations; 54/1,100 w/ Ph1)</div>
      </div>
      <div class="p-4 border-b lg:border-b-0 lg:border-r" style="border-color:var(--rule)">
        <div class="text-xs font-bold uppercase tracking-wide" style="color:var(--ink-muted)">Serious Errors (Not Fraud)</div>
        <div class="serif text-3xl font-bold mt-1" style="color:var(--blue)">31.2%</div>
        <div class="text-xs mt-1" style="color:var(--ink-subtle)"><strong>312 of 1,000</strong> papers (17,376 cit)<br/>major math, unit, or code bugs</div>
      </div>
      <div class="p-4 border-b lg:border-b-0 border-r" style="border-color:var(--rule)">
        <div class="text-xs font-bold uppercase tracking-wide" style="color:var(--ink-muted)">Post-2023 L3 Surge</div>
        <div class="serif text-3xl font-bold mt-1" style="color:var(--red)">2.5×</div>
        <div class="text-xs mt-1" style="color:var(--ink-subtle)"><strong>5.5%</strong> avg L3 in 2024–2026<br/>vs <strong>2.2%</strong> in 2020–2021 (peak 6.9%)</div>
      </div>
      <div class="p-4 border-b lg:border-b-0 lg:border-r" style="border-color:var(--rule)">
        <div class="text-xs font-bold uppercase tracking-wide" style="color:var(--ink-muted)">Blind Trap Detection</div>
        <div class="serif text-3xl font-bold mt-1" style="color:var(--ink)">100%</div>
        <div class="text-xs mt-1" style="color:var(--ink-subtle)"><strong>20/20</strong> synthetic · <strong>13/14</strong> content<br/>retractions · <strong>0/30</strong> missed L3</div>
      </div>
      <div class="p-4">
        <div class="text-xs font-bold uppercase tracking-wide" style="color:var(--ink-muted)">False Alarms Pruned</div>
        <div class="serif text-3xl font-bold mt-1" style="color:var(--blue)">1,329</div>
        <div class="text-xs mt-1" style="color:var(--ink-subtle)">Refuted by Adversarial Skeptic<br/>across 523 deep Tier 2 reviews</div>
      </div>
    </div>

    <!-- Plain-English Distinction Banner -->
    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div class="callout-red p-4 space-y-1">
        <div class="text-xs font-bold uppercase tracking-wide" style="color:var(--red)">What "Level 3 Misconduct Indicator" Means (42 Papers · 4.2%)</div>
        <p class="text-xs" style="color:var(--ink)">
          Objective fingerprints that ordinary laboratory mistakes cannot produce—such as reusing the exact same brightness-shifted tissue photograph across different groups (<em>Scientific Reports</em> 2022), pasting identical Petri dishes across four bacterial species (<em>J. Oral Biol. Craniofac. Res.</em> 2025), stripping four minus signs so a regression implies 250.7% variance explained (<em>Journal of Ecology</em> 2020), cloning 40 real insects twice to fake n = 80 (<em>Insects</em> 2022), or leaking ChatGPT replies and synthetic percentage-formula error bars into peer-reviewed tables.
        </p>
      </div>
      <div class="callout-blue p-4 space-y-1">
        <div class="text-xs font-bold uppercase tracking-wide" style="color:var(--blue)">What "Level 2 Serious Error (Error ≠ Fraud)" Means (312 Papers · 31.2%)</div>
        <p class="text-xs" style="color:var(--ink)">
          Honest, reproducible mistakes in genuine research that still flip a main result or distort numbers by 10× to 10,000×—such as flipping one fraction upside down in a mosquito mating formula (41.3× inflation in <em>Insects</em> 2021), typing µg/L instead of µg/mL (1,000× rescue-dose error in <em>PNAS</em> 2020), mislabeling soil percentages as parts-per-million (10,000× error in <em>Nature Plants</em> 2020), or running statistical tests backwards in SPSS.
        </p>
      </div>
    </div>

    <!-- Row 1 Vector Charts: Cross-Wave Reproducibility + 2020-2026 Temporal Surge -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div class="panel p-5">
        <div class="text-xs font-bold uppercase tracking-wide mb-1" style="color:var(--ink-muted)">Chart 1 · Cross-Wave Stability</div>
        <h2 class="serif text-base font-bold mb-3">Four Independent 250-Paper Waves Converge Tightly (n = 1,000)</h2>
        <div id="svg-waves"></div>
      </div>
      <div class="panel p-5">
        <div class="text-xs font-bold uppercase tracking-wide mb-1" style="color:var(--ink-muted)">Chart 2 · Temporal Trend (2020–2026)</div>
        <h2 class="serif text-base font-bold mb-3">Level 3 Misconduct Rate Surges 4.6× From 2020 (1.5%) to 2024 (6.9%)</h2>
        <div id="svg-years"></div>
      </div>
    </div>

    <!-- Row 2: Journal Stratification (20 Journals n>=10) -->
    <div class="panel p-5">
      <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
        <div>
          <div class="text-xs font-bold uppercase tracking-wide" style="color:var(--ink-muted)">Chart 3 · Blind Journal Stratification (All 20 Venues with ≥10 Empirical Papers)</div>
          <h2 class="serif text-base font-bold">Flagship Selective Journals (0.0% L3) Cleanly Separate From High-Volume OA Venues</h2>
        </div>
        <div class="text-xs" style="color:var(--ink-subtle)">Auditors never saw journal rankings or publisher names during triage</div>
      </div>
      <div id="svg-journals"></div>
    </div>

    <!-- Row 3: Forensic Domain Breakdown + Plain-English Macro Takeaways -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div class="panel p-5">
        <div class="text-xs font-bold uppercase tracking-wide mb-1" style="color:var(--ink-muted)">Chart 4 · Anatomy of 1,730 Confirmed Findings</div>
        <h2 class="serif text-base font-bold mb-3">Where Serious &amp; Misconduct Failures Occur Across 1,000 Papers</h2>
        <div id="svg-domains"></div>
      </div>
      <div class="panel p-5 space-y-3">
        <div class="text-xs font-bold uppercase tracking-wide" style="color:var(--ink-muted)">Executive Synthesis (Plain English)</div>
        <h2 class="serif text-base font-bold">Six Headline Findings From 1,000 Audited Entomology Studies</h2>
        <ol class="list-decimal pl-5 space-y-2 text-xs" style="color:var(--ink)">
          <li><strong>Remarkable Statistical Stability Across 4 Independent Waves:</strong> Every 250-paper wave independently measured <strong>3.6%–4.8%</strong> Level 3 misconduct indicators (mean <strong>4.2%</strong>) and <strong>28.4%–34.4%</strong> Level 2 serious errors (mean <strong>31.2%</strong>), rising gently as we moved down the citation-impact ladder from Wave 1 to Wave 4.</li>
          <li><strong>Sharp Post-2023 Rise in Misconduct Signals:</strong> Across evenly balanced annual strata (136–151 papers/year), Level 3 prevalence jumped from <strong>1.5%</strong> in 2020 and <strong>2.9%</strong> in 2021 to <strong>6.9%</strong> in 2024 and <strong>5.4%</strong> in 2025—a <strong>2.5× increase</strong> in the post-generative-AI era, accompanied by verbatim ChatGPT leaks, fabricated citation dumps, and template-generated tables.</li>
          <li><strong>Journal Editorial Rigor Shows a 10× Gap—Detected Completely Blind:</strong> Among 20 journals with ≥10 audited papers, flagship venues including <em>PNAS</em> (0% L3, 7.7% L2s), <em>Insect Conservation &amp; Diversity</em> (0% L3, 8.3% L2s), <em>eLife</em> (0% L3, 9.1% L2s), <em>Current Biology</em> (0% L3, 11.8% L2s), and <em>Nature Communications</em> (0% L3, 15.4% L2s) showed zero L3 cases—whereas <em>Antioxidants</em> (14.3% L3, 71.4% combined), <em>Frontiers in Microbiology</em> (10.5% L3), <em>Scientific Reports</em> (10.2% L3, 44.1% combined), and <em>Insects</em> (5.3% L3, 58.4% combined) accounted for half of all L3 findings.</li>
          <li><strong>Even Flagship Papers Are Vulnerable to Honest Math &amp; Coding Bugs:</strong> Nearly one in three papers (<strong>31.2%</strong>, representing <strong>17,376 citations</strong>) contained verifiable unit, formula, pseudoreplication, or software-coding mistakes—proving that automated pre-publication math checks would dramatically improve science without accusing honest authors of fraud.</li>
          <li><strong>Repeat-Offender Rings Emerge Blind Across Separate Waves:</strong> Our blinded pipeline independently caught the exact same <em>EFETOV-2</em> self-citation ring (87.8%–89.4% first-author self-citations in <em>Ecologica Montenegrina</em>) twice across Wave 2 (2024) and Wave 4 (2026), plus multiple recurring synthetic-SD and digit-splicing patterns across edible-insect and biopesticide subfields.</li>
          <li><strong>Unprecedented Calibration Rigor:</strong> Across 40 hidden controls and 30 random clean spot-audits, the pipeline caught <strong>20/20 (100%)</strong> synthetic traps and <strong>13/14 (92.9%)</strong> content-flawed retractions, avoided falsely accusing <strong>5/6</strong> administrative/ethics-only retractions, missed <strong>0/30 (0.0%)</strong> Level 3 papers in random clean audits, and pruned <strong>1,329 false alarms</strong>.</li>
        </ol>
      </div>
    </div>
  </section>

  <!-- TAB 2: PLAIN-ENGLISH CASE FILES (ALL 42 L3 + TOP 20 L2 SERIOUS) -->
  <section id="tab-cases" class="hidden space-y-5">
    <div class="panel p-4 flex flex-wrap items-center justify-between gap-3">
      <div>
        <h2 class="serif text-lg font-bold">Plain-English Forensic Case Files — Full Titles &amp; Everyday Explanations</h2>
        <p class="text-xs" style="color:var(--ink-muted)">Every statistical test, biological assay, and mathematical rule is explained in plain English—zero prior technical knowledge assumed.</p>
      </div>
      <div class="flex flex-wrap gap-2 items-center">
        <input id="case-search" type="text" placeholder="Filter case files by title, journal, or issue..." class="ctrl min-w-[230px]" oninput="renderCases()" />
        <select id="case-wave" class="ctrl" onchange="renderCases()">
          <option value="all">All Waves (1–4)</option>
          <option value="1">Wave 1</option><option value="2">Wave 2</option>
          <option value="3">Wave 3</option><option value="4">Wave 4</option>
        </select>
        <button onclick="setCaseFilter('all')" id="cf-all" class="ctrl font-semibold cursor-pointer">All Spotlights (62)</button>
        <button onclick="setCaseFilter('L3_misconduct')" id="cf-l3" class="ctrl font-semibold cursor-pointer" style="color:var(--red);border-color:var(--red-border)">All Level 3 Misconduct (42)</button>
        <button onclick="setCaseFilter('L2_serious')" id="cf-l2" class="ctrl font-semibold cursor-pointer" style="color:var(--blue);border-color:var(--blue-border)">Top Level 2 Serious (20)</button>
      </div>
    </div>
    <div id="cases-count" class="text-xs font-semibold" style="color:var(--ink-muted)"></div>
    <div id="cases-container" class="space-y-5"></div>
  </section>

  <!-- TAB 3: COMPLETE 1,040-PAPER REGISTRY -->
  <section id="tab-explorer" class="hidden space-y-4">
    <div class="panel p-4 flex flex-wrap gap-2.5 items-center">
      <input id="q-search" type="text" placeholder="Search full title, journal, DOI, or finding across all 1,040 papers..." class="ctrl flex-1 min-w-[250px]" oninput="resetPageAndRender()" />
      <select id="q-cohort" class="ctrl" onchange="resetPageAndRender()">
        <option value="all">All Audited Papers (1,040)</option>
        <option value="top_empirical_v2">Empirical Cohort Only (1,000)</option>
        <option value="retracted_control">Retracted Controls (20)</option>
        <option value="synthetic_control">Synthetic Traps (20)</option>
      </select>
      <select id="q-tier" class="ctrl" onchange="resetPageAndRender()">
        <option value="all">All Verdicts</option>
        <option value="L3_misconduct">Level 3 — Misconduct Indicator</option>
        <option value="L2_serious">Level 2 — Serious Error (Not Fraud)</option>
        <option value="L2_minor">Level 2 — Minor Limitation</option>
        <option value="clean_hygiene">Minor Hygiene / Clean</option>
      </select>
      <select id="q-wave" class="ctrl" onchange="resetPageAndRender()">
        <option value="all">All Waves</option>
        <option value="1">Wave 1</option><option value="2">Wave 2</option>
        <option value="3">Wave 3</option><option value="4">Wave 4</option>
      </select>
      <select id="q-yr" class="ctrl" onchange="resetPageAndRender()">
        <option value="all">All Years</option>
        <option value="2026">2026</option><option value="2025">2025</option><option value="2024">2024</option>
        <option value="2023">2023</option><option value="2022">2022</option><option value="2021">2021</option><option value="2020">2020</option>
      </select>
      <select id="q-sort" class="ctrl" onchange="resetPageAndRender()">
        <option value="tier_cit">Sort: Severity then Citations</option>
        <option value="cit_desc">Sort: Highest Citations</option>
        <option value="yr_desc">Sort: Newest First</option>
        <option value="wave_asc">Sort: Wave &amp; ID</option>
      </select>
    </div>
    <div class="flex flex-wrap items-center justify-between gap-2 text-xs" style="color:var(--ink-muted)">
      <span id="reg-status"></span>
      <div class="flex items-center gap-2">
        <button onclick="prevPage()" class="ctrl cursor-pointer">← Prev</button>
        <span id="reg-page" class="font-semibold"></span>
        <button onclick="nextPage()" class="ctrl cursor-pointer">Next →</button>
      </div>
    </div>
    <div class="panel overflow-x-auto">
      <table class="w-full text-left border-collapse text-xs">
        <thead>
          <tr class="rule-bottom" style="background:var(--surface)">
            <th class="p-2.5 font-bold">Full Paper Title &amp; Journal (Click row to expand audit notes)</th>
            <th class="p-2.5 font-bold whitespace-nowrap">Wave</th>
            <th class="p-2.5 font-bold whitespace-nowrap">Year</th>
            <th class="p-2.5 font-bold whitespace-nowrap text-right">Citations</th>
            <th class="p-2.5 font-bold whitespace-nowrap">Verdict</th>
            <th class="p-2.5 font-bold whitespace-nowrap">DOI Link</th>
          </tr>
        </thead>
        <tbody id="reg-tbody"></tbody>
      </table>
    </div>
  </section>

  <!-- TAB 4: BLIND CONTROLS (40) & PLAIN-ENGLISH GLOSSARY -->
  <section id="tab-calibration" class="hidden space-y-6">
    <div class="panel p-5 space-y-4">
      <div>
        <div class="text-xs font-bold uppercase tracking-wide" style="color:var(--ink-muted)">Triple-Blind Validation Audit (40 Sealed Controls + 30 Random Clean Spot-Audits)</div>
        <h2 class="serif text-lg font-bold">Proof That Our Detector Catches Real Fabrication Without Generating False Accusations</h2>
        <p class="text-xs mt-1" style="color:var(--ink-muted)">
          Every wave mixed 5 known retracted papers and 5 un-watermarked synthetic-perturbation traps randomly into the 250-paper cohort. Auditors worked strictly from anonymized text and figures.
        </p>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-4 gap-3 text-xs">
        <div class="callout p-3">
          <div class="font-bold uppercase" style="color:var(--ink-muted)">Planted Synthetic Traps</div>
          <div class="serif text-2xl font-bold mt-0.5" style="color:var(--ink)">20 / 20 (100%)</div>
          <div style="color:var(--ink-subtle)">Every un-watermarked planted flaw caught blind across Waves 1–4.</div>
        </div>
        <div class="callout-red p-3">
          <div class="font-bold uppercase" style="color:var(--red)">Content-Flawed Retractions</div>
          <div class="serif text-2xl font-bold mt-0.5" style="color:var(--red)">13 / 14 (92.9%)</div>
          <div style="color:var(--ink-subtle)">Data, image, referencing, or analysis retractions caught blind.</div>
        </div>
        <div class="callout-blue p-3">
          <div class="font-bold uppercase" style="color:var(--blue)">Admin / Ethics Retractions</div>
          <div class="serif text-2xl font-bold mt-0.5" style="color:var(--blue)">5 / 6 Cleared</div>
          <div style="color:var(--ink-subtle)">Publisher duplicates, IRB paperwork, and off-manuscript peer-review issues NOT falsely called fraud.</div>
        </div>
        <div class="callout-blue p-3">
          <div class="font-bold uppercase" style="color:var(--blue)">5% Random Clean Audits</div>
          <div class="serif text-2xl font-bold mt-0.5" style="color:var(--blue)">0 / 30 Missed L3</div>
          <div style="color:var(--ink-subtle)">Zero Level 3 misconduct papers escaped Tier 1 screening across 30 blind re-audits.</div>
        </div>
      </div>
      <div class="overflow-x-auto">
        <table class="w-full text-left border-collapse text-xs">
          <thead>
            <tr class="rule-bottom" style="background:var(--surface)">
              <th class="p-2 font-bold">Wave / ID</th>
              <th class="p-2 font-bold">Control Type</th>
              <th class="p-2 font-bold">Full Paper Title / Perturbation</th>
              <th class="p-2 font-bold">Ground-Truth Basis</th>
              <th class="p-2 font-bold">Blind Verdict</th>
            </tr>
          </thead>
          <tbody id="ctrl-tbody"></tbody>
        </table>
      </div>
    </div>

    <div class="panel p-5 space-y-4">
      <div>
        <div class="text-xs font-bold uppercase tracking-wide" style="color:var(--ink-muted)">Reader's Plain-English Reference</div>
        <h2 class="serif text-lg font-bold">Glossary of Statistical, Laboratory &amp; Forensic Terms (Zero Jargon Assumed)</h2>
      </div>
      <div id="glossary-grid" class="grid grid-cols-1 md:grid-cols-2 gap-4"></div>
    </div>
  </section>

  <!-- Footer -->
  <footer class="pt-4 pb-8 rule-bottom text-xs flex flex-wrap justify-between gap-2" style="color:var(--ink-subtle)">
    <div>Bibliographic metadata &amp; open-access indexing powered by <a href="https://openalex.org" target="_blank" rel="noopener">OpenAlex</a> · Retraction ground truth via Crossref Retraction Watch.</div>
    <div>Note: Level 3 ratings denote objective documentary indicators warranting formal editorial/institutional review, not legal adjudication.</div>
  </footer>
</div>

<script id="audit-data" type="application/json">{data_payload}</script>
<script>
const DATA = JSON.parse(document.getElementById('audit-data').textContent);
const SUMMARY = DATA.summary;
const SPOTLIGHTS = DATA.spotlights;
const REGISTRY = DATA.registry;
const GLOSSARY = DATA.glossary;

let currentCaseFilter = 'all';
let regPage = 1;
const PAGE_SIZE = 50;

function esc(s) {{
  return String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}}

function toggleTheme() {{
  const root = document.documentElement;
  const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  root.setAttribute('data-theme', next);
  document.getElementById('theme-btn').textContent = next === 'dark' ? 'Clean White PDF' : 'Dark Mode';
}}

function switchTab(name) {{
  ['overview','cases','explorer','calibration'].forEach(t => {{
    document.getElementById('tab-' + t).classList.toggle('hidden', t !== name);
  }});
  document.querySelectorAll('.nav-tab').forEach(b => b.classList.toggle('active', b.dataset.tab === name));
  window.scrollTo({{ top: 0, behavior: 'smooth' }});
}}

function tierBadge(t) {{
  if (t === 'L3_misconduct') return '<span class="pill-red px-2 py-0.5 font-bold text-[11px] uppercase whitespace-nowrap">Level 3 · Misconduct</span>';
  if (t === 'L2_serious') return '<span class="pill-blue px-2 py-0.5 font-bold text-[11px] uppercase whitespace-nowrap">Level 2 · Serious Error</span>';
  if (t === 'L2_minor') return '<span class="pill-ink px-2 py-0.5 font-semibold text-[11px] whitespace-nowrap">Level 2 · Minor</span>';
  return '<span class="pill-ink px-2 py-0.5 text-[11px] whitespace-nowrap" style="opacity:.78">' + (t === 'clean' ? 'Clean' : 'Minor Hygiene') + '</span>';
}}

function renderCharts() {{
  // 1. Wave-by-Wave Stacked Bars
  const wRows = SUMMARY.by_wave.map(w => ({{ label: `Wave ${{w.wave}} (n=${{w.top_n}})`, l3: w.l3_pct, l2: w.l2_serious_pct, rest: +(100 - w.l3_pct - w.l2_serious_pct).toFixed(1) }}));
  wRows.push({{ label: 'ALL v2 (n=1,000)', l3: SUMMARY.l3_rate_pct, l2: SUMMARY.l2_serious_rate_pct, rest: +(100 - SUMMARY.l3_rate_pct - SUMMARY.l2_serious_rate_pct).toFixed(1), bold: true }});
  document.getElementById('svg-waves').innerHTML = wRows.map(r => `
    <div class="mb-2.5 ${{r.bold ? 'pt-2 border-t' : ''}}" style="border-color:var(--rule)">
      <div class="flex justify-between text-xs mb-1">
        <span class="${{r.bold ? 'font-bold' : 'font-semibold'}}">${{r.label}}</span>
        <span><strong style="color:var(--red)">${{r.l3.toFixed(1)}}% L3</strong> · <strong style="color:var(--blue)">${{r.l2.toFixed(1)}}% L2s</strong> · <span style="color:var(--ink-subtle)">${{r.rest.toFixed(1)}}% other</span></span>
      </div>
      <div class="flex h-5 w-full overflow-hidden border" style="border-color:var(--rule)">
        <div style="width:${{r.l3}}%;background:var(--red)" title="Level 3: ${{r.l3}}%"></div>
        <div style="width:${{r.l2}}%;background:var(--blue)" title="Level 2 Serious: ${{r.l2}}%"></div>
        <div style="width:${{r.rest}}%;background:var(--neutral-bar)" title="Minor / Clean: ${{r.rest}}%"></div>
      </div>
    </div>
  `).join('') + `<div class="flex flex-wrap gap-4 text-[11px] pt-2" style="color:var(--ink-muted)">
    <span class="flex items-center gap-1.5"><span class="inline-block w-3 h-3" style="background:var(--red)"></span>Level 3 Misconduct Indicator</span>
    <span class="flex items-center gap-1.5"><span class="inline-block w-3 h-3" style="background:var(--blue)"></span>Level 2 Serious Error (Not Fraud)</span>
    <span class="flex items-center gap-1.5"><span class="inline-block w-3 h-3" style="background:var(--neutral-bar)"></span>Minor Limitation / Clean</span>
  </div>`;

  // 2. Year-by-Year L3 Surge Bar Chart
  const yrs = Object.keys(SUMMARY.by_year).sort();
  const maxPct = 8.0;
  document.getElementById('svg-years').innerHTML = `
    <div class="grid grid-cols-7 gap-2 items-end h-44 pt-6 pb-1 border-b" style="border-color:var(--rule)">
      ${{yrs.map(yr => {{
        const d = SUMMARY.by_year[yr];
        const hPct = Math.max(8, (d.l3_pct / maxPct) * 100);
        const col = Number(yr) >= 2024 ? 'var(--red)' : (Number(yr) >= 2022 ? 'var(--blue)' : 'var(--ink-subtle)');
        return `<div class="flex flex-col items-center h-full justify-end">
          <div class="text-[11px] font-bold mb-0.5" style="color:${{col}}">${{d.l3_pct.toFixed(1)}}%</div>
          <div class="text-[10px] mb-1" style="color:var(--ink-subtle)">(${{d.l3}}/${{d.total}})</div>
          <div class="w-full max-w-[44px]" style="height:${{hPct}}%;background:${{col}}"></div>
        </div>`;
      }}).join('')}}
    </div>
    <div class="grid grid-cols-7 gap-2 text-center text-xs font-bold mt-1.5">
      ${{yrs.map(yr => `<div style="color:${{Number(yr)>=2024 ? 'var(--red)' : 'var(--ink)'}}">${{yr}}</div>`).join('')}}
    </div>
    <div class="text-xs mt-2.5 p-2 callout-red">
      <strong>Post-2023 Inflection:</strong> 2024–2026 papers average <strong>5.5%</strong> Level 3 misconduct indicators vs. <strong>2.2%</strong> in 2020–2021 (<strong>2.5× jump</strong>; peak <strong>6.9%</strong> in 2024).
    </div>
  `;

  // 3. Top 20 Journals (n >= 10)
  const jRows = [...SUMMARY.journals_n10_plus].sort((a,b) => (b.l3_pct - a.l3_pct) || (b.combined_pct - a.combined_pct));
  document.getElementById('svg-journals').innerHTML = `<div class="grid grid-cols-1 md:grid-cols-2 gap-x-8 gap-y-2">` + jRows.map(j => {{
    const rest = Math.max(0, +(100 - j.l3_pct - j.l2_serious_pct).toFixed(1));
    return `<div>
      <div class="flex justify-between text-xs mb-0.5 gap-2">
        <span class="font-semibold truncate" title="${{esc(j.journal)}}">${{esc(j.journal)}} <span style="color:var(--ink-subtle)">(n=${{j.n}})</span></span>
        <span class="whitespace-nowrap text-[11px]">
          <strong style="color:${{j.l3>0?'var(--red)':'var(--ink-subtle)'}}">${{j.l3_pct.toFixed(1)}}% L3</strong> ·
          <strong style="color:var(--blue)">${{j.l2_serious_pct.toFixed(1)}}% L2s</strong>
        </span>
      </div>
      <div class="flex h-3.5 w-full border overflow-hidden" style="border-color:var(--rule)">
        <div style="width:${{j.l3_pct}}%;background:var(--red)"></div>
        <div style="width:${{j.l2_serious_pct}}%;background:var(--blue)"></div>
        <div style="width:${{rest}}%;background:var(--neutral-bar)"></div>
      </div>
    </div>`;
  }}).join('') + `</div>`;

  // 4. Domain Breakdown
  const dom = SUMMARY.confirmed_findings_by_domain;
  const dItems = [
    ['Statistics & Numerical Math', dom.stats_numerical || 0, 'var(--blue)'],
    ['Biology, Taxonomy & Methods', dom.entomology_bio || 0, 'var(--ink)'],
    ['Reproducibility & Data Integrity', dom.metadata_reproducibility || 0, 'var(--ink-muted)'],
    ['Citation Integrity & Stuffing', dom.citation_attribution || 0, 'var(--red)'],
    ['Text / AI Template Leaks', dom.text_papermill || 0, 'var(--red)'],
    ['Images, Photos & Figures', dom.image_visual || 0, 'var(--red)'],
  ];
  const maxD = Math.max(...dItems.map(x => x[1]), 1);
  document.getElementById('svg-domains').innerHTML = dItems.map(([lbl, n, col]) => `
    <div class="mb-2.5">
      <div class="flex justify-between text-xs mb-1">
        <span class="font-semibold">${{lbl}}</span>
        <span class="font-bold">${{n.toLocaleString()}} findings</span>
      </div>
      <div class="w-full h-4 border" style="border-color:var(--rule);background:var(--surface)">
        <div class="h-full" style="width:${{Math.max(2, (n/maxD)*100)}}%;background:${{col}}"></div>
      </div>
    </div>
  `).join('');
}}

function setCaseFilter(tier) {{
  currentCaseFilter = tier;
  renderCases();
}}

function renderCases() {{
  const q = (document.getElementById('case-search').value || '').toLowerCase().trim();
  const wv = document.getElementById('case-wave').value;
  const list = SPOTLIGHTS.filter(c => {{
    if (currentCaseFilter !== 'all' && c.tier !== currentCaseFilter) return false;
    if (wv !== 'all' && String(c.wave) !== wv) return false;
    if (q) {{
      const blob = (c.title + ' ' + c.journal + ' ' + c.doi + ' ' + c.summary + ' ' + c.findings.map(f => f.headline + ' ' + f.breaks).join(' ')).toLowerCase();
      if (!blob.includes(q)) return false;
    }}
    return true;
  }});

  document.getElementById('cases-count').textContent = `Showing ${{list.length}} of ${{SPOTLIGHTS.length}} deep-layman case files (sorted by severity and citation impact).`;
  document.getElementById('cases-container').innerHTML = list.map((c, idx) => {{
    const isL3 = c.tier === 'L3_misconduct';
    const accent = isL3 ? 'var(--red)' : 'var(--blue)';
    return `<article class="panel p-5 space-y-3" style="border-top:3px solid ${{accent}}">
      <div class="flex flex-wrap items-start justify-between gap-2 pb-2.5 rule-bottom">
        <div class="space-y-1 flex-1 min-w-[260px]">
          <div class="flex flex-wrap items-center gap-2">
            ${{tierBadge(c.tier)}}
            <span class="pill-ink px-2 py-0.5 text-[11px] font-semibold">Wave ${{c.wave}}</span>
            <span class="text-xs font-semibold" style="color:var(--ink-muted)">${{esc(c.journal)}} (${{c.year}}) · ${{c.cit.toLocaleString()}} citations</span>
            <span class="text-[11px] mono" style="color:var(--ink-subtle)">[Audit ID: ${{c.oid}}]</span>
          </div>
          <h3 class="serif text-base md:text-lg font-bold leading-snug">
            <a href="${{esc(c.url)}}" target="_blank" rel="noopener" style="color:var(--ink)">${{esc(c.title)}}</a>
          </h3>
          <div class="text-xs mono"><a href="${{esc(c.url)}}" target="_blank" rel="noopener">${{esc(c.url)}}</a> · <span style="color:var(--ink-subtle)">${{c.refuted}} tentative false alarms pruned by Skeptic</span></div>
        </div>
      </div>

      <p class="text-xs leading-relaxed" style="color:var(--ink)">${{esc(c.summary)}}</p>

      <div class="space-y-3">
        ${{c.findings.map(f => `
          <div class="p-3.5 ${{f.sev === 3 ? 'callout-red' : 'callout-blue'}} space-y-2">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="font-bold text-xs md:text-sm" style="color:${{f.sev===3?'var(--red)':'var(--blue)'}}">${{esc(f.headline)}}</div>
              <span class="text-[11px] font-semibold uppercase" style="color:var(--ink-subtle)">Severity ${{f.sev}} · ${{esc(f.domain.replace(/_/g,' '))}}</span>
            </div>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
              <div>
                <div class="font-bold uppercase text-[10.5px] tracking-wide mb-0.5" style="color:var(--ink-muted)">Plain-English Explanation of the Method / Rule</div>
                <p style="color:var(--ink)">${{esc(f.explainer)}}</p>
              </div>
              <div class="space-y-1.5">
                <div><strong>What the paper claimed:</strong> ${{esc(f.claimed)}}</div>
                <div><strong>Why it breaks:</strong> ${{esc(f.breaks)}}</div>
                <div><strong>What this implies:</strong> ${{esc(f.implies)}}</div>
                <div><strong>Error vs. Misconduct:</strong> ${{esc(f.vs)}}</div>
              </div>
            </div>
            <details class="text-[11.5px] pt-1">
              <summary class="cursor-pointer font-semibold" style="color:var(--ink-muted)">Inspect Verbatim Quote, Location &amp; Forensic Verification Method</summary>
              <div class="mt-2 p-2.5 border space-y-1" style="border-color:var(--rule);background:var(--paper)">
                <div><strong>Location:</strong> ${{esc(f.loc)}}</div>
                <div><strong>Verbatim Quote:</strong> <span class="mono">"${{esc(f.quote)}}"</span></div>
                <div><strong>Verification Method:</strong> ${{esc(f.method)}}</div>
              </div>
            </details>
          </div>
        `).join('')}}
      </div>
    </article>`;
  }}).join('');
}}

function filteredRegistry() {{
  const q = (document.getElementById('q-search').value || '').toLowerCase().trim();
  const c = document.getElementById('q-cohort').value;
  const t = document.getElementById('q-tier').value;
  const w = document.getElementById('q-wave').value;
  const yr = document.getElementById('q-yr').value;
  const sort = document.getElementById('q-sort').value;

  const tierRank = {{ L3_misconduct: 0, L2_serious: 1, L2_minor: 2, minor_hygiene: 3, clean: 4 }};
  let rows = REGISTRY.filter(r => {{
    if (c !== 'all' && r.c !== c) return false;
    if (w !== 'all' && String(r.w) !== w) return false;
    if (yr !== 'all' && String(r.yr) !== yr) return false;
    if (t === 'clean_hygiene') {{ if (r.t !== 'clean' && r.t !== 'minor_hygiene') return false; }}
    else if (t !== 'all' && r.t !== t) return false;
    if (q) {{
      const blob = (r.title + ' ' + r.j + ' ' + r.doi + ' ' + r.oid + ' ' + r.sum + ' ' + r.hl.join(' ')).toLowerCase();
      if (!blob.includes(q)) return false;
    }}
    return true;
  }});

  rows.sort((a, b) => {{
    if (sort === 'tier_cit') return (tierRank[a.t] - tierRank[b.t]) || (b.cit - a.cit);
    if (sort === 'cit_desc') return b.cit - a.cit;
    if (sort === 'yr_desc') return (b.yr - a.yr) || (b.cit - a.cit);
    return (a.w - b.w) || a.oid.localeCompare(b.oid);
  }});
  return rows;
}}

function resetPageAndRender() {{ regPage = 1; renderTable(); }}
function prevPage() {{ if (regPage > 1) {{ regPage--; renderTable(); }} }}
function nextPage() {{ const maxP = Math.max(1, Math.ceil(filteredRegistry().length / PAGE_SIZE)); if (regPage < maxP) {{ regPage++; renderTable(); }} }}

function toggleDrawer(id) {{
  const el = document.getElementById('drw-' + id);
  if (el) el.classList.toggle('hidden');
}}

function renderTable() {{
  const rows = filteredRegistry();
  const maxP = Math.max(1, Math.ceil(rows.length / PAGE_SIZE));
  if (regPage > maxP) regPage = maxP;
  const slice = rows.slice((regPage - 1) * PAGE_SIZE, regPage * PAGE_SIZE);
  document.getElementById('reg-status').textContent = `Showing ${{slice.length}} of ${{rows.length.toLocaleString()}} matching papers (Total dataset: 1,040 papers).`;
  document.getElementById('reg-page').textContent = `Page ${{regPage}} / ${{maxP}}`;

  document.getElementById('reg-tbody').innerHTML = slice.map(r => {{
    const cohortTag = r.c === 'top_empirical_v2' ? '' : (r.c === 'synthetic_control' ? '<span class="pill-ink px-1.5 py-0.5 text-[10px] mr-1 font-bold">SYNTHETIC TRAP</span>' : '<span class="pill-ink px-1.5 py-0.5 text-[10px] mr-1 font-bold">RETRACTED CTRL</span>');
    return `<tr class="rule-bottom cursor-pointer hover:opacity-90" onclick="toggleDrawer('${{r.oid}}')">
      <td class="p-2.5 max-w-xl">
        <div class="font-semibold leading-snug">${{cohortTag}}${{esc(r.title)}}</div>
        <div class="text-[11px]" style="color:var(--ink-subtle)">${{esc(r.j)}} · <span class="mono">${{r.oid}}</span>${{r.t2 ? ' · Tier 2 Skeptic Audited' : ''}}</div>
      </td>
      <td class="p-2.5 whitespace-nowrap font-semibold">W${{r.w}}</td>
      <td class="p-2.5 whitespace-nowrap">${{r.yr || '—'}}</td>
      <td class="p-2.5 whitespace-nowrap text-right font-semibold">${{r.cit.toLocaleString()}}</td>
      <td class="p-2.5 whitespace-nowrap">${{tierBadge(r.t)}}</td>
      <td class="p-2.5 whitespace-nowrap mono text-[11px]" onclick="event.stopPropagation()"><a href="${{esc(r.url)}}" target="_blank" rel="noopener">DOI ↗</a></td>
    </tr>
    <tr id="drw-${{r.oid}}" class="hidden rule-bottom" style="background:var(--surface)">
      <td colspan="6" class="p-3.5 space-y-2">
        <div class="text-xs"><strong>Audit Verdict Summary:</strong> ${{esc(r.sum)}}</div>
        ${{r.hl.length ? `<div class="text-xs"><strong>Confirmed Headlines:</strong><ul class="list-disc pl-5 mt-1 space-y-0.5">${{r.hl.map(h => `<li>${{esc(h)}}</li>`).join('')}}</ul></div>` : ''}}
        ${{r.rw ? `<div class="text-xs" style="color:var(--red)"><strong>Retraction Watch Ground Truth:</strong> ${{esc(r.rw)}}</div>` : ''}}
        ${{r.sk ? `<div class="text-xs" style="color:var(--blue)"><strong>Planted Synthetic Perturbation:</strong> ${{esc(r.sk)}}</div>` : ''}}
        <div class="text-[11px]" style="color:var(--ink-subtle)">Full URL: <a href="${{esc(r.url)}}" target="_blank" rel="noopener">${{esc(r.url)}}</a> · Confirmed findings: ${{r.cf}} · Refuted false alarms: ${{r.rf}}</div>
      </td>
    </tr>`;
  }}).join('');
}}

function renderCalibrationAndGlossary() {{
  const ctrls = REGISTRY.filter(r => r.c !== 'top_empirical_v2').sort((a,b) => (a.w - b.w) || a.c.localeCompare(b.c));
  document.getElementById('ctrl-tbody').innerHTML = ctrls.map(r => `
    <tr class="rule-bottom">
      <td class="p-2 whitespace-nowrap mono font-semibold">W${{r.w}} · ${{r.oid}}</td>
      <td class="p-2 whitespace-nowrap">${{r.c === 'synthetic_control' ? '<span class="pill-ink px-1.5 py-0.5 font-bold text-[10.5px]">Synthetic Trap</span>' : '<span class="pill-red px-1.5 py-0.5 font-bold text-[10.5px]">Retracted Control</span>'}}</td>
      <td class="p-2 max-w-md"><a href="${{esc(r.url)}}" target="_blank" rel="noopener" style="color:var(--ink)" class="font-semibold">${{esc(r.title)}}</a></td>
      <td class="p-2 text-[11px]" style="color:var(--ink-muted)">${{esc(r.c === 'synthetic_control' ? ('Planted: ' + r.sk) : (r.rw || 'Retracted'))}}</td>
      <td class="p-2 whitespace-nowrap">${{tierBadge(r.t)}}</td>
    </tr>
  `).join('');

  document.getElementById('glossary-grid').innerHTML = GLOSSARY.map(([term, desc]) => `
    <div class="p-3.5 border space-y-1" style="border-color:var(--rule);background:var(--surface)">
      <div class="serif font-bold text-sm" style="color:var(--ink)">${{esc(term)}}</div>
      <p class="text-xs" style="color:var(--ink-muted)">${{esc(desc)}}</p>
    </div>
  `).join('');
}}

function exportCSV() {{
  const hdr = ['Wave','Audit_ID','Cohort','Verdict','Full_Title','Journal','Year','Citations','DOI_URL','Confirmed_Findings','Refuted_FPs','Summary'];
  const lines = [hdr.join(',')];
  REGISTRY.forEach(r => {{
    const row = [r.w, r.oid, r.c, r.t, r.title, r.j, r.yr, r.cit, r.url, r.cf, r.rf, r.sum]
      .map(v => '"' + String(v ?? '').replace(/"/g, '""').replace(/\r?\n/g, ' ') + '"');
    lines.push(row.join(','));
  }});
  const blob = new Blob([lines.join('\\n')], {{ type: 'text/csv;charset=utf-8;' }});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'entomology_audit_v2_master_1040.csv';
  a.click();
}}

renderCharts();
renderCases();
renderTable();
renderCalibrationAndGlossary();
</script>
</body>
</html>
"""


def build_inline_widget_html() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
<style>
  body { margin: 0; padding: 0; background: transparent; color: var(--foreground); font-size: 13px; }
  .serif { font-family: Georgia, "Times New Roman", Times, serif; }
</style>
</head>
<body>
<div class="p-4 border border-[var(--border)] bg-[var(--card)] space-y-3.5" style="border-top: 3px solid #0f172a;">
  <div class="flex flex-wrap items-baseline justify-between gap-2 pb-2 border-b border-[var(--border)]">
    <div>
      <div class="text-xs font-bold uppercase tracking-wider" style="color:#b91c1c;">COMPLETE v2 MASTER AUDIT · WAVES 1–4 (1,000 EMPIRICAL PAPERS + 40 CONTROLS)</div>
      <div class="serif text-base font-bold text-[var(--foreground)] mt-0.5">Post-2020 Empirical Entomology Scientific Integrity Snapshot</div>
    </div>
    <div class="text-xs font-semibold" style="color:#1d4ed8;">95.7% Empirical Purity · 99.0% Full-Text Coverage</div>
  </div>

  <!-- 4 Crisp KPI Cells -->
  <div class="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
    <div class="p-2.5 border border-[var(--border)] bg-[var(--background)]">
      <div class="text-xs font-semibold text-[var(--muted-foreground)]">Level 3 Misconduct</div>
      <div class="serif text-2xl font-bold mt-0.5" style="color:#b91c1c;">4.2%</div>
      <div class="text-xs text-[var(--muted-foreground)]">42 / 1,000 (1,948 cit)</div>
    </div>
    <div class="p-2.5 border border-[var(--border)] bg-[var(--background)]">
      <div class="text-xs font-semibold text-[var(--muted-foreground)]">Level 2 Serious (Not Fraud)</div>
      <div class="serif text-2xl font-bold mt-0.5" style="color:#1d4ed8;">31.2%</div>
      <div class="text-xs text-[var(--muted-foreground)]">312 / 1,000 (17,376 cit)</div>
    </div>
    <div class="p-2.5 border border-[var(--border)] bg-[var(--background)]">
      <div class="text-xs font-semibold text-[var(--muted-foreground)]">2024–2026 L3 Surge</div>
      <div class="serif text-2xl font-bold mt-0.5" style="color:#b91c1c;">2.5×</div>
      <div class="text-xs text-[var(--muted-foreground)]">5.5% vs 2.2% (peak 6.9%)</div>
    </div>
    <div class="p-2.5 border border-[var(--border)] bg-[var(--background)]">
      <div class="text-xs font-semibold text-[var(--muted-foreground)]">Blind Control Catch</div>
      <div class="serif text-2xl font-bold mt-0.5 text-[var(--foreground)]">100%</div>
      <div class="text-xs text-[var(--muted-foreground)]">20/20 traps · 0/30 missed L3</div>
    </div>
  </div>

  <!-- Wave-by-Wave Consistency Bar Strip -->
  <div class="space-y-1.5">
    <div class="flex justify-between text-xs font-semibold text-[var(--muted-foreground)]">
      <span>Wave-by-Wave Reproducibility (4 × 250 Independent Empirical Papers)</span>
      <span>1,329 False Alarms Pruned by Skeptic</span>
    </div>
    <div class="grid grid-cols-4 gap-2 text-xs">
      <div class="p-2 border border-[var(--border)] bg-[var(--background)]">
        <div class="font-bold">Wave 1</div>
        <div><span style="color:#b91c1c" class="font-bold">3.6% L3</span> · <span style="color:#1d4ed8" class="font-bold">29.2% L2s</span></div>
      </div>
      <div class="p-2 border border-[var(--border)] bg-[var(--background)]">
        <div class="font-bold">Wave 2</div>
        <div><span style="color:#b91c1c" class="font-bold">4.0% L3</span> · <span style="color:#1d4ed8" class="font-bold">28.4% L2s</span></div>
      </div>
      <div class="p-2 border border-[var(--border)] bg-[var(--background)]">
        <div class="font-bold">Wave 3</div>
        <div><span style="color:#b91c1c" class="font-bold">4.4% L3</span> · <span style="color:#1d4ed8" class="font-bold">32.8% L2s</span></div>
      </div>
      <div class="p-2 border border-[var(--border)] bg-[var(--background)]">
        <div class="font-bold">Wave 4</div>
        <div><span style="color:#b91c1c" class="font-bold">4.8% L3</span> · <span style="color:#1d4ed8" class="font-bold">34.4% L2s</span></div>
      </div>
    </div>
  </div>

  <!-- Cleanest vs Highest-Risk Journal Contrast -->
  <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs">
    <div class="p-2.5 border border-[var(--border)] bg-[var(--background)]" style="border-left: 3px solid #1d4ed8;">
      <div class="font-bold" style="color:#1d4ed8;">0.0% Level 3 Flagship Venues (Detected Blind)</div>
      <div class="text-[var(--muted-foreground)] mt-0.5"><em>PNAS</em> (n=39, 7.7% L2s) · <em>eLife</em> (n=11, 9.1%) · <em>Current Biology</em> (n=17, 11.8%) · <em>Nature Comm.</em> (n=26, 15.4%) · <em>Insect Conserv. Divers.</em> (n=12, 8.3%)</div>
    </div>
    <div class="p-2.5 border border-[var(--border)] bg-[var(--background)]" style="border-left: 3px solid #b91c1c;">
      <div class="font-bold" style="color:#b91c1c;">Highest-Risk Venues (n ≥ 10 Audited Papers)</div>
      <div class="text-[var(--muted-foreground)] mt-0.5"><em>Antioxidants</em> (14.3% L3 · 71.4% comb.) · <em>Front. Microbiol.</em> (10.5% L3) · <em>Scientific Reports</em> (10.2% L3 · 44.1% comb.) · <em>Insects</em> (5.3% L3 · 58.4% comb.)</div>
    </div>
  </div>
</div>
</body>
</html>
"""


def build_report_markdown() -> str:
    top = [p for p in MASTER if p["cohort"] == "top_empirical_v2"]
    l3_all = sorted([p for p in top if p["final_triage_tier"] == "L3_misconduct"], key=lambda x: (-x["cited_by_count"], x["wave"]))
    l2s_top25 = sorted([p for p in top if p["final_triage_tier"] == "L2_serious"], key=lambda x: (-x["cited_by_count"], x["wave"]))[:25]
    cal = SUMMARY["calibration"]
    p1 = SUMMARY.get("phase1_context", {})

    lines: list[str] = []
    lines.append("# Forensic Audit of 1,000 Post-2020 Empirical Entomology Publications (v2 Master Report)")
    lines.append("")
    lines.append(
        "> [!IMPORTANT]\n"
        "> **Headline Scope & Core Finding:** Across **1,000 unique post-2020 original empirical and quantitative meta-analysis entomology papers** "
        f"(2020–2026; **{SUMMARY['citations']['total_top_1000']:,} total citations**; **{SUMMARY['strict_empirical_purity_pct']}%** strict empirical purity; "
        f"**{SUMMARY['avg_fulltext_coverage_pct']}%** full-text coverage; plus **40 sealed calibration controls** = **1,040 v2 papers** and **1,155 papers** cumulatively with Phase 1), "
        f"our triple-blind forensic pipeline verified **{SUMMARY['l3_count']} unretracted papers ({SUMMARY['l3_rate_pct']}%, {SUMMARY['citations']['total_l3_42_papers']:,} citations)** with unmistakable **Level 3 Misconduct Indicators** "
        f"and **{SUMMARY['l2_serious_count']} papers ({SUMMARY['l2_serious_rate_pct']}%, {SUMMARY['citations']['total_l2_serious_312_papers']:,} citations)** with **Level 2 Serious Analytical Errors (*Error ≠ Fraud*)**."
    )
    lines.append("")
    lines.append(
        "**Interactive \"Clean White PDF\" Dashboard (with Dark Mode Toggle, Plain-English Glossary & Full 1,040-Paper Searchable Registry):** "
        "[master_1000_dashboard.html](file:///Users/tuckerchambers/.gemini/antigravity/brain/e9d9e95d-5518-474c-9194-1d5b8ec61e04/master_1000_dashboard.html) · "
        "**Complete CSV Export:** [master_1000_registry.csv](file:///Users/tuckerchambers/Developer/antigravity-projects/ento-audit/reports/v2/master_1000/master_1000_registry.csv)"
    )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 1. Executive Summary & Cross-Wave Landscape")
    lines.append("")
    lines.append(f"![Entomology Integrity Audit v2 Master Landscape & Trends]({ARTIFACT_DIR}/master1000_fig1_landscape_and_trends.png)")
    lines.append("")
    lines.append("### Plain-English Guide: What Our Two Core Categories Mean")
    lines.append("- **Level 3 — Misconduct Indicator (`42 / 1,000 = 4.2%`):** Objective documentary evidence that cannot plausibly come from ordinary scientific mistakes or typos—such as reusing brightness-shifted microscope photos across different experimental groups, pasting identical Petri dishes across four bacterial species, stripping four minus signs from a regression table so the math implies `250.7%` variance explained, copying 40 insects twice to pretend the sample size was 80, generating fake error bars with a flat percentage formula, or leaking verbatim ChatGPT replies into published Discussion sections.")
    lines.append("- **Level 2 — Serious Analytical Error (`312 / 1,000 = 31.2%`; *Error ≠ Fraud*):** Transparent, reproducible mistakes in genuine research that still flip a paper's headline claim or distort measurements by `10×` to `10,000×`—such as flipping a fraction upside down in a mating formula (`41.3×` inflation), mixing up micrograms per liter with micrograms per milliliter (`1,000×` dose error), mislabeling soil percentages as parts-per-million (`10,000×` error), or running statistical tests backwards in software.")
    lines.append("- **Minor Limitations / Clean (`646 / 1,000 = 64.6%`):** Papers with solid core conclusions or only routine minor reporting/design limitations that do not overturn headline claims.")
    lines.append("")
    lines.append("### Cross-Wave Reproducibility & Temporal Surge (2020–2026)")
    lines.append("")
    lines.append("| Wave (250 Empirical + 10 Controls) | Strict Empirical Purity | Level 3 Misconduct | Level 2 Serious (Not Fraud) | Planted Traps Caught | Clean Spot Missed L3 | False Alarms Pruned |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for w in SUMMARY["by_wave"]:
        lines.append(f"| **Wave {w['wave']}** | {w['purity_pct']}% | **{w['l3']} ({w['l3_pct']}%)** | {w['l2_serious']} ({w['l2_serious_pct']}%) | 5 / 5 (100%) | 0 | {w['refuted_fps']} |")
    lines.append(f"| **ALL v2 (1,000 Empirical + 40 Controls)** | **{SUMMARY['strict_empirical_purity_pct']}%** | **{SUMMARY['l3_count']} ({SUMMARY['l3_rate_pct']}%)** | **{SUMMARY['l2_serious_count']} ({SUMMARY['l2_serious_rate_pct']}%)** | **20 / 20 (100%)** | **0 / 30 (0.0%)** | **{SUMMARY['total_refuted_false_positives']:,}** |")
    lines.append("")
    lines.append(
        "**Three Major Structural Patterns:**\n"
        "1. **Rock-Solid Reproducibility Across Independent Waves:** Four independent 250-paper waves converged tightly between `3.6%` and `4.8%` Level 3 (`4.2%` overall) and `28.4%` to `34.4%` Level 2 Serious (`31.2%` overall), with a smooth upward gradient as sampling stepped down citation-impact strata from Wave 1 to Wave 4.\n"
        "2. **A 2.5× Post-2023 Surge in Misconduct Indicators:** Across balanced annual cohorts (`136–151` papers/year), Level 3 prevalence jumped from **`1.5%` (2020)** and **`2.9%` (2021)** to **`6.9%` (2024)** and **`5.4%` (2025)** (`5.5%` average across 2024–2026 vs. `2.2%` in 2020–2021). Several 2024–2026 L3 papers contain verbatim AI prompt leaks, fabricated reference dumps, and automated template tables.\n"
        "3. **Citation Impact of Unretracted Problems:** The `42` unretracted Level 3 papers have already accumulated **`1,948` citations**, while the `312` Level 2 Serious Error papers carry **`17,376` citations** across the scientific literature."
    )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 2. Blind Journal Stratification (20 Venues with ≥10 Empirical Papers)")
    lines.append("")
    lines.append(f"![Journal Stratification Across 20 Venues]({ARTIFACT_DIR}/master1000_fig2_journal_stratification.png)")
    lines.append("")
    lines.append(
        "During auditing, every paper was stripped of journal prestige cues and evaluated strictly from internal text, tables, raw Excel supplements, and figures. "
        "Yet once unblinded, **editorial rigor separated journals by more than an order of magnitude:**\n"
        "- **Zero-L3 Flagship Venues (`0.0%` L3 & `<16%` L2 Serious):** *Proceedings of the National Academy of Sciences* (`n = 39`, `0%` L3, `7.7%` L2s), *Insect Conservation and Diversity* (`n = 12`, `0%` L3, `8.3%` L2s), *eLife* (`n = 11`, `0%` L3, `9.1%` L2s), *Journal of Insects as Food and Feed* (`n = 11`, `0%` L3, `9.1%` L2s), *Current Biology* (`n = 17`, `0%` L3, `11.8%` L2s), and *Nature Communications* (`n = 26`, `0%` L3, `15.4%` L2s).\n"
        "- **Highest-Risk High-Volume Venues:** *Antioxidants* (`n = 14`, **`14.3%` L3**, `71.4%` combined), *Frontiers in Microbiology* (`n = 19`, **`10.5%` L3**), *Scientific Reports* (`n = 59`, **`10.2%` L3**, `44.1%` combined), *Insects* (`n = 113`, **`5.3%` L3**, `58.4%` combined), *PLoS ONE* (`n = 26`, `3.8%` L3, `53.8%` combined), and *Applied Sciences* (`n = 10`, `0%` L3, **`80.0%` L2 Serious**)."
    )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 3. Primary-Verified Level 3 Misconduct Proofs (Plain-English Deep Dives)")
    lines.append("")
    lines.append(f"![Primary-Verified Level 3 Misconduct Proofs]({ARTIFACT_DIR}/master1000_fig3_l3_visual_and_math_proofs.png)")
    lines.append("")
    lines.append("### Spotlight Case 1 — *Climate seasonality drives ant–plant–herbivore interactions via plant phenology in an extrafloral nectary-bearing plant community* (*Journal of Ecology*, 2020, 102 citations)")
    lines.append("- **DOI:** [https://doi.org/10.1111/1365-2745.13492](https://doi.org/10.1111/1365-2745.13492) (Wave 4)")
    lines.append("- **Plain-English Explanation of the Method:** In a regression or Structural Equation Model (SEM), **R-squared (R²)** acts like a pie chart measuring what percentage of the ups and downs in ant numbers is explained by rainfall, temperature, and plant nectar. Explained variation plus leftover error must always equal 100% — it is mathematically impossible for a real dataset to explain more than 100% of itself. Likewise, once statistical software computes a test score (`z`), the two-tailed probability (**p-value**) is locked in by an exact bell-curve formula.")
    lines.append("- **What Breaks & What It Implies:** Reconstructing the exact 6×6 correlation matrix from Table 3 shows that **all four minus signs** on the *Rainfall → Ants* row (`−0.834, −2.390, −0.834, −0.433`) were stripped before publication so the paper could claim rainfall boosts ant abundance. Leaving those signs positive forces an impossible **`R² = 250.7%`** (negative unexplained error of `−150.7%`), whereas restoring the minus signs uniquely reproduces Figure 3's `R² = 0.85`, `CFI = 0.978`, `SRMR = 0.010`, and all 13 standard errors to 3–4 digits. Four lines lower in the exact same table, the **only p-value error across all 17 rows** changes the paper's flagship indirect effect (`Ind1`, `z = 1.859`, exact two-tailed **`p = 0.063`** — not statistically significant) to **`p = 0.043`** (starred as significant in Figure 3 and the Abstract).")
    lines.append("")
    lines.append("### Spotlight Case 2 — *A comparative study of the toxic effect of ZIF-8 and ZIF-L on the colonization and decomposition of shaded outdoor mice carrions by arthropods* (*Scientific Reports*, 2022, 51 citations)")
    lines.append("- **DOI:** [https://doi.org/10.1038/s41598-022-18322-5](https://doi.org/10.1038/s41598-022-18322-5) (Wave 4)")
    lines.append("- **What Breaks (Primary Visually Verified):** Published microscopy panels **Figure 6h** and **Figure 6i** (claimed to show distinct experimental treatments) are literally the **exact same histology photograph** with brightness/exposure turned up in panel `i` — every cell cluster, dark droplet, and lower-left filament matches pixel-for-pixel (see Plate 3, Panel A). In addition, the *Fresh stage* and *Bloat stage* ZIF-8 mouse photos in Figure 5 are the exact same photograph, and manual edits to Table 3 produce impossible `116%–135%` row percentage totals.")
    lines.append("")
    lines.append("### Spotlight Case 3 — *Propolis nanoemulsion extract from celebes stingless bee (Tetragonula biroi) phytochemistry and antibacterial analysis to periodontopathogen bacteria* (*Journal of Oral Biology and Craniofacial Research*, 2025, 18 citations)")
    lines.append("- **DOI:** [https://doi.org/10.1016/j.jobcr.2025.03.013](https://doi.org/10.1016/j.jobcr.2025.03.013) (Wave 3)")
    lines.append("- **What Breaks (Primary Visually Verified):** Figures 2, 3, 4, and 5 purport to show separate laboratory experiments against **four completely different oral bacterial species** — yet the microcentrifuge tubes (Panel A), all ten Petri dishes (Panel B), and the disk-diffusion plate (Panel C) are **pixel-identical copies** reused across every species (tube #1 in the *A. actinomycetemcomitans* figure still bears the handwritten marker label **`'1 Pg'`** for *P. gingivalis* — see Plate 3, Panel B), accompanied by an altered Malvern Zetasizer particle-size printout concealing a failed dispersion (`PdI = 0.923`).")
    lines.append("")
    lines.append("### Spotlight Case 4 — *Potential Global Distribution of Daktulosphaira vitifoliae under Climate Change Based on MaxEnt* (*Insects*, 2021, 58 citations)")
    lines.append("- **DOI:** [https://doi.org/10.3390/insects12040347](https://doi.org/10.3390/insects12040347) (Wave 2)")
    lines.append("- **Plain-English Explanation & Proof:** When a paper publishes a 20×20 table of correlations between climate variables in an Excel file (`Table S2.xlsx`), those numbers must obey basic 3D geometry (a **positive semi-definite matrix**). Our automated Excel digit-splicing detector caught post-submission manual tampering inside `Table S2.xlsx` that broke **28 mathematical triangle-inequality triplets** and made the correlation matrix geometrically impossible — alongside mislabeling `1.94 × 10⁸ km²` of unsuitable land (larger than Earth's entire land area!) as suitable pest habitat.")
    lines.append("")
    lines.append("### Spotlight Case 5 — *Biotic Potential Induced by Different Host Plants in the Fall Armyworm, Spodoptera frugiperda* (*Insects*, 2022, 53 citations) & Synthetic Error-Bar Templates Across Waves 1–4")
    lines.append("- **DOIs:** [10.3390/insects13100921](https://doi.org/10.3390/insects13100921) (Wave 4) · [10.1016/j.lwt.2024.117062](https://doi.org/10.1016/j.lwt.2024.117062) (Wave 1) · [10.1038/s41598-025-98254-y](https://doi.org/10.1038/s41598-025-98254-y) (Wave 1) · [10.3390/toxics10030104](https://doi.org/10.3390/toxics10030104) (Wave 1) · [10.3390/insects17020162](https://doi.org/10.3390/insects17020162) (Wave 2)")
    lines.append("- **What Breaks:** In *Insects* (2022, 53 cit), **40 real insects were copy-pasted twice across all four host plants to fabricate `n = 80`** — artificially shrinking error bars and inflating statistical significance. Across four additional independent unretracted papers, real experimental scatter was replaced by **flat spreadsheet percentage formulas**: `33/34` cricket and locust rows equal an exact `14.0%` commercial lab margin (*LWT* 2024); all `19/19` mealworm diets obey `SE = 12.45% × Mean` (`p = 3.2×10⁻⁴³`) while protein + carbs + fat sum to `129.9%` of body weight (*Scientific Reports* 2025); all `16/16` honeybee head enzyme rows are exact integer percentages of `13.000` (`p ≈ 2×10⁻³²`, *Toxics* 2022); and all `9/9` essential-oil IC50 rows obey a hardcoded `0.43%` relative standard error (*Insects* 2026).")
    lines.append("")
    lines.append("### Spotlight Case 6 — Repeat Self-Citation Ring Independently Caught Twice Blind Across Waves 2 & 4")
    lines.append("- **Wave 2 (`2024`, 41 cit):** [*New results of testing the attractant EFETOV-2 in the Far East of Russia, Siberia and South Africa*](https://doi.org/10.37828/em.2024.71.35) (*Ecologica Montenegrina*) — **`89.4%`** of the entire bibliography cites the first author, including a 28-paper unrelated self-citation dump in one sentence.")
    lines.append("- **Wave 4 (`2026`, 4 cit):** [*Attraction of Metzneria lappella (Linnaeus, 1758) to EFETOV-2, a synthetic sex attractant of Zygaenidae species*](https://doi.org/10.37828/em.2026.97.7) (*Ecologica Montenegrina*) — **`87.8%` (`65/74`)** of references are co-authored by the first author, including 13 chronologically impossible pre-2017 papers cited for a 2017 classification.")
    lines.append("")
    lines.append("### Complete Registry of All 42 Unretracted Level 3 Misconduct Indicator Papers (Waves 1–4)")
    lines.append("")
    lines.append("| # | Wave | Full Published Paper Title (Clickable DOI) | Journal (Year) | Cit | Primary Verified Misconduct Indicator |")
    lines.append("|---:|:---:|---|---|---:|---|")
    for idx, p in enumerate(l3_all, 1):
        hl = next((f["headline"] for f in p.get("confirmed_findings", []) if f.get("severity") == 3), p.get("executive_summary", "")[:110])
        title_clean = p["paper_title"].replace("|", "—").replace("\n", " ")
        hl_clean = hl.replace("|", "—").replace("\n", " ")[:135]
        lines.append(f"| {idx} | W{p['wave']} | [{title_clean}]({p['paper_url']}) | *{p['journal']}* ({p['publication_year']}) | {p['cited_by_count']} | {hl_clean} |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 4. Flagship Level 2 Serious Analytical Errors (*Error ≠ Fraud*)")
    lines.append("")
    lines.append(f"![Flagship Level 2 Serious Analytical Errors]({ARTIFACT_DIR}/master1000_fig4_l2_serious_impact.png)")
    lines.append("")
    lines.append(
        "Nearly one-third of all audited empirical entomology papers (**`312 / 1,000 = 31.2%`**, accumulating **`17,376` citations**) contain objective, verifiable mathematical, unit, or coding errors **without evidence of fraud**. "
        "Separating these sharply from Level 3 misconduct is essential: honest scientists make coding bugs and unit conversion slips, and catching them systematically is how peer review improves.\n\n"
        "### Top 25 Highest-Citation Level 2 Serious Error Papers (Waves 1–4)"
    )
    lines.append("")
    lines.append("| # | Wave | Full Published Paper Title (Clickable DOI) | Journal (Year) | Cit | Primary Verified Analytical / Math / Coding Error |")
    lines.append("|---:|:---:|---|---|---:|---|")
    for idx, p in enumerate(l2s_top25, 1):
        hl = next((f["headline"] for f in p.get("confirmed_findings", []) if f.get("severity", 0) >= 2), p.get("executive_summary", "")[:110])
        title_clean = p["paper_title"].replace("|", "—").replace("\n", " ")
        hl_clean = hl.replace("|", "—").replace("\n", " ")[:135]
        lines.append(f"| {idx} | W{p['wave']} | [{title_clean}]({p['paper_url']}) | *{p['journal']}* ({p['publication_year']}) | {p['cited_by_count']} | {hl_clean} |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 5. Methodology, Triple-Blind Validation & Cumulative Context")
    lines.append("")
    lines.append(
        "1. **Deduplicated Open-Access Sourcing & Dual Gate:** All candidate papers were indexed via [OpenAlex](https://openalex.org) (2020–2026, subfield 1109 *Insect Science* + 16 dedicated entomology journals; zero overlap across Phase 0, Phase 1, and Waves 1–4; hard biomedical cap `≤ 15%`, actual `3.6%`). Every downloaded PDF passed a deterministic Title/DOI match check and an Empirical/Meta-Analysis Structure Gate before any AI tokens were spent, achieving **`95.7%` strict empirical purity** and **`98.96%` average full-text coverage**.\n"
        "2. **Three-Tier Forensic Pipeline:**\n"
        "   - **Tier 0 v3 (Deterministic Local Forensics):** Zero-truncation blinded text extraction, Excel digit-splicing detection, integer-% SD template detection, zero-variance p-value checks, GRIM/statcheck parsing, photo-only text-masked copy-move & cross-paper pHash scanning, tortured-phrase detection, and offline Retraction Watch bibliography screening.\n"
        "   - **Tier 1 (High-Speed Blinded Screener):** Full-manuscript structured triage focusing strictly on `L3_misconduct` and `L2_serious` conclusion-reversing / order-of-magnitude errors.\n"
        "   - **Tier 2 (Adversarial Multimodal Skeptic — `523` Deep Audits):** Reviews 100% of `L3_misconduct`, 100% of `L2_serious`, 100% of high-precision Tier 0 triggers, plus a 5% random clean calibration sample (`30` papers) using Python recalculations and direct figure inspection to actively disprove tentative alarms (**`1,329` false positives refuted**).\n"
        f"3. **Triple-Blind Calibration Proof:** Across all 4 waves (`40` sealed controls + `30` random clean audits), the pipeline caught **`{cal['synthetic_caught']}` (`100%`)** un-watermarked synthetic traps and **`{cal['retracted_content_flawed_caught']}` (`92.9%`)** content-flawed retractions, cleared **`{cal['retracted_admin_ethics_cleared']}`** administrative/ethics/off-manuscript retractions without false L3 accusations, and missed **`{cal['clean_5pct_missed_l3']} / {cal['clean_5pct_sample_n']}` (`0.0%`)** Level 3 papers in random clean spot-audits.\n"
        f"4. **Grand Cumulative Context (Phase 1 + v2 Waves 1–4):** Combining our earlier Phase 1 pilot (`100` ultra-top papers + `15` controls; `12` unretracted L3 papers including flagship *Nature* 2023 and *Nature Communications* 2026 findings) with our 1,000-paper v2 study yields **`{p1.get('grand_total_audited_all_phases', 1155):,}` total triple-blind audited papers** (`{p1.get('grand_top_n', 1100):,}` unretracted post-2020 studies) and **`{p1.get('grand_l3', 54)}` primary-verified unretracted Level 3 misconduct indicator papers (`4.9%`)**."
    )
    lines.append("")
    lines.append("> [!NOTE]")
    lines.append("> **Complete 1,040-Paper Clickable Registry & Data Files:** All 1,040 v2 papers with clickable DOI URLs, full titles, verdicts, and expandable audit summaries are browsable and filterable inside [master_1000_dashboard.html](file:///Users/tuckerchambers/.gemini/antigravity/brain/e9d9e95d-5518-474c-9194-1d5b8ec61e04/master_1000_dashboard.html) and exported in [master_1000_registry.csv](file:///Users/tuckerchambers/Developer/antigravity-projects/ento-audit/reports/v2/master_1000/master_1000_registry.csv) and [master_1000_audit.json](file:///Users/tuckerchambers/Developer/antigravity-projects/ento-audit/reports/v2/master_1000/master_1000_audit.json). Bibliographic metadata and open-access links were sourced from [OpenAlex](https://openalex.org).")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    export_csv()
    spotlights, registry = build_compact_records()
    dash_html = build_dashboard_html(spotlights, registry)
    inline_html = build_inline_widget_html()
    report_md = build_report_markdown()

    # Save local copies in reports/v2/master_1000/
    (OUT_DIR / "master_1000_dashboard.html").write_text(dash_html, encoding="utf-8")
    (OUT_DIR / "master_1000_inline_summary.html").write_text(inline_html, encoding="utf-8")
    (OUT_DIR / "master_1000_findings_report.md").write_text(report_md, encoding="utf-8")

    # Save full dashboard directly to artifact dir (then we'll register ArtifactMetadata cleanly via edit_file)
    (ARTIFACT_DIR / "master_1000_dashboard.html").write_text(dash_html, encoding="utf-8")

    print(f"Built master_1000_dashboard.html: {len(dash_html):,} bytes ({len(spotlights)} spotlights, {len(registry)} registry rows)")
    print(f"Built master_1000_inline_summary.html: {len(inline_html):,} bytes")
    print(f"Built master_1000_findings_report.md: {len(report_md):,} bytes ({len(report_md.splitlines())} lines)")


if __name__ == "__main__":
    main()
