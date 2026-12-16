# Case 06: Phenolic and free amino acid profiles of bee bread and bee pollen with the same botanical origin – similarities and differences

> **Correction to the archived unit claim.** The rendered Table 2 reads µg per 100 g. The extracted text misreads the prefix as m. The thousandfold objection based on that reading should be withdrawn. See the [illustrated recheck](../../../../docs/manuscript/11_pollen.md). The historical record follows unchanged.

- **Audit Cohort:** Top 1,000 Entomology Papers Since 2006 (2006–2026)
- **Journal & Year:** *Arabian Journal of Chemistry* (2021)
- **Impact:** **139 citations** (Rank **#944** in cohort)
- **DOI:** [10.1016/j.arabjc.2021.103004](https://doi.org/10.1016/j.arabjc.2021.103004)
- **Journal Prestige (OpenAlex):** 2-Year Mean Citedness = `6.29` | `h-index` = `173`
- **Classification:** `Level 3 — Apparent Misconduct Indicator` *(forensic anomaly documented for independent verification; formal misconduct findings rest with journals/institutions)*

---

## 1. Plain-English Summary (No Jargon)

Adjudication confirms **TOP20-271** as a **Level 3 Misconduct Indicator (`L3_misconduct`, top spotlight)** due to airtight, multi-layered proof that the phenolic standard deviations in Table 2 were synthetically fabricated—a severe issue missed by Tier 1 because Table 2 was trimmed from its screening excerpt, and escalated by Tier 2A Flash. Full-table forensic verification confirms that **149 of 154 non-undetected cells (96.8%)** in Table 2 follow **three rigid 10-column whole-number percentage templates** distributed evenly (6 compounds each) across the 18 detected phenolics: `[3,2,6,7,5,8,10,2,8,3]%` (59/60), `[1,1,3,5,3,5,8,10,2,5]%` (48/52), and `[2,3,5,6,4,6,9,8,4,2]%` (42/42). Manual spreadsheet construction and deliberate camouflage are exposed by (i) column-specific truncation in `BP1` (8/9 rounding-up cells truncated and the 9th left unrounded at 3 decimals: `61.3 × 2% = 1.226`, versus 73/73 properly rounded in `BB1`–`BB5`), and (ii) manual digit edits on the two most conspicuous entries (`Rutin BB3`: `8% = 1009.08` altered to `309.08`; `Kaempferol BB4`: `10% = 268.12` altered to `160.12`). Crucially, an adversarial Tukey Honestly Significant Difference (HSD) reconstruction provides decisive independent proof: whereas **Table 3** (317 free amino acid cells measured on the exact same Agilent 6460 LC-MS/MS instrument across the exact same 10 samples) shows completely organic coefficients of variation (`0.06%–41.46%`) and **100.00% exact agreement (`1,414/1,414` pairs across `32/32` rows)** with standard equal-variance Tukey HSD (`n = 3`), **Table 2** mathematically contradicts Tukey HSD on `65/661` row-wise pairs (`10/17` rows) and `157/1,112` column-wise pairs (`9/10` columns) in **both directions simultaneously** (implied HSD >3x too large in chlorogenic acid and 3–6x too small in rutin, isorhamnetin, and luteolin), proving the published Table 2 SDs were not the replicate data analyzed by Minitab. Separately—and sharply distinguished as **Level 2 Serious Honest Errors (Error ≠ Fraud)**—the paper contains a severe 10x–1,000x unit/scaling error reporting impossible phenolic totals up to `19,155 mg/100 g` (19.2% dry weight; 7,568x above the calibration curve's top standard, alongside `100 mL`/`50 mL` for `μL` typos) and multiple text-versus-table contradictions (e.g., claiming catechin was detected in all samples on p. 4 and in BP1/BP2/BP5 on p. 6 when Table 2 shows it solely in BP5, and attributing six BP1 maxima to BP2 in the PCA narrative).

---

## 2. Research Funding & Grants Supporting This Paper

| Funder / Agency | Grant / Award IDs | Verification Source(s) |
|---|---|---|
| Hacettepe Üniversitesi | `FHD-2018-16748` | CrossRef, OpenAlex |

**Verbatim Funding / Acknowledgements Excerpt from Manuscript:**
> Acknowledgements This study was funded by Hacettepe University (FHD-2018- 16748) with internal fund. Authors’ contributions All authors contributed to the idea, experimental planning and writing of the manuscript. All authors read and approved the final version of the manuscript. Appendix A. Supplementary material Supplementary data to this article can be found online at https://doi.org/10.1016/j.arabjc.2021.103004.

---

## 3. Claim-by-Claim Forensic Evidence (Layman + Technical)

### Finding 1: Fabricated three-template integer-percentage standard deviations across 149 of 154 phenolic cells in Table 2, with manual digit camouflage and mathematical contradiction of the reported ANOVA/Tukey significance letters
- **Severity:** Level 3 (Apparent Misconduct Indicator)
- **Domain:** `data_integrity`
- **Exact Location in Paper:** `Table 2 (p. 5, lines 341–373) and Section 2.5 (p. 4, lines 236–250)`
- **How We Checked It:** Full cell-by-cell ratio and exact rounding/truncation audit of all 154 non-undetected cells in Table 2 (contrasted against all 317 non-undetected cells in Table 3), combined with exact reconstruction of equal-variance one-way ANOVA + Tukey HSD (n = 3, alpha = 0.05) across all 661 row-wise and 1,112 column-wise pairs in Table 2 and all 1,414 row-wise pairs in Table 3.

**Plain-English Explanation of the Method:**  
When scientists measure the amount of a chemical in a food sample three separate times using a laboratory machine (here, liquid chromatography coupled with tandem mass spectrometry, which separates chemicals and weighs their molecular fragments), they report two numbers: the average (mean) and the standard deviation (a measure of how much the three repeat measurements wobbled around that average). Because real laboratory wobble is random, the percentage wobble—found by dividing the standard deviation by the average—naturally bounces around unpredictably from one chemical and sample to the next. Indeed, in Table 3 of this very same paper (measuring amino acids on the exact same machine and the exact same 10 bee pollen and bee bread samples), the percentage wobble varies smoothly and naturally all the way from 0.06% to 41.46%. In Table 2 (measuring plant antioxidants called phenolic compounds), however, that natural wobble vanishes completely. Almost every single standard deviation—149 out of 154 reported measurements—was manufactured by multiplying the average by a whole-number percentage taken from just three rigid 10-sample spreadsheet formulas, with exactly 6 chemicals assigned to each formula. Six chemicals all follow the exact percentage sequence [3%, 2%, 6%, 7%, 5%, 8%, 10%, 2%, 8%, 3%] across the 10 samples; six follow [1%, 1%, 3%, 5%, 3%, 5%, 8%, 10%, 2%, 5%]; and six follow [2%, 3%, 5%, 6%, 4%, 6%, 9%, 8%, 4%, 2%]. Multiple forensic fingerprints prove a human built these numbers artificially: (1) In the first sample column (bee pollen 1), someone copied values by simply chopping off digits after two decimal places (8 out of 9 numbers that should have rounded up were chopped off instead) and accidentally left one spreadsheet multiplication unrounded at three decimal places—protocatechuic acid is listed as 61.3 ± 1.226, because 61.3 × 2% = 1.226 exactly—whereas in the other nine columns, 73 out of 73 numbers were properly rounded by spreadsheet formatting. (2) Two of the only five cells that break the formulas show manual digit-tweaking to disguise glaringly large or obvious formula outputs: for rutin in bee bread 3 (12,613.49 ± 309.08), the 8% formula yields 1,009.08, and someone simply changed the leading '10' to '3' while leaving the identical trailing digits '09.08'; for kaempferol in bee bread 4 (2,681.20 ± 160.12), the 10% formula yields 268.12—an unmistakable decimal shift of 2,681.20—and someone changed '268' to '160' while preserving the exact '.12'. (3) Finally, the paper uses these numbers to run a statistical comparison called one-way analysis of variance followed by Tukey's Honestly Significant Difference test (which assigns letters like A, B, C to show which samples differ beyond random measurement wobble at a probability value below 0.05). In Table 3, running that exact math reproduces 1,414 out of 1,414 letter comparisons (100% perfection). In Table 2, the reported standard deviations violently contradict the printed significance letters in 10 of 17 rows and 9 of 10 columns—simultaneously declaring huge differences (like chlorogenic acid at 3.89 ± 0.08 versus 10.77 ± 0.54) 'not significantly different' while declaring small differences inside giant error bars (like rutin differing by 233 when the mathematical threshold from the printed error bars is 697) 'significantly different.' That proves the printed standard deviations in Table 2 are fabricated and were not the data analyzed by the statistics program.

**What the Paper Claimed:**  
That every phenolic concentration in Table 2 represents the genuine mean ± standard deviation of three replicate LC-MS/MS measurements (n = 3) per extract, and that the superscript Tukey post-hoc significance letters (a–j within columns, A–J within rows, p < 0.05) were computed from those reported replicate distributions in Minitab 17.

**Why the Numbers / Images Break:**  
149 of 154 non-undetected cells in Table 2 (96.8%) exactly match three rigid 10-column integer-percentage templates assigned 6 compounds each: Template A [3,2,6,7,5,8,10,2,8,3]% (59/60 exact), Template B [1,1,3,5,3,5,8,10,2,5]% (48/52 exact), and Template C [2,3,5,6,4,6,9,8,4,2]% (42/42 exact). In column BP1, 8/9 rounding-up cases are truncated to 2 decimals and the 9th (61.3 × 2% = 1.226) is left unrounded at 3 decimals, whereas in BB1–BB5 73/73 rounding-up cases are rounded properly. Three of the 5 non-matching cells retain direct fingerprints of the templates (Rutin BB3: 8% = 1009.08 → 309.08; Kaempferol BB4: 10% = 268.12 → 160.12; Luteolin BP5: 2% = 1.06 → 1.0). Furthermore, whereas Table 3 matches standard equal-variance Tukey HSD (n = 3) on 1,414/1,414 (100.00%) row-wise pairs (32/32 rows), Table 2 contradicts Tukey HSD on 65/661 row-wise pairs (10/17 rows) and 157/1,112 column-wise pairs (9/10 columns) in both directions—e.g., Chlorogenic acid has calculated HSD = 2.28 yet declares a difference of 6.88 (BB1 3.89 ± 0.08 [D] vs BP3 10.77 ± 0.54 [CD]) non-significant (implied HSD 6.88–8.19), while Rutin has calculated HSD = 696.94 yet declares differences of 233.09–601.78 significant (implied HSD 124.65–233.09), Isorhamnetin has HSD = 115.98 vs implied 27.32–35.79, and Luteolin has HSD = 214.18 vs implied 30.88–68.50.

**What This Violation Implies:**  
All reported measures of measurement precision (standard deviations) and all univariate statistical significance claims (ANOVA and Tukey post-hoc groupings) for the 18 phenolic compounds in Table 2 are completely untrustworthy and scientifically invalid. Because the Table 2 standard deviations were synthetically fabricated and contradict the reported Tukey test letters, the integrity of the entire phenolic dataset in Table 2 is severely compromised.

**Honest Error vs. Apparent Misconduct:**  
Unmistakable Level 3 Misconduct Indicator (fabricated summary variance with deliberate camouflage). Every innocent explanation fails under direct testing: (1) It cannot be an instrument or software artifact, because the exact same Agilent 6460 mass spectrometry instrument and MassHunter software produced Table 3's 317 free amino acid measurements across the exact same 10 samples, where relative spreads vary organically from 0.06% to 41.46% and match Minitab's Tukey test with 100.00% accuracy (1,414/1,414 pairs). (2) It cannot be an honest disclosed method-uncertainty placeholder, because an honest uncertainty uses a single stated percentage—not three convoluted, arbitrary 10-column whole-number sequences distributed evenly (6, 6, 6) across 18 compounds to simulate natural variability, combined with manual digit editing of the two most glaringly large/obvious entries (1009.08 altered to 309.08; 268.12 altered to 160.12) and an explicit false claim that all values represent genuine n = 3 replicate standard deviations. (3) The synthetic standard deviations mathematically contradict Table 2's own reported Tukey significance letters in both directions simultaneously (10/17 rows and 9/10 columns), proving the published standard deviations were not the variance data used in the statistical software.

**Verbatim Quote / Table Excerpt:**
> Protocatechuic acid 61.3 ± 1.226ghD 166.61 ± 5.00eA 59.79 ± 2.99ghD 151.81 ± 9.11fB nd 77.77 ± 4.67fC 50.00 ± 4.50fghD 82.35 ± 6.59fC 1.11 ± 0.04hiE 54.97 ± 1.10efD ... Rutin 3445.54 ± 103.36aF 3803.28 ± 76.07aE 5845.77 ± 350.75aB 3678.63 ± 257.50aE 5597.08 ± 279.85aC 12613.49 ± 309.08aA 4227.46 ± 422.75aD 2330.54 ± 46.61cG 1728.76 ± 138.30aH 1225.54 ± 36.77aI ... Kaempferol 309.11 ± 2.99cFG ... 2681.20 ± 160.12bA ... * All results are expressed as mean ± standard deviation (n = 3). nd stands for not detected. In each column, difference (a-j) between compounds according to Tuckey’s test (p < 0.05). In each row, difference (A-J) between BB and BP samples according to Tuckey’s test (p < 0.05).

### Finding 2: Severe 10x–1,000x unit/scaling error in Table 2 and Section 3.1 reporting physically impossible phenolic totals up to 19.2% of dry weight (and 7,568x above the top calibration standard), alongside parallel microliter-to-milliliter protocol typos
- **Severity:** Level 2 (Serious Analytical Error)
- **Domain:** `methods_reporting`
- **Exact Location in Paper:** `Table 2 (p. 5, lines 341, 366, 371), Section 3.1 (p. 4, lines 258–281), Section 2.3.1–2.3.2 (p. 3, lines 172–196), Section 2.4 (p. 3, line 213), and Section 1 (p. 2, lines 100–101)`
- **How We Checked It:** Direct dimensional mass-balance check against Section 1 biological limits and exact dilution-factor back-calculation from Section 2.3.1 (1.5 g in 25 mL, 10x dilution = 16,666.7 mL/100 g) against Section 2.3.2 calibration curve upper bound (100 ng/mL = 1.667 mg/100 g).

**Plain-English Explanation of the Method:**  
In food chemistry, units of weight matter enormously because a single prefix changes a number by a factor of a thousand: 1,000 milligrams (mg) equals 1 gram (g), and 1,000 micrograms (μg) equals 1 milligram. In Table 2 and throughout Section 3.1, the authors report the amounts of 18 plant antioxidants (phenolic compounds) in 'milligrams per 100 grams' (mg/100 g). Under those printed units, bee bread sample 3 contains 19,155 milligrams of these 16 detected chemicals per 100 grams—which is 19.16 grams out of every 100 grams, meaning nearly one-fifth (19.2%) of the entire weight of the bee bread would consist solely of those 16 trace antioxidants, with one single compound (rutin) making up 12.6% of the entire sample! That is biologically impossible and directly contradicts the authors' own Introduction on page 2, which states that total flavonoids make up only 0.2% to 2.5% of bee pollen. It also clashes with the laboratory measurement recipe described on page 3: the authors dissolved 1.5 grams of powder into 25 milliliters of alcohol, then diluted that liquid 10-fold, and calibrated their measuring machine using reference standards only up to 100 nanograms per milliliter (a tiny fraction of a milligram). For a sample to genuinely contain 12,613.49 milligrams of rutin per 100 grams, the liquid injected into the machine would have contained 756,809 nanograms per milliliter—more than 7,500 times higher than the machine's highest calibration standard, completely off the scale. Notably, the authors also misprinted microliters (millionths of a liter) as milliliters (thousandths of a liter) twice in their Methods—writing that they took '100 milliliters' out of a 25-milliliter flask and '50 milliliters' out of a 10-milliliter tube—which is a classic word-processing error when the Greek letter micro (μ) turns into the letter 'm'. Because the paper recommends using its Table 2 numbers to build national and international food quality standards, leaving an uncorrected 10-fold to 1,000-fold unit or calculation error in the table is a major scientific error, even though it stems from an honest mistake rather than fraud.

**What the Paper Claimed:**  
That the phenolic compounds in Table 2 are present in bee pollen and bee bread at concentrations up to 12,613.49 mg/100 g for rutin and 19,155 mg/100 g total, quantified using a 5–100 ng/mL calibration curve after diluting 1.5 g of sample into 25 mL and then 10-fold further.

**Why the Numbers / Images Break:**  
19,155 mg/100 g equals 19.16 g/100 g (19.2% dry weight), nearly 8x higher than the authors' own cited maximum total flavonoid content of pollen (0.2–2.5%, p. 2), with rutin alone at 12.6% dry weight in BB3 and total phenolics at 14.5% in BP2, 10.8% in BB4, and 10.0% in BB2. Under the stated extraction dilution factor (16,667 mL/100 g, correcting '100 mL' to 100 μL), 12,613.49 mg/100 g requires a vial concentration of 756,809 ng/mL—7,568x above the 100 ng/mL top calibration standard. Conversely, if the intended unit were μg/100 g, the smallest reported values (e.g., ethyl gallate 0.04–3.14 μg/100 g → 0.0024–0.188 ng/mL) would fall below Table 1's stated LOQ (0.28 ng/mL), confirming an unresolved 10x–1,000x unit or dilution-factor error.

**What This Violation Implies:**  
All absolute phenolic concentrations in Table 2 and Section 3.1 are inflated by 10x–1,000x into physically impossible values (14.5%–19.2% of dry weight in BP2 and BB3), making the reported numerical quantities unusable for nutritional assessment, cross-study comparison, or food-standardization benchmarks.

**Honest Error vs. Apparent Misconduct:**  
Level 2 Serious Honest Error (Error ≠ Fraud). The pattern of turning Greek micro (μ) into Latin milli (m) appears repeatedly in Section 2.3.1 ('100 mL' from a 25 mL flask mixed with '900 lL') and Section 2.4 ('50 mL' from a 10 mL tube mixed with '50 lL' and '900 lL'), strongly indicating a classic Symbol-font or unit-conversion/scaling blunder (for example, μg/100 g or μg/g mislabeled or miscalculated as mg/100 g) rather than deliberate deception. However, because it propagates across the entire phenolic results section and Table 2—producing biologically impossible concentrations nearly 8x above the authors' own cited upper limit for flavonoids in pollen—it is a serious error that invalidates all published absolute phenolic values for readers and food-standardization benchmarks.

**Verbatim Quote / Table Excerpt:**
> Table 2 Phenolic composition of bee pollen and bee bread extracts (mg/100 g). ... Rutin ... 12613.49 ± 309.08aA ... Total 5566.68 8655 14482.03 9984.21 7551.3 19,155 7136.4 10820.84 3564.49 5161.77 ... The amount of flavonoids varies between 0.2 and 2.5% in pollen (Kieliszek et al., 2018). ... 100 mL of sample was mixed with 900 lL extraction solution (water, methanol, formic acid: v:v:v, 79:20:1)

### Finding 3: Multiple direct text-versus-table contradictions regarding compound presence (catechin, protocatechuic acid, isorhamnetin) and which sample holds peak concentrations in the multivariate PCA narrative
- **Severity:** Level 2 (Serious Analytical Error)
- **Domain:** `methods_reporting`
- **Exact Location in Paper:** `Section 3.1 (p. 4, lines 275–278; p. 6, lines 468–470) and Section 3.3 (p. 9, lines 708–712) vs. Tables 2 and 3 (pp. 5 and 8)`
- **How We Checked It:** Line-by-line cross-checking of all qualitative presence/absence claims and sample-maximum statements in Sections 3.1, 3.2, and 3.3 against the exact cell values in Tables 2 and 3.

**Plain-English Explanation of the Method:**  
In three separate places, the written text describing the study's results directly disagrees with the data tables printed in the same paper. First, on page 4, the authors list 16 antioxidant compounds—including catechin, protocatechuic acid, and isorhamnetin—as being found in every single bee pollen and bee bread sample; yet Table 2 shows catechin was absent ('not detected') in 9 out of 10 samples (found only in bee pollen 5), protocatechuic acid was absent in bee pollen 3, and isorhamnetin was absent in bee bread 5. Second, two pages later (page 6), the authors contradict both page 4 and Table 2 by stating that catechin was found in bee pollen samples 1, 2, and 5—even though Table 2 reports 'not detected' for both bee pollen 1 and bee pollen 2. Third, when explaining their multivariate pattern chart (Principal Component Analysis, a technique that maps samples according to which chemicals drive differences between them) on page 9, the authors state that bee pollen sample 2 has the highest concentrations of six specific compounds (beta-alanine, L-2-aminobutyric acid, L-ornithine, ethyl gallate, phlorizin, and trans-ferulic acid); checking Tables 2 and 3 shows that all six of those compounds actually reach their highest levels in bee pollen sample 1, not sample 2. These internal contradictions reflect careless proofreading or uncoordinated edits between text and tables rather than intentional fabrication.

**What the Paper Claimed:**  
That catechin, protocatechuic acid, and isorhamnetin were present in all BP and BB samples (p. 4); that catechin was present in BP1, BP2, and BP5 (p. 6); and that BP2 had the highest content of beta-alanine, L-2-aminobutyric acid, L-ornithine, ethyl gallate, phlorizin, and trans-ferulic acid (p. 9).

**Why the Numbers / Images Break:**  
Table 2 shows catechin is 'nd' in 9/10 samples (detected only in BP5 at 76.73 ± 3.07), protocatechuic acid is 'nd' in BP3, and isorhamnetin is 'nd' in BB5. Tables 2 and 3 show that all six compounds attributed as maximal in BP2 on p. 9 actually peak in BP1 (beta-alanine: 801.58 vs 368.96; L-2-aminobutyric acid: 19.27 vs 15.23; L-ornithine: 25.77 vs 5.33; ethyl gallate: 3.14 vs 2.89; phlorizin: 78.6 vs 10.98; trans-ferulic acid: 107.86 vs 82.06). Additionally, Section 3.3 cites phenolic 'XIX' (lines 705, 715) even though Figure 2 only defines phenolics I–XVIII (18 compounds; XIX presumably refers to total phenolics).

**What This Violation Implies:**  
Key qualitative presence/absence findings (such as regional catechin occurrence) and sample-level PCA loading interpretations reported in the text are factually wrong relative to the authors' own published tables.

**Honest Error vs. Apparent Misconduct:**  
Level 2 Honest Error (sloppy manuscript drafting/editing or failure to update prose after an earlier data table revision; not evidence of misconduct on its own).

**Verbatim Quote / Table Excerpt:**
> For example, gallic acid, 2,5-dihydroxybenzoic acid, protocatechuic acid, caffeic acid, salicylic acid, chlorogenic acid, catechin, rutin, p-coumaric acid, ethyl gallate, trans-ferulic acid, myricetin, luteolin, quercetin, isorhamnetin, and kaempferol were present in varying concentrations in all the BP and BB samples ... In addition, catechin was present in BP1, BP2 and BP5 pollen samples, but not in any BB sample. ... The highest content of beta-alanine, L-2-aminobutyric acid, and L-ornithine, as well as ethyl gallate, phlorizin, and trans-ferulic acid in the sample BP2

---

## 4. Automated Deterministic Triggers (Tier 0 v4)

- `int_pct_sd:3`

---

## 5. Independent Third-Party Verification (For Human Reviewers & AI Agents)

All structured metadata, verbatim quotes, exact table/figure coordinates, and grant records for this case are packaged in [`evidence.json`](evidence.json).

### Prompt for Independent Third-Party AI Agent Review
```text
Independently audit our forensic claims for DOI 10.1016/j.arabjc.2021.103004 ("Phenolic and free amino acid profiles of bee bread and bee pollen with the same botanical origin – similarities and differences", Arabian Journal of Chemistry, 2021).
1. Read `evidence.json` in this folder and download the original open-access PDF and supplementary files from the publisher/PMC.
2. Check each `confirmed_forensic_findings` entry by verifying the exact `verbatim_quote` at `location` and recomputing every statistic, matrix eigenvalue, sample size, Excel formula, or image crop independently in Python.
3. Verify all listed grants in `funding_and_grants` against the paper's Funding/Acknowledgements section and CrossRef/OpenAlex.
4. Report CONFIRMED / PARTIALLY_CONFIRMED / REFUTED for each claim with your own exact numerical or visual proof.
```
