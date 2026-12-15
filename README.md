# Scientific Integrity Audits — Lean v3 Triple-Blind Forensic Pipeline

Transparent, reproducible, triple-blind scientific integrity audits of the highest-impact open-access empirical literature (`2006–2026`), strictly separating **Level 2 Serious Analytical Errors (*Error ≠ Fraud*)** from **Level 3 Apparent Misconduct Indicators**, with triangulated **research grant disclosures** and **third-party AI-verifiable case dossiers** for every apparent Level 3 case.

---

## Published Audits (`2,000` Top-Cited Empirical Papers, `2.62 Million` Combined Citations)

| Audit Cohort | Papers (`2006–2026`) | Combined Citations | Level 3 Apparent Misconduct | Level 2 Serious Honest Errors | Blind Synthetic Traps Caught | Full Report & Dashboard |
|---|---:|---:|---:|---:|---:|---|
| **1. Top 1,000 Entomology** | `1,000` | `269,587` | **`9` (`0.90%`)** | **`46` (`4.60%`)** | `10 / 10` (`100%`) | [README](audits/entomology_top1000_2006/README.md) · [Dashboard HTML](audits/entomology_top1000_2006/dashboard.html) · [CSV](audits/entomology_top1000_2006/registry.csv) |
| **2. Top 1,000 *Nature* & *Science*** | `1,000` | `2,350,420` | **`1` (`0.10%`)** | **`9` (`0.90%`)** | `5 / 5` (`100%`) | [README](audits/nature_science_top1000_2006/README.md) · [Dashboard HTML](audits/nature_science_top1000_2006/dashboard.html) · [CSV](audits/nature_science_top1000_2006/registry.csv) |

*(Cumulative blind synthetic trap sensitivity across all five Lean v3 audits—Gordon Lab, Tsutsui Lab, Entomology Top-500, Entomology Top-1,000, and Nature & Science Top-1,000: **`25 / 25` = `100.0%`**.)*

---

## Key Empirical Findings

1. **9× Lower Misconduct & 5.1× Lower Serious Error in *Nature* & *Science* vs. Entomology Top-1,000:**
   - Top-1,000 *Nature* & *Science* (`2006–2026`, median `1,629` citations): **`0.10%` L3** (`1/1,000`) and **`0.90%` L2 Serious** (`9/1,000`).
   - Top-1,000 Entomology (`2006–2026`, median `208` citations): **`0.90%` L3** (`9/1,000`) and **`4.60%` L2 Serious** (`46/1,000`).
   - Post-2020 Entomology (`2020–2026`, v2 `n = 1,000` benchmark): **`4.20%` L3** (`42/1,000`) and **`31.20%` L2 Serious** (`312/1,000`).
2. **Paper Importance Gradient (Citation Rank):**
   - In Top-1,000 Entomology, the top `300` most-cited landmark papers (`263–2,102` citations) had **`0 / 300` (`0.0%`)** L3 misconduct; L3 rises monotonically down the citation rankings to **`4.0%`** in Ranks `901–1,000` (Spearman `ρ = +0.72, p = 0.018`).
3. **The Journal Prestige Split (Entomology Top-1,000, `100%` OpenAlex Prestige Coverage):**
   - Honest analytical errors (`L2_serious`) drop **`10.8×`** from lower-impact/niche journals (`14.86%` for `2yr-IF < 2.5`) to elite flagships (`1.38%` for `2yr-IF ≥ 10`).
   - Detected L3 misconduct peaks in Elite Flagships (`2.07%`: *Nature* `1/30`, *Nature Communications* `2/35`) — driven by high-stakes publication pressure combined with *Nature* Portfolio's mandatory raw Excel **Source Data**, which exposes formula overrides and digit splicing hidden in flat-chart journals.
