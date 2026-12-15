# Case 01: Alternatively activated macrophages produce catecholamines to sustain adaptive thermogenesis

- **Audit Cohort:** Top 1,000 Nature & Science Papers Since 2006 (2006–2026)
- **Journal & Year:** *Nature* (2011)
- **Impact:** **1,166 citations** (Rank **#869** in cohort)
- **DOI:** [10.1038/nature10653](https://doi.org/10.1038/nature10653)
- **Journal Prestige (OpenAlex):** 2-Year Mean Citedness = `21.58` | `h-index` = `1983`
- **Classification:** `Level 3 — Apparent Misconduct Indicator` *(forensic anomaly documented for independent verification; formal misconduct findings rest with journals/institutions)*

---

## 1. Plain-English Summary (No Jargon)

Adversarial forensic adjudication of NS1K-0888 confirms one stark Level 3 data-integrity misconduct indicator while refuting the Level 3 fraud escalation on a second statistical flag. First (Confirmed Level 3 Misconduct Indicator), in Supplementary Table 3 (Quadriceps catecholamines, Page 3), 9 of 10 Dopamine entries are chimerically spliced from two different analytes across the two experimental cohorts—matching Noradrenaline in columns 1–3 (WT, IL4/IL13-/-, STAT6-/-) and Adrenaline in columns 4–5 (IL4RL/L, IL4RL/L LysMCre)—with 4 cells copied verbatim and 5 cells arithmetically perturbed by ±0.01 (7 individual digits shifted by ±0.01, including opposite-signed shifts within the same cell and adjacent cells). Exhaustive testing rules out chance (p < 10^-17; only 1 coincidental near-match exists across all 37,675 cell pairs outside Quadriceps), accidental copy-paste, rounding/truncation, scaling, keyboard typos, and ELISA plate re-reads. Although Quadriceps Dopamine is a negative-control tissue rather than the primary brown/white fat efficacy endpoint, spliced-and-nudged fabrication of a supplementary control table is a severe, unmistakable integrity breach. Second (Refuted Level 3 / Downgraded to Level 2 Minor), Tier 1's claim of 'impossible/fabricated p-values' in Supplementary Table 1 (Weight Loss %) is cleanly explained by honest SD-for-SEM mislabeling in that row: interpreting the ± values as standard deviations at the manuscript's reported cold-challenge sample sizes (n = 5–8) simultaneously recovers all five exact significance tiers (*, **, **, **, **) and biologically realistic variance, while all 18/18 starred tests in Supplementary Table 2 match Mean ± SEM precisely.

### Visual Evidence Comparison
![Color-coded chimeric splice diagram](visual_splice_explained.png)

![Verbatim Supplementary Table 3 crop](evidence_crop.png)

---

## 2. Research Funding & Grants Supporting This Paper

| Funder / Agency | Grant / Award IDs | Verification Source(s) |
|---|---|---|
| NIDDK NIH HHS | `R01 DK081405`, `R01 DK094641`, `R01 DK076760`, `DK076760`, `DK094641` | EuropePMC |
| National Institute of Diabetes and Digestive and Kidney Diseases | `R01DK081405`, `R01DK076760`, `R01DK094641` | OpenAlex |
| NHLBI NIH HHS | `HL07674`, `R01 HL076746` | EuropePMC |
| NIH HHS | `DP1 OD006415`, `DP1OD006415` | EuropePMC |
| National Heart, Lung, and Blood Institute | `R01HL076746`, `HL-07674` | OpenAlex |
| NIAID NIH HHS | `R01 AI026918` | EuropePMC |
| NIAMS NIH HHS | `DP1 AR064158` | EuropePMC |
| National Institute of Allergy and Infectious Diseases | `R01AI026918` | OpenAlex |
| National Institute of Arthritis and Musculoskeletal and Skin Diseases | `DP1AR064158` | OpenAlex |
| National Institutes of Health | `DP1OD006415` | OpenAlex |
| Howard Hughes Medical Institute | *(Award ID not indexed in API)* | OpenAlex, EuropePMC |
| Larry L. Hillblom Foundation | *(Award ID not indexed in API)* | OpenAlex |
| University of California, San Francisco | *(Award ID not indexed in API)* | OpenAlex |

**Grant IDs parsed directly from manuscript PDF:** `DK076760`, `DK094641`, `DP1OD006415`, `HL076746`

**Verbatim Funding / Acknowledgements Excerpt from Manuscript:**
> Acknowledgments We thank members of the Chawla laboratory, A. Loh, and C-H. Lee for valuable comments on the manuscript, and F. Kraemer for guidance on in vitro lipolysis assays. This work was supported by grants from: NIH (DK076760, HL076746, DK094641), Larry L. Hillblom Foundation Network Grant and an NIH Director’s Pioneer Award (DP1OD006415) to A.C. Support was provided by Stanford Graduate Fellowship (K.D.N) and A-STAR Fellowship (Y.P.G). All animal care was in accordance with Stanford University’s A-PLAC and UCSF’s IACUC guidelines.

---

## 3. Claim-by-Claim Forensic Evidence (Layman + Technical)

### Finding 1: Chimeric cross-analyte splicing with targeted ±0.01 digit perturbations in Quadriceps Dopamine (Supplementary Table 3)
- **Severity:** Level 3 (Apparent Misconduct Indicator)
- **Domain:** `data_integrity`
- **Exact Location in Paper:** `Supplementary Table 3, Quadriceps catecholamine subtable (Page 3, lines 455–465 and 551–558)`
- **How We Checked It:** Exhaustive pairwise programmatic scan of all 275 Mean ± SEM cells (37,675 pairs) across Supplementary Tables 1–3, combined with cell-by-cell delta decomposition, multiplicative-factor feasibility testing across k in [0.95, 1.05], and non-negativity boundary check (SEM <= Mean).

**Plain-English Explanation of the Method:**  
In this experiment, the authors measured three different stress-related signaling chemicals—noradrenaline, adrenaline, and dopamine—inside mouse thigh muscle (the quadriceps) using a biochemical antibody test called an enzyme-linked immunosorbent assay (a laboratory test that uses molecule-specific antibodies to measure the concentration of one chemical at a time on separate testing plates). For each chemical, each mouse strain, and each room temperature (normal room temperature of 22 degrees Celsius versus cold stress at 4 degrees Celsius), the table reports two summary numbers: the average amount measured across the mice in that group (called the mean) plus-or-minus a measure of how much that average would be expected to wiggle if the experiment were repeated (called the standard error of the mean). Because noradrenaline, adrenaline, and dopamine are three completely distinct chemicals measured on separate testing plates, their group averages and uncertainty margins across five different strains of mice should vary independently—just as they do in blood serum, liver, adrenal gland, and fat tissue elsewhere in the paper. Instead, when we look at the dopamine rows for thigh muscle, nine out of the ten entries are near-identical clones of the other two chemicals, stitched together in two halves: the first three mouse strains copy the noradrenaline numbers, and the last two mouse strains copy the adrenaline numbers. Even more tellingly, four of those nine cells are copied down to the exact hundredths place, while the other five cells have been nudged up or down by exactly one hundredth (0.01)—for example, changing 0.74 plus-or-minus 0.55 to 0.75 plus-or-minus 0.55, and changing 0.43 plus-or-minus 0.08 to 0.44 plus-or-minus 0.07. An accidental computer copy-and-paste would copy one whole row identically without changing random digits by 0.01 or switching chemicals halfway across the row, and no mathematical rescaling or rounding rule can push one number up by 0.01 while pushing the number right next to it down by 0.01. The pattern strongly indicates that the thigh-muscle dopamine measurements were manually assembled by splicing together parts of the noradrenaline and adrenaline rows and slightly tweaking digits to disguise the reuse.

**What the Paper Claimed:**  
In the main text (Page 4), the authors cite Supplementary Table 3 to show that while loss of alternatively activated macrophages reduces catecholamines in brown and white adipose tissue, 'catecholamine content of serum and other tissues [liver, quadriceps, adrenal gland] was unaffected' across five mouse genotypes at 22 °C and 4 °C.

**Why the Numbers / Images Break:**  
Nine of ten Quadriceps Dopamine cells replicate either Noradrenaline (columns 1–3: WT, IL4/IL13-/-, STAT6-/-) or Adrenaline (columns 4–5: IL4RL/L, IL4RL/L LysMCre) in the identical genotype-and-temperature slots within 0.00 to ±0.01 on both mean and SEM: at 22 °C, cols 1–3 match Noradrenaline verbatim (0.37 ± 0.33, 0.66 ± 0.65, 0.79 ± 0.47) while cols 4–5 match Adrenaline with +0.01 added to each mean (0.74 ± 0.55 -> 0.75 ± 0.55; 0.88 ± 0.89 -> 0.89 ± 0.89); at 4 °C, cols 1–2 match Noradrenaline within ±0.01 (0.43 ± 0.08 -> 0.44 ± 0.07; 0.51 ± 0.29 -> 0.50 ± 0.28), col 4 matches Adrenaline verbatim (0.24 ± 0.11), and col 5 matches Adrenaline with +0.01 added to the SEM (0.62 ± 0.41 -> 0.62 ± 0.42). Across all 37,675 cell pairs in Supplementary Tables 1–3, only 1 coincidental near-match exists outside Quadriceps; obtaining 9/10 same-slot cross-analyte matches within ±0.01 by chance has probability < 10^-17.

**What This Violation Implies:**  
Although Quadriceps Dopamine is a negative-control measurement rather than the paper's primary brown/white adipose tissue efficacy endpoint, splicing together summary statistics from two different analytes and perturbing individual digits by ±0.01 to populate a published supplementary table is a direct integrity failure that undermines trust in the underlying catecholamine ELISA spreadsheets and raw data provenance across the study.

**Honest Error vs. Apparent Misconduct:**  
Strong Level 3 Misconduct Indicator (cannot be explained by accidental copy-paste, rounding, scaling, keyboard typos, or instrument glitch). Four independent features rule out benign error: (1) Chimeric splicing across two different chemical analytes matched to the two experimental cohorts—columns 1–3 (Cohort 1: wild-type, IL4/IL13 knockout, STAT6 knockout) copy Noradrenaline, while columns 4–5 (Cohort 2: IL4Rα floxed control and myeloid knockout) copy Adrenaline—selectively picking whichever analyte has the lower magnitude (~0.2–0.9 picograms per microgram of protein) in each cohort to yield visually uniform Dopamine rows; (2) Systematic arithmetic ±0.01 perturbations on 5 of the 9 matching cells (7 individual digits shifted by exactly ±0.01) while 4 cells remain verbatim identical—ruling out copy-paste, which produces exact duplicates; (3) Opposite-direction shifts within the same cell and across adjacent cells at 4 °C (0.43 ± 0.08 to 0.44 ± 0.07 [+0.01, -0.01]; 0.51 ± 0.29 to 0.50 ± 0.28 [-0.01, -0.01]) mathematically exclude truncation-versus-rounding rules, additive blank offsets (which cannot alter standard errors), and multiplicative scaling (zero valid multipliers k exist in [0.95, 1.05] for Cohort 1); and (4) Keyboard transcription typos are ruled out because 7 of 7 altered digits are arithmetic ±0.01 shifts—including 0.51 to 0.50 (1 and 0 sit at opposite ends of a keyboard number row) and 0.43 to 0.44 (3 and 4 are non-adjacent on a numeric keypad)—unlike the genuine formatting typos elsewhere in the supplement (e.g., '2.75 ± .052' and '19.33 + 2.34' in Supplementary Table 2). Notably, in Adrenaline at 22 °C for IL4RαL/L LysMCre (0.88 ± 0.89), the standard error exceeds the mean (impossible for strictly non-negative concentrations unless an assay extrapolated below zero), and shifting the mean by +0.01 produces Dopamine's 0.89 ± 0.89.

**Verbatim Quote / Table Excerpt:**
> Quadriceps [pg µg protein-1] WT IL4/IL13-/- STAT6-/- IL4RL/L IL4RL/L LysMCre | Noradrenaline 22ºC 0.37 ± 0.33 0.66 ± 0.65 0.79 ± 0.47 2.87 ± 0.80 1.80 ± 0.94 | 4ºC 0.43 ± 0.08 0.51 ± 0.29 0.64 ± 0.41 1.27 ± 0.82 1.13 ± 0.61 | Adrenaline 22ºC 2.21 ± 0.91 2.65 ± 0.80 2.73 ± 1.06 0.74 ± 0.55 0.88 ± 0.89 | 4ºC 0.92 ± 0.25 0.64 ± 0.16 1.03 ± 0.55 0.24 ± 0.11 0.62 ± 0.41 | Dopamine 22ºC 0.37 ± 0.33 0.66 ± 0.65 0.79 ± 0.47 0.75 ± 0.55 0.89 ± 0.89 | 4ºC 0.44 ± 0.07 0.50 ± 0.28 0.21 ± 0.11 0.24 ± 0.11 0.62 ± 0.42

### Finding 2: Standard deviation mislabeled as standard error of the mean (plus inconsistent asterisk placement) in Supplementary Table 1 Weight Loss (%)
- **Severity:** Note
- **Domain:** `statistics`
- **Exact Location in Paper:** `Supplementary Table 1, Weight Loss (%) rows in upper and lower subtables (Page 1, lines 4–6, 59, 60–62, 74)`
- **How We Checked It:** Exact two-sample Student's t-test reconstruction under both SEM and SD assumptions across n = 4–10 per group using numerical integration of the Student-t distribution, cross-checked against Supplementary Table 2 (18/18 starred tests) and physiological bounds on 6-hour cold-induced weight loss.

**Plain-English Explanation of the Method:**  
In Supplementary Table 1, the column header promises that every number is reported as the group average plus-or-minus the standard error of the mean (a small margin that shrinks as you test more mice, showing how precisely the group average is pinned down). However, in the row showing percentage weight loss after cold exposure, the plus-or-minus numbers are so wide that if they truly were standard errors of the mean, none of the five differences marked with asterisks as statistically significant (meaning unlikely to occur by random chance, with probability values below 0.05 or 0.01) could mathematically pass a standard two-group comparison test—even if the experiment had used thousands of mice. When we test an alternative explanation—that the authors accidentally pasted the standard deviation (which measures the wider mouse-to-mouse spread within a group and is larger than the standard error of the mean by the square root of the group size) into that one row while leaving the table label unchanged—every single one of the five reported significance levels snaps into exact mathematical agreement at the actual mouse group sizes used in the paper (five to eight mice per group), and the amount of mouse-to-mouse variation becomes biologically realistic. The authors also flipped which column received the significance asterisks between the top and bottom halves of the table. This is a sloppy labeling and formatting mistake rather than evidence of faked statistics.

**What the Paper Claimed:**  
All values in Supplementary Table 1 are labeled 'Mean ± SEM', and five pairwise comparisons in Weight Loss (%) are marked statistically significant (*P < 0.05 for WT vs. IL4/IL13-/-; **P < 0.01 for WT vs. STAT6-/-, IL4RαL/L vs. IL4RαL/L LysMCre, Liposome vs. Clodronate, and C57BL/6J vs. C57BL/6J STAT6-/-).

**Why the Numbers / Images Break:**  
Under the table's literal 'Mean ± SEM' label, SE_diff = sqrt(SEM1^2 + SEM2^2) yields t = 1.13 (p >= 0.259) for WT vs. IL4/IL13-/-, t = 1.30 (p >= 0.195) for WT vs. STAT6-/-, t = 1.56 (p >= 0.119) for IL4RαL/L vs. LysMCre, t = 1.54 (p >= 0.123) for Liposome vs. Clodronate, and t = 1.955 (p >= 0.0506) for C57BL/6J vs. STAT6-/-—none reaching P < 0.05 even at infinite degrees of freedom. Reinterpreting the ± values as SDs at the paper's actual cold-challenge sample sizes (n = 5–8) yields exact matches: WT vs. IL4/IL13-/- p = 0.020 at n = 6 (*); WT vs. STAT6-/- p = 0.0099 at n = 6 and p = 0.0025 at n = 8 (**); IL4RαL/L vs. LysMCre p = 0.0083 at n = 5 and p = 0.0034 at n = 6 (**); Liposome vs. Clodronate p = 0.0087 at n = 5 and p = 0.0015 at n = 7 (**); and C57BL/6J vs. STAT6-/- p = 0.0024 at n = 5 (**).

**What This Violation Implies:**  
This is a localized reporting error (mislabeled dispersion metric and inconsistent asterisk placement on knockout columns in the upper subtable versus control columns in the lower subtable). Because the underlying t-tests are fully consistent with genuine significance once the dispersion term is recognized as SD, the biological claim that knockout/macrophage-depleted mice lost less weight during cold challenge is not invalidated by this table error.

**Honest Error vs. Apparent Misconduct:**  
Honest reporting error (Level 2 Minor, NOT misconduct). Although Tier 1 flagged these five p-values as mathematically impossible at Level 3, adversarial re-testing proves that treating the reported ± values in the Weight Loss (%) row as Standard Deviations (SD) rather than Standard Errors of the Mean (SEM) simultaneously reproduces all five exact significance tiers (*, **, **, **, **) at the manuscript's exact cold-challenge cohort sizes (n = 5–8 per group). Moreover, interpreting ±2.19% or ±2.61% as SEM at n = 8 would imply biologically impossible SDs of 6.2%–7.4% (requiring mice to gain up to 4% body weight during acute 6-hour cold exposure), whereas interpreting them as SDs yields realistic SEMs of 0.45%–0.92%. In addition, all 18/18 starred t-tests in Supplementary Table 2 match Mean ± SEM cleanly at df = 6–8, confirming standard GraphPad Prism t-test calculations rather than fabricated p-values.

**Verbatim Quote / Table Excerpt:**
> Supplementary Table 1. Metabolic characteristics of mice exposed to a cold challenge. *P < 0.05, **P < 0.01. Mean ± SEM WT IL4/IL13-/- STAT6-/- IL4RαL/L IL4RαL/L LysMCre ... Weight Loss (%) 6.50 ± 2.19 3.41 ± 1.64 * 2.83 ± 1.79 ** 7.38 ± 2.14 3.55 ± 1.21 ** ... Mean ± SEM Liposome Clodronate C57BL/6J C57BL/6J STAT6-/- ... Weight Loss (%) 7.84 ± 1.26 ** 3.37 ± 2.61 7.30 ± 1.31 ** 3.88 ± 1.16

---

## 5. Independent Third-Party Verification (For Human Reviewers & AI Agents)

All structured metadata, verbatim quotes, exact table/figure coordinates, and grant records for this case are packaged in [`evidence.json`](evidence.json).

### One-Command Deterministic Reproduction
```bash
uv run audits/nature_science_top1000_2006/l3_cases/01_rank869_nature_2011_nature10653/verify.py
```

### Prompt for Independent Third-Party AI Agent Review
```text
Independently audit our forensic claims for DOI 10.1038/nature10653 ("Alternatively activated macrophages produce catecholamines to sustain adaptive thermogenesis", Nature, 2011).
1. Read `evidence.json` in this folder and download the original open-access PDF and supplementary files from the publisher/PMC.
2. Check each `confirmed_forensic_findings` entry by verifying the exact `verbatim_quote` at `location` and recomputing every statistic, matrix eigenvalue, sample size, Excel formula, or image crop independently in Python.
3. Verify all listed grants in `funding_and_grants` against the paper's Funding/Acknowledgements section and CrossRef/OpenAlex.
4. Report CONFIRMED / PARTIALLY_CONFIRMED / REFUTED for each claim with your own exact numerical or visual proof.
```
