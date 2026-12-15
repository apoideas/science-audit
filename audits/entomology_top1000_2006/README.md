# Top 1,000 Entomology Papers Since 2006 — Lean v3 Scientific Integrity Audit

> **Comprehensive 20-Year Audit (`2006–2026`):** `1,000` top-cited open-access original empirical research & quantitative meta-analysis entomology papers (`269,587` combined citations; `130–2,102` citations each) across `200` journals, audited using the triple-blind **Lean v3 Pipeline** (`Tier 0 v4` deterministic forensics → single-turn Flash `Tier 1` → Flash Skeptic `Tier 2A` → Pro Multimodal Skeptic `Tier 2B`). Papers previously audited under v3 (`492` overlapping Top-500 papers) are included without exclusion alongside `508` freshly audited papers (`100%` identical v3 methodology). Metadata via [OpenAlex](https://openalex.org), CrossRef, and Europe PMC.

## Executive Summary

| Metric | Result |
|---|---|
| **Empirical Papers Audited (`2006–2026`)** | **`1,000`** (`269,587` combined citations; range `130–2,102`) |
| **Level 3 — Apparent Misconduct Indicators** | **`9 / 1,000` (`0.90%`, `1,564` citations)** |
| **Level 2 — Serious Honest Analytical Errors (*Error ≠ Fraud*)** | **`46 / 1,000` (`4.60%`)** |
| **Journal Prestige Coverage (OpenAlex 2-Year Mean Citedness)** | **`1,000 / 1,000` (`100.0%`)** |
| **Blind Calibration — Synthetic Traps Caught** | **`10 / 10` (`100.0%`)** |
| **Blind Calibration — Retracted Controls Flagged Serious/L3** | **`10 / 15`** (remainder administrative/non-content retractions) |

---

## 1. Error & Misconduct Prevalence vs. Paper Importance (Citation Rank) and Era

![Citation rank deciles and 20-year trend](figures/fig1_citation_rank_and_20yr_trend.png)

**Plain-English Takeaway:**
- **Paper Importance Gradient:** The top `300` most-cited landmark entomology papers (`263–2,102` citations) had **`0 / 300` (`0.0%`)** apparent Level 3 misconduct. Misconduct rises steadily as you move down the citation rankings: **`0.8%`** (`4/500`) in Ranks `301–800`, jumping to **`2.5%`** (`5/200`) in Ranks `801–1,000` and peaking at **`4.0%`** (`4/100`) in Ranks `901–1,000` (Spearman rank trend `ρ = +0.76`). Honest Level 2 serious errors show the same pattern (`4.0%` in Ranks `1–200` → `7.0%` in Ranks `801–1,000`).
- **20-Year Trajectory:** Apparent misconduct jumped sharply after 2020 (`2020–2026`: `4.17%` vs. `0.45%` across `2006–2019`), independently confirming the post-2020 surge seen in our dedicated post-2020 audit.

---

## 2. Error & Misconduct Prevalence vs. Journal Prestige

![Journal prestige vs error prevalence](figures/fig2_journal_prestige_vs_errors.png)

**How Prestige Is Quantified:** We use **OpenAlex 2-Year Mean Citedness** (the standard open-access equivalent of the Clarivate 2-Year Journal Impact Factor — average citations received in a year by articles published in the prior two years) plus journal `h-index`, achieving `100%` (`1,000/1,000`) coverage.

**Plain-English Takeaway — The Prestige Split:**
1. **Honest Analytical Errors (`L2_serious`) drop `10.8×` as journal prestige rises:** from **`14.86%`** (`11/74`) in lower-impact/niche journals (`2yr-IF < 2.5`) down to **`1.38%`** (`2/145`) in Elite Flagships (`2yr-IF ≥ 10`). Stronger peer review and statistical screening dramatically reduce careless errors.
2. **Detected Misconduct (`L3_misconduct`) peaks in Elite Flagships (`2.07%`, `3/145` — *Nature* `1/30`, *Nature Communications* `2/35`):** Two forces explain this paradox: (a) extreme career pressure to clear the bar at flagship venues creates temptation to polish borderline results (`p = 0.0575` → `0.0023` via an Excel `=AVERAGE()` formula), and (b) **the Source-Data Transparency Bonus** — *Nature* and *Nature Communications* require authors to publish raw Excel Source Data spreadsheets, exposing spreadsheet manipulation that remains hidden in journals that only print flat bar graphs.
3. **Cleanest Major Venues (`0.0%` L3 AND `0.0%` L2 Serious):** *PLOS Genetics* (`0/42`), *eLife* (`0/25`), *PLOS Biology* (`0/23`), *PLOS NTD* (`0/17`), *PNAS* (`0/16`), *Genome Biology* (`0/12`), *Journal of Cell Biology* (`0/12`), *mBio* (`0/11`), and *Pest Management Science* (`0/10`).

---

## 3. Apparent Level 3 Misconduct Cases, Grants & Third-Party Verification Index

![L3 cases and funding overview](figures/fig3_l3_cases_and_grants.png)

Every case below links directly to its self-contained **third-party verification folder** (`case_dossier.md` + machine-readable `evidence.json` + standalone `verify.py` / `evidence_crop.png`) so external reviewers and AI agents can independently check every claim.

| # | Rank | Paper Title, Journal & Year | Citations | Supporting Grants / Funders | Core Forensic Finding | Dossier |
|---|---|---|---|---|---|---|
| 1 | #307 | **Jasmonate response decay and defense metabolite accumulation contributes to age-regulated dynamics of plant insect resistance** (*Nature Communications*, 2017) — [10.1038/ncomms13925](https://doi.org/10.1038/ncomms13925) | 261 | Chinese Academy of Sciences (XDB11030000) | Synthetic constant-percentage standard deviation templates across Supplementary Tables 1–6 (20 of 23 columns; 145 of 169 | [Dossier](l3_cases/01_rank307_nature_communications_2017_ncomms13925/case_dossier.md) |
| 2 | #441 | **Field resistance of Spodoptera litura (Lepidoptera: Noctuidae) to organophosphates, pyrethroids, carbamates and four newer chemistry insecticides in Hunan, China** (*Journal of Pest Science*, 2013) — [10.1007/s10340-013-0505-y](https://doi.org/10.1007/s10340-013-0505-y) | 219 | National Natural Science Foundation of China (NCET-10, 201203038); Program for New Century Excellent Talents in University (NCET-10) | Table 4 correlation matrix is mathematically impossible (negative eigenvalue = -0.226) due to targeted alteration of 4 c | [Dossier](l3_cases/02_rank441_journal_of_pest_scienc_2013_s10340_013_0505_y/case_dossier.md) + `verify.py` |
| 3 | #523 | **Larvicidal activity and possible mode of action of four flavonoids and two fatty acids identified in Millettia pinnata seed toward three mosquito species** (*Parasites & Vectors*, 2015) — [10.1186/s13071-015-0848-8](https://doi.org/10.1186/s13071-015-0848-8) | 204 | National Research Foundation; National Research Foundation of Korea | Extreme, physically impossible lack of random variation (binomial underdispersion) across 61 mosquito mortality experime | [Dossier](l3_cases/03_rank523_parasites_vectors_2015_s13071_015_0848_8/case_dossier.md) + `verify.py` |
| 4 | #701 | **High-resolution silkworm pan-genome provides genetic insights into artificial selection and ecological adaptation** (*Nature Communications*, 2022) — [10.1038/s41467-022-33366-x](https://doi.org/10.1038/s41467-022-33366-x) | 175 | National Natural Science Foundation of China (31830094, 32002229, U20A2058, SWURC2021001, CARS-18-ZJ0102); Natural Science Foundation of Cho | All six 'Sample 3' biological replicates in Fig. 7b are fabricated via live Excel =AVERAGE() formulas of Samples 1 and 2 | [Dossier](l3_cases/04_rank701_nature_communications_2022_s41467_022_33366_x/case_dossier.md) + `verify.py` |
| 5 | #807 | **New evidence showing that the destruction of gut bacteria by antibiotic treatment could increase the honey bee’s vulnerability to Nosema infection** (*PLOS ONE*, 2017) — [10.1371/journal.pone.0187505](https://doi.org/10.1371/journal.pone.0187505) | 159 | U.S. Department of Agriculture (2014-67013-21784); USDA-CAP grant (2014-67013-21784) | Systematic post-export manual falsification (digit-splicing) of 36 cells—sample sizes, degrees of freedom, and group mea | [Dossier](l3_cases/05_rank807_plos_one_2017_journal_pone_0187505/case_dossier.md) + `verify.py` |
| 6 | #944 | **Phenolic and free amino acid profiles of bee bread and bee pollen with the same botanical origin – similarities and differences** (*Arabian Journal of Chemistry*, 2021) — [10.1016/j.arabjc.2021.103004](https://doi.org/10.1016/j.arabjc.2021.103004) | 139 | Hacettepe Üniversitesi (FHD-2018-16748) | Fabricated three-template integer-percentage standard deviations across 149 of 154 phenolic cells in Table 2, with manua | [Dossier](l3_cases/06_rank944_arabian_journal_of_che_2021_j_arabjc_2021_103004/case_dossier.md) |
| 7 | #946 | **(E)-Nerolidol is a volatile signal that induces defenses against insects and pathogens in tea plants** (*Horticulture Research*, 2020) — [10.1038/s41438-020-0275-7](https://doi.org/10.1038/s41438-020-0275-7) | 139 | National Natural Science Foundation of China (CARS-23, 31401758); Modern Agricultural Technology Industry System of Shandong province (CARS- | Entire 6-plant phenotype photo in Fig. 5b is a 90° clockwise-rotated, cropped, darkened, and relabeled reuse of the Fig. | [Dossier](l3_cases/07_rank946_horticulture_research_2020_s41438_020_0275_7/case_dossier.md) |
| 8 | #962 | **Effect of Diet on the Growth Performance, Feed Conversion, and Nutrient Content of the House Cricket** (*Journal of Insect Science*, 2020) — [10.1093/jisesa/ieaa014](https://doi.org/10.1093/jisesa/ieaa014) | 138 | Deutscher Akademischer Austauschdienst; Kasetsart University; Universität Hohenheim | Mathematically impossible standard deviation (0.01 ± 0.17), 6×–1,103× ANOVA F-statistic mismatches across 13 of 20 nutri | [Dossier](l3_cases/08_rank962_journal_of_insect_scie_2020_ieaa014/case_dossier.md) + `verify.py` |
| 9 | #997 | **A tripartite rheostat controls self-regulated host plant resistance to insects** (*Nature*, 2023) — [10.1038/s41586-023-06197-z](https://doi.org/10.1038/s41586-023-06197-z) | 130 | National Key Research and Development Program of China (2016ZX08009, 2016YFD0100600, 2016YFD0100903, 2019B030302006); National Natural Scien | Systematic manual digit splicing of hardcoded RT-qPCR source data across six figures (Main Fig. 5e and Extended Data Fig | [Dossier](l3_cases/09_rank997_nature_2023_s41586_023_06197_z/case_dossier.md) |

---

## 4. Files in This Audit Directory (GitHub Review Guide)

- [`dashboard.html`](dashboard.html) — Standalone interactive **"Clean White PDF"** dashboard (with Light/Dark mode toggle, Print/Save-PDF, and searchable 1,000-paper registry).
- [`registry.csv`](registry.csv) / [`registry.json`](registry.json) — Complete dataset of all `1,000` empirical papers + `25` sealed calibration controls with citation ranks, OpenAlex journal prestige metrics, verdicts, and grant summaries.
- [`l3_cases/INDEX.json`](l3_cases/INDEX.json) — Machine-readable manifest of all `9` Level 3 case folders for automated third-party AI agent evaluation.
- `figures/` — High-resolution editorial PNG plates.

### Note on Raw Copyrighted PDFs
To respect publisher copyrights, raw full-text PDFs are excluded via `.gitignore`. Every paper is uniquely identified by its persistent DOI so any third party can legally retrieve the open-access PDF/supplements and run our verification scripts independently.