4. **Every Apparent Level 3 Case Includes Verified Funding / Grant Disclosures:**
   - All `10` apparent L3 cases across both 1,000-paper audits (`9` Entomology + `1` *Nature* 2011) were triangulated across **four sources** (OpenAlex, CrossRef, Europe PMC `grantsList`, and verbatim PDF Acknowledgments/Funding text), documenting exact grant IDs from **NIH** (`DP1OD006415`, `R01 DK076760/DK081405/DK094641`, `R01 HL076746`, `R01 AI026918`), **USDA-NIFA** (`2014-67013-21784`), **NSFC**, **Chinese Academy of Sciences**, **NRF Korea**, **DAAD**, **HHMI**, and **Hacettepe University**.

---

## Independent Third-Party & AI Agent Verification Guide

Every apparent Level 3 case is packaged in its own self-contained folder under `audits/<cohort>/l3_cases/<case_slug>/`:

```text
audits/
├── entomology_top1000_2006/
│   ├── README.md                  # Full narrative report & embedded charts
│   ├── dashboard.html             # Standalone "Clean White PDF" interactive dashboard (with Dark Mode)
│   ├── registry.csv / .json       # All 1,000 empirical papers + 25 sealed controls
│   ├── figures/                   # High-resolution PNG charts
│   └── l3_cases/
│       ├── INDEX.json             # Machine-readable manifest for third-party AI agents
│       └── 01..09_<case_slug>/
│           ├── case_dossier.md    # Plain-English walkthrough + Grants table + AI review prompt
│           ├── evidence.json      # Strict JSON schema (verbatim quotes, locations, SHA-256, grants)
│           ├── verify.py          # Standalone deterministic Python proof (where applicable)
│           └── evidence_crop.png  # Fair-use visual excerpt (where applicable)
└── nature_science_top1000_2006/
    ├── README.md
    ├── dashboard.html
    ├── registry.csv / .json
    ├── figures/
    └── l3_cases/
        ├── INDEX.json
        └── 01_rank869_nature_2011_nature10653/
            ├── case_dossier.md
            ├── evidence.json
            ├── verify.py
            └── evidence_crop.png
```

### Quick Reproduction (Deterministic `verify.py` Suite)

```bash
# Run all standalone mathematical / spreadsheet forensic verifiers
for f in audits/*/l3_cases/*/verify.py; do
  echo "=== $f ==="
  uv run "$f"
done
```

### Methodology Summary (Lean v3 Pipeline)
1. **Strict Open-Access Legal Retrieval & Dual Gate:** OpenAlex + Europe PMC metadata; verifies every downloaded PDF matches its target DOI/title and contains genuine empirical data/methods (rejecting narrative reviews, news, editorials, and errata).
2. **Triple-Blind Locking:** Strips titles, authors, journals, DOIs, and acknowledgments into opaque IDs, mixing in un-watermarked synthetic traps and retracted controls.
3. **Tier 0 v4 Deterministic Forensics (Zero AI Tokens):** Scans PDF text, raster figures (CLAHE-SIFT + ZNCC subpanel duplicate detection), and supplementary `.xlsx/.csv` files (live formula overrides, digit splicing, non-PSD correlation matrices, flat-CV SD templates, statcheck, GRIM) + Smart Manuscript Trimmer (`66%–72%` token reduction).
4. **Tier 1 Single-Turn Flash → Tier 2A Flash Skeptic → Tier 2B Pro Multimodal Skeptic:** Only `4.9%–7.9%` of papers require Pro/frontier review; adversarial skeptics actively attempt to disprove tentative flags (pruning `1,142` false alarms across these two audits).

---

## Disclaimer & Attribution
- **Scientific Standard:** Apparent Level 3 misconduct indicators document objective, independently verifiable numerical, tabular, spreadsheet, or visual anomalies for transparent peer and third-party review. Formal determinations of research misconduct rest solely with journals, editors, and institutions.
- **Copyright Hygiene:** Raw full-text PDFs and publisher supplements are excluded via `.gitignore`. All cases are identified by persistent DOIs for legal open-access retrieval.
- **Data Credits:** Bibliographic, open-access, citation, and journal-prestige metadata sourced via [OpenAlex](https://openalex.org), [CrossRef](https://www.crossref.org), [Europe PMC](https://europepmc.org), and [Retraction Watch](https://retractionwatch.com).
