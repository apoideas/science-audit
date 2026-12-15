# Case 09: A tripartite rheostat controls self-regulated host plant resistance to insects

- **Audit Cohort:** Top 1,000 Entomology Papers Since 2006 (2006–2026)
- **Journal & Year:** *Nature* (2023)
- **Impact:** **130 citations** (Rank **#997** in cohort)
- **DOI:** [10.1038/s41586-023-06197-z](https://doi.org/10.1038/s41586-023-06197-z)
- **Journal Prestige (OpenAlex):** 2-Year Mean Citedness = `21.58` | `h-index` = `1983`
- **Classification:** `Level 3 — Apparent Misconduct Indicator` *(forensic anomaly documented for independent verification; formal misconduct findings rest with journals/institutions)*

---

## 1. Plain-English Summary (No Jargon)

Adjudication confirms TOP20-285 as L3_misconduct (top spotlight) based on overwhelming, deterministic evidence of manual Excel digit splicing across six RT-qPCR figures, while decisively refuting the flagged subpanel photo duplication as a typography-driven false positive. Direct forensic inspection of all 18 published Excel Source Data workbooks confirmed 12 of the 13 Tier 0 digit-splicing triggers (Extended Data Figs. 5h, 8e, and 10c), refuted the 13th trigger in Extended Data Fig. 10g as exact rational survival percentages (k/13 × 100), and uncovered extensive additional manual digit splicing in three further figures—including Main Fig. 5e (Wrky72 at 48 h), Extended Data Fig. 7j (all 9/9 MH63 control replicates fabricated from Bph14 replicates via leading-digit edits and block swaps), and Extended Data Fig. 7k (0 h baseline controls). Every spliced cell is a hardcoded float (no formulas), exhibits mathematically impossible string edits (single-digit deletions, digit insertions shifting 12 identical trailing decimals, and multi-digit block swaps), and reproduces the exact published one-way ANOVA p-values to four decimal places—including cross-genotype edits that inflate Bph14-Osnbr1 knockout values in Main Fig. 5e and Extended Data Fig. 10c. By contrast, direct visual inspection and programmatic CLAHE-SIFT homography localization refuted the Tier 0 v4 subpanel photo duplication between Extended Data Fig. 5 (main_img21.png) and Extended Data Fig. 7 (main_img23.png, panel_r0c0) as a false alarm caused by degenerate keypoint matches on identical Arial font characters and panel labels (consistent with ZNCC = -0.0276).

---

## 2. Research Funding & Grants Supporting This Paper

| Funder / Agency | Grant / Award IDs | Verification Source(s) |
|---|---|---|
| National Key Research and Development Program of China | `2016ZX08009`, `2016YFD0100600`, `2016YFD0100903`, `2019B030302006` | OpenAlex |
| National Natural Science Foundation of China | `2019B030302006`, `31901518`, `31630063`, `31230060` | OpenAlex |
| China Postdoctoral Science Foundation | `2016ZX08009-003` | OpenAlex |
| South China Agricultural University | `2019B030302006` | OpenAlex |
| Bundesinstitut für Sportwissenschaft | *(Award ID not indexed in API)* | OpenAlex |
| China Agricultural University | *(Award ID not indexed in API)* | OpenAlex |
| Huazhong Agricultural University | *(Award ID not indexed in API)* | OpenAlex |
| National Postdoctoral Program for Innovative Talents | *(Award ID not indexed in API)* | OpenAlex |
| Tsinghua University | *(Award ID not indexed in API)* | OpenAlex |

**Grant IDs parsed directly from manuscript PDF:** `2016YFD0100600`, `2016YFD0100903`, `2016ZX08009`, `31230060`, `31630063`, `31901518`

**Verbatim Funding / Acknowledgements Excerpt from Manuscript:**
> Acknowledgements We thank Y. Liu (Tsinghua University) for providing plasmids CFP– NbATG8F, pTRV1, pTRV2, pTRV2-NbPI3K, pTRV2-NbATG6 and pTRV2-NbATG7; Y. Liu (South China Agricultural University) for providing plasmid pYLCRISPR/Cas9-MH; S. Zhang (Huazhong --- PAGE 14 END --- --- PAGE 15 START --- Agricultural University) for helpful suggestions for the BLI assays; and J. L. Dangl, the University of North Carolina, for critical reading and insightful discussions. This work was supported by grants from the National Natural Science Foundation of China (31630063, 31901518 and 31230060), the Major Program of Guangdong Basic and Applied Research, China (2019B030302006), Program of Department of Science and Technology of Hubei Province (2022EJD011), the National Key Research and Development Program of China (2016YFD0100903 and 2016YFD0100600), the National Program on Research & Development of Transgenic Plants (2016ZX08009-003-001), the National Postdoctoral Program for Innovative Talents (BX20180230) and the China Postdoctoral Science Foundation (2018M640729).

---

## 3. Claim-by-Claim Forensic Evidence (Layman + Technical)

### Finding 1: Systematic manual digit splicing of hardcoded RT-qPCR source data across six figures (Main Fig. 5e and Extended Data Figs. 5h, 7j, 7k, 8e, and 10c)
- **Severity:** Level 3 (Apparent Misconduct Indicator)
- **Domain:** `data_integrity`
- **Exact Location in Paper:** `Source Data Excel files: Main Fig. 5e (41586_2023_6197_MOESM12_ESM.xlsx, cells D11/F11), Extended Data Fig. 5h (41586_2023_6197_MOESM17_ESM.xlsx, rows 6–11 cols C–H), Extended Data Fig. 7j (41586_2023_6197_MOESM19_ESM.xlsx, rows 6–14 cols D–E), Extended Data Fig. 7k (41586_2023_6197_MOESM19_ESM.xlsx, rows 12 & 18 cols F–I), Extended Data Fig. 8e (41586_2023_6197_MOESM20_ESM.xlsx, rows 5–7 cols C–D), and Extended Data Fig. 10c (41586_2023_6197_MOESM21_ESM.xlsx, rows 7–8 & 10–11 cols E–J)`
- **How We Checked It:** Direct inspection of all 18 published Excel Source Data files using openpyxl (both data_only=False to confirm absence of formulas and data_only=True for exact IEEE 754 float representations), longest-common-substring scanning across all non-repeating decimal floats, and exact one-way ANOVA recomputation via scipy.stats.f_oneway confirming 4-decimal-place agreement with published p-values in Extended Data Fig. 5h (0.3293, 0.6859, 0.7472, 0.8132, 0.3965), Extended Data Fig. 7j (0.7058, 0.8199, 0.5694), Extended Data Fig. 7k (0.2635, 0.3084, 0.1188), and Main Fig. 5e (0.0297, 0.0243).

**Plain-English Explanation of the Method:**  
To measure how strongly a plant switches on a defense gene, biologists use a standard laboratory technique called quantitative reverse-transcription polymerase chain reaction (often abbreviated RT-qPCR). A machine measures how much genetic message (ribonucleic acid, or RNA) from a target gene is present in a plant sample compared to baseline housekeeping genes, and software converts that measurement into a decimal number with 12 to 16 digits after the decimal point—for example, 0.782362415074545. Because every independent plant sample has tiny natural biological and measurement variations, the long string of digits at the tail end of each number acts like a random 12-digit fingerprint: two genuinely separate plant measurements will virtually never share the exact same 10 to 14 trailing digits (the chance of a single 12-digit match happening by coincidence is roughly one in a trillion). 'Digit splicing' is what happens when someone creates a fake data point by copying a real 14-digit number from one sample into another spreadsheet cell and then manually typing over, inserting, or deleting a few digits near the front to make the new number look slightly larger or smaller—leaving the long 10-to-14-digit tail untouched. Here, inspecting the paper's published Excel spreadsheets reveals dozens of hardcoded numbers constructed in exactly this way across six separate figures. For example, in Extended Data Fig. 5h, one plant sample's value is 0.782362415074545 while a supposedly different plant variety's value is 0.82362415074545—literally the exact same number with the single digit '7' deleted. In Extended Data Fig. 7j, all 9 out of 9 measurements reported for the susceptible control rice variety (MH63) were created by taking the 9 measurements from the resistant rice variety (Bph14) and tweaking 1 to 3 front digits—in one case even swapping two chunks of digits inside the number (1.0355693942882853 turned into 0.93942880355629). Crucially, this manual editing is not limited to baseline control bars: in Main Figure 5e and Extended Data Fig. 10c—key experiments meant to prove that knocking out the gene OsNBR1 keeps plant defenses turned on longer after insects stop feeding—numbers from the control plants were spliced into the knockout plants with their leading digits raised (for example, changing 1.0524319856266 into 1.319856266 by deleting '0524', and changing 1.16602855111622 into 1.46760285511162). When we re-run the paper's statistical test—a one-way analysis of variance (commonly shortened to ANOVA, a test that calculates a probability value, or p-value, indicating whether differences between groups could arise by chance)—on these spliced spreadsheet numbers, the results match the published p-values in the figures to all four decimal places, proving that the published graphs and statistical conclusions were built directly from the fabricated numbers.

**What the Paper Claimed:**  
The authors reported three biologically independent RT-qPCR replicates per genotype/time point across six experiments to show that: (1) uninfested susceptible MH63 and resistant Bph14 rice have equivalent baseline defense (OsICS1, OsNPR1, OsPR1a/b, OsPR5, OsPR10; Extended Data Fig. 5h) and autophagy gene expression (OsATG8a–c, OsNBR1; Extended Data Figs. 7j, 7k, 8e), and (2) knocking out OsNBR1 (Bph14-Osnbr1-1 and -2) prolongs elevated Wrky72 (Main Fig. 5e) and OsICS1/OsNPR1 (Extended Data Fig. 10c) transcript levels at 24–48 h after cessation of brown planthopper feeding.

**Why the Numbers / Images Break:**  
Independent RT-qPCR relative expression values computed from distinct biological replicates (each combining Ct measurements of a target gene and three reference genes) cannot share 9 to 14 consecutive non-repeating decimal digits while differing by single-digit deletions, front-digit insertions, or block transpositions. Across six figures, dozens of cell pairs exhibit deterministic string-editing signatures (e.g., 29/30 non-calibrator control cells in Extended Data Fig. 5h; 9/9 MH63 cells in Extended Data Fig. 7j; 5/5 non-calibrator control cells in Extended Data Fig. 8e; cross-genotype and cross-timepoint edits in Extended Data Fig. 10c and Main Fig. 5e), with joint coincidence probability far below 10^-200.

**What This Violation Implies:**  
The integrity of the RT-qPCR evidence across the entire manuscript is severely compromised. Not only were entire control cohorts (e.g., MH63 in Extended Data Figs. 5h, 7j, 8e—note Extended Data Fig. 5h's caption omits MH63 despite plotting it) fabricated from Bph14 values without conducting or reporting independent measurements, but digit splicing also directly fabricated/inflated knockout-line replicates (Bph14-Osnbr1-1 and -2) in Main Fig. 5e and Extended Data Fig. 10c, undermining the quantitative transcriptional proof for the paper's core claim that OsNBR1-mediated autophagy terminates BPH14-activated immunity after insect removal.

**Honest Error vs. Apparent Misconduct:**  
Unambiguous Level 3 Misconduct Indicator (deliberate data fabrication/manipulation). Every affected cell in the published Excel Source Data workbooks is stored as a hardcoded literal number (no spreadsheet formulas). No legitimate mathematical operation, normalization formula (2^-ΔΔCt), instrument export, rounding rule, or copy-paste accident can delete an interior digit (e.g., 0.782362415074545 → 0.82362415074545, removing '7'; 1.0524319856266 → 1.319856266, removing '0524'; 1.13579198851463 → 1.179198851463, removing '35'), prepend new digits while shifting 12 identical trailing digits to the right (e.g., 0.958835369513 → 1.0958835369513; 0.8031315842142 → 0.968031315842142), or swap two multi-digit interior blocks (1.0355693942882853 → 0.93942880355629; 1.01898184662117 → 1.1846621898174). Because this occurs systematically across dozens of replicates spanning six distinct figures—including 9/9 MH63 replicates in Extended Data Fig. 7j, 29/30 non-calibrator control cells in Extended Data Fig. 5h, 5/5 non-calibrator control cells in Extended Data Fig. 8e, and knockout-vs-control experimental comparisons in Main Fig. 5e and Extended Data Fig. 10c—honest error is mathematically excluded.

**Verbatim Quote / Table Excerpt:**
> Extended Data Fig. 5h: OsNPR1 MH63 E7=0.782362415074545 vs Bph14 H7=0.82362415074545; OsICS1 MH63 E6=1.0958835369513 vs Bph14 H6=0.958835369513; OsPR1b MH63 C9=1.031315842142, D9=0.8031315842142, E9=1.1315842142 vs Bph14 H9=0.968031315842142. Extended Data Fig. 7j: OsATG8a–c MH63 vs Bph14 (9/9 pairs spliced, e.g., D9=0.899870372405675 vs E9=0.9987037240567561; D14=0.93942880355629 vs E14=1.0355693942882853). Extended Data Fig. 8e: OsNBR1 MH63 C5=0.9886918000385, C6=1.10886918000385 vs Bph14 D6=1.0886918000385; C7=1.036650047182 vs D7=1.12036650047182. Extended Data Fig. 10c: OsICS1 48h Bph14 G7=1.1419377373025 copied to 72h Bph14 E8=1.1419377373025 and spliced into 72h Bph14-Osnbr1-1 H8=1.0419377373025 and J8=0.98419377373025; OsNPR1 24h Bph14 G10=1.16602855111622 spliced into 48h Bph14-Osnbr1-1 H11=1.46760285511162. Main Fig. 5e: Wrky72 48h Bph14 D11=1.0524319856266 spliced into Bph14-Osnbr1-2 F11=1.319856266.

### Finding 2: No statistical sample-size predetermination, randomization, or blinding, plus minor p-value transcription error in Extended Data Fig. 5h
- **Severity:** Note
- **Domain:** `statistics_methodology`
- **Exact Location in Paper:** `Methods — Statistical analysis (Page 14) and Extended Data Fig. 5h (panel h, OsPR1b)`
- **How We Checked It:** Direct inspection of Methods (Page 14), visual verification of Extended Data Fig. 5h (fig_01.png), and exact one-way ANOVA recomputation from 41586_2023_6197_MOESM17_ESM.xlsx::Extended Data Fig. 5h.

**Plain-English Explanation of the Method:**  
The authors transparently state in the Methods section that they did not calculate in advance how many plants or insects were needed for statistical power, did not assign plants to treatments randomly, and did not hide group identities from the researchers scoring plant damage. Separately, in Extended Data Fig. 5h, the printed probability value (p-value) comparing MH63 and Bph14 for the gene OsPR1b is 0.7472, which is an accidental duplicate of the adjacent OsPR1a subpanel's p-value; recalculating the one-way analysis of variance (ANOVA) from the spreadsheet yields 0.8934.

**What the Paper Claimed:**  
Standard statistical comparisons using one-way ANOVA in MS Excel and GraphPad Prism, with exact p-values reported on all bar graphs.

**Why the Numbers / Images Break:**  
Lack of blinding and randomization increases susceptibility to experimenter bias in subjective resistance scores (0–9 scale), and the OsPR1b printed p-value (0.7472) does not match the source data's actual ANOVA result (0.8934).

**What This Violation Implies:**  
Minor methodological transparency limitation (risk of observer bias in unblinded subjective damage scoring) and a minor graphical p-value transcription typo on OsPR1b (neither affects statistical conclusions on its own, though Extended Data Fig. 5h is independently invalidated by Level 3 digit splicing).

**Honest Error vs. Apparent Misconduct:**  
Minor hygiene / honest reporting flaw (Level 1). Transparently disclosed in Methods for study design, and the OsPR1b p-value mismatch (0.7472 vs 0.8934) is a straightforward label copy-paste typo from the adjacent OsPR1a subpanel.

**Verbatim Quote / Table Excerpt:**
> No statistical methods were used to predetermine the sample sizes. The experiments were not randomized, and investigators were not blinded to allocation during the experiments and outcome assessment.

---

## 4. Automated Deterministic Triggers (Tier 0 v4)

- `excel_digit_splicing:13`
- `subpanel_photo_dup:1`

---

## 5. Independent Third-Party Verification (For Human Reviewers & AI Agents)

All structured metadata, verbatim quotes, exact table/figure coordinates, and grant records for this case are packaged in [`evidence.json`](evidence.json).

### Prompt for Independent Third-Party AI Agent Review
```text
Independently audit our forensic claims for DOI 10.1038/s41586-023-06197-z ("A tripartite rheostat controls self-regulated host plant resistance to insects", Nature, 2023).
1. Read `evidence.json` in this folder and download the original open-access PDF and supplementary files from the publisher/PMC.
2. Check each `confirmed_forensic_findings` entry by verifying the exact `verbatim_quote` at `location` and recomputing every statistic, matrix eigenvalue, sample size, Excel formula, or image crop independently in Python.
3. Verify all listed grants in `funding_and_grants` against the paper's Funding/Acknowledgements section and CrossRef/OpenAlex.
4. Report CONFIRMED / PARTIALLY_CONFIRMED / REFUTED for each claim with your own exact numerical or visual proof.
```
