# Case 04: High-resolution silkworm pan-genome provides genetic insights into artificial selection and ecological adaptation

- **Audit Cohort:** Top 1,000 Entomology Papers Since 2006 (2006–2026)
- **Journal & Year:** *Nature Communications* (2022)
- **Impact:** **175 citations** (Rank **#701** in cohort)
- **DOI:** [10.1038/s41467-022-33366-x](https://doi.org/10.1038/s41467-022-33366-x)
- **Journal Prestige (OpenAlex):** 2-Year Mean Citedness = `20.81` | `h-index` = `790`
- **Classification:** `Level 3 — Apparent Misconduct Indicator` *(forensic anomaly documented for independent verification; formal misconduct findings rest with journals/institutions)*

---

## 1. Plain-English Summary (No Jargon)

Adjudication of TOP20-340 (L3_pro_direct) yields a final verdict of **L3_misconduct (Evidence Level 3, Top Spotlight)**, but for a completely different—and airtight—reason than the automated Tier 0/1 triggers. Both automated Tier 0/1 L3/L2 alerts were **refuted as false positives**: (1) the flagged 'excel_digit_splicing' in Source Data sheet Fig. 6d (cells R22C3, R38C3, R46C3 sharing the 11-digit decimal substring '93509680938') is NOT manual digit splicing, but an exact modular-arithmetic consequence of uniformly multiplying all 40 integer-milligram KO cocoon weights by a single batch-normalization constant 1.150531769839106 = 4219/3667 (since 74×4219×100 ≡ 66×4219 ≡ 3429 mod 3667), which actually reduces the apparent KO effect from -31.5% to -21.2% (leaving only a minor undisclosed-rescaling transparency note); and (2) the three 'subpanel_photo_duplication' flags in main_img4.png (actually Fig. 7, misidentified as Fig. 4 by Tier 1) are vector-graphics/axis-layout false alarms with near-zero/negative ZNCC and zero photographic duplication upon visual inspection. However, direct forensic audit of the published Source Data workbook (41467_2022_33366_MOESM14_ESM.xlsx) and Fig. 7 (main_img4.png) uncovered two confirmed substantive issues: **(1) Confirmed Level 3 Data Fabrication in Fig. 7b:** all six 'Sample 3' cells (E4, H4, E5, H5, E6, H6—the ONLY six live formulas in the entire 10-sheet Source Data workbook) literally contain live Excel `=AVERAGE(...)` formulas averaging Samples 1 and 2, yet are presented as three independent biological replicates (`n=3`, 'Three biological duplications were conducted'), plotted as third dots on every bar, and entered into df=4 Student's t-tests—artificially inflating t-statistics by sqrt(3) and turning a non-significant 6-hour difference (`n=2`: p = 0.0575) into a published `p = 0.0023` (and shrinking 12 h and 18 h p-values 50-fold and 131-fold). **(2) Confirmed Level 2 Serious Figure-vs-Source-Data Discordance in Fig. 7f:** pixel-calibrated measurement shows the plotted wild-type control bar (~0.117) is 3.8-fold lower than its own published Source Data mean (0.442 ± 0.096), exaggerating the apparent Wnt1 fold-change from 2.3-fold to 8.5-fold while retaining the Source Data's `p = 0.015` (p = 0.01516). Minor clerical labeling slips in Supplementary Fig. 1 and Fig. 7g are also noted.

---

## 2. Research Funding & Grants Supporting This Paper

| Funder / Agency | Grant / Award IDs | Verification Source(s) |
|---|---|---|
| National Natural Science Foundation of China | `31830094`, `32002229`, `U20A2058`, `SWURC2021001`, `CARS-18-ZJ0102`, `CARS-18`, `32002228` | CrossRef, OpenAlex, EuropePMC |
| Natural Science Foundation of Chongqing | `U20A2058`, `CARS-18` | OpenAlex |
| Southwest University | `SWURC2021001` | OpenAlex |
| Jiangsu University | *(Award ID not indexed in API)* | OpenAlex |
| Soochow University | *(Award ID not indexed in API)* | OpenAlex |
| Zhejiang University | *(Award ID not indexed in API)* | OpenAlex |

**Grant IDs parsed directly from manuscript PDF:** `31830094`, `32002228`, `32002229`

**Verbatim Funding / Acknowledgements Excerpt from Manuscript:**
> Acknowledgements We thank Chao Su at Northwest A&F University, Bing Li at Soochow University, Keping Chen at Jiangsu University, Yuyin Chen at Zhejiang University, Weizheng Cui at Shandong Agriculture University, Chaobin Luo at Sericulture Institute of Guizhou, Yongqiang Wang at Zhejiang Academy of Agriculture Science, Wenfu Xiao, Gang Liu, and Yian Chen at Sericulture Research Institute of Sichuan, Zhanpeng Dong at Sericulture and Apicultural Research institute of Yunnan, Anjie Wang at Shandong Institute of Sericulture, Tao Fan at Sericulture Institute of Anhui, Lihui Bi at Sericulture Institute of Guangxi Zhuang Autonomous Region (GZAR), Fan Wu at Economy Crops Institute of Hubei, Yuxia Wang at Shanxi Research Institute of Sericulture, and Junwen Ai at the Sericultural Research Institute of Hunan for helping in the collection of silkworm strains. We also thank Desheng Zhang from Southwest University for the figure “Phenotypic diversity in silkworms”. This work was supported by the National Natural Science Foundation of China (no. 31830094) to F.D., (no. U20A2058) to X.T., (no. 32002228) to LingLi Z., and (no. 32002229) to X.D., China Agriculture Research System of MOF and MARA (no. CARS-18-ZJ0102) to F.D., Creative Research Group of the Natural Science Foundation of Chongqing to F.D., and High-level Talents Program of Southwest University (no. SWURC2021001) to F.D.

---

## 3. Claim-by-Claim Forensic Evidence (Layman + Technical)

### Finding 1: All six 'Sample 3' biological replicates in Fig. 7b are fabricated via live Excel =AVERAGE() formulas of Samples 1 and 2, turning a non-significant 6-hour result (p = 0.0575) into p = 0.0023
- **Severity:** Level 3 (Apparent Misconduct Indicator)
- **Domain:** `source_data_integrity`
- **Exact Location in Paper:** `Source Data file 41467_2022_33366_MOESM14_ESM.xlsx, sheet 'Fig. 7b' (cells E4, H4, E5, H5, E6, H6), and Main Text Fig. 7b (main_img4.png, page 8)`
- **How We Checked It:** Direct XML inspection of 41467_2022_33366_MOESM14_ESM.xlsx (sheet 'Fig. 7b'), exact two-tailed equal-variance Student's t-test recalculation in Python for n=3 vs n=2, and visual inspection of main_img4.png (Fig. 7b) confirming the third plotted dot sits directly on the bar mean in all six bars.

**Plain-English Explanation of the Method:**  
In this experiment, the researchers used a laboratory test called quantitative reverse-transcription polymerase chain reaction (a method that measures how actively a specific gene is switched on by counting copies of its genetic message) to compare a gene called BmTret1-like between normal silkworm embryos and mutant embryos at 6, 12, and 18 hours. To show that a difference between two groups is real and not just random luck, scientists repeat the experiment on separate, independent biological samples (called biological replicates) and run a statistical calculation called a two-sample Student's t-test. That test produces a probability value (called a p-value)—the chance of seeing a gap that big purely by coincidence if there were truly no real difference; by convention, scientists require a p-value below 0.05 (less than a 5% chance of coincidence) to call a result statistically significant. Crucially, the t-test depends heavily on how many independent samples were actually measured and how spread out those measurements are (measured by the standard deviation, which captures the typical distance of individual readings from the group average). Here, the researchers only had two real measurements per group, not three. Instead of running a third real experiment, they typed an Excel spreadsheet formula (=AVERAGE) into the 'Sample 3' box for all six groups to create a fake third number equal to the exact midpoint of the first two numbers. Dropping a fake measurement right onto the exact average keeps the average unchanged, artificially shrinks the measured spread (standard deviation) by about 29%, and makes the statistical test think there is 50% more independent evidence than actually exists. That mathematical trick makes the test score 1.73 times larger and cuts the p-value dramatically—here, shrinking the 6-hour p-value 25-fold from 0.0575 (which fails the standard 0.05 cutoff) down to 0.0023 (which looks highly convincing).

**What the Paper Claimed:**  
In Fig. 7b, the authors reported measuring BmTret1-like gene expression across three independent biological replicates (labeled 'pnd/+ (n=3)' and 'pnd/pnd (n=3)' in the chart and 'Three biological duplications were conducted' in the caption) at 6 h, 12 h, and 18 h, reporting statistically significant reductions in pnd/pnd at all three timepoints: p = 0.0023 (6 h), p = 0.0006 (12 h), and p = 8.6e-05 (18 h).

**Why the Numbers / Images Break:**  
Inspection of the raw XML of the published Source Data workbook (41467_2022_33366_MOESM14_ESM.xlsx, sheet 'Fig. 7b') reveals that all six cells labeled 'Sample 3' (E4, H4, E5, H5, E6, H6—the ONLY six live formulas anywhere in the 10-sheet Source Data workbook) literally contain live Excel =AVERAGE() formulas averaging Samples 1 and 2. Appending the exact mean (x1+x2)/2 as a synthetic third replicate inflates the two-sample t-statistic by an exact factor of sqrt(3) (1.732x) and doubles degrees of freedom from 2 to 4. Exact two-tailed equal-variance Student's t-tests reproduce the published p-values only when the fabricated Sample 3 values are included: 6 h: t = 6.909, df = 4, p = 0.002302 (published: 0.0023) vs real n=2: t = 3.989, df = 2, p = 0.05748 (NOT significant at alpha = 0.05); 12 h: t = 9.863, df = 4, p = 0.000593 (published: 0.0006) vs real n=2: t = 5.695, df = 2, p = 0.02948; 18 h: t = 16.142, df = 4, p = 8.615e-05 (published: 8.6e-05) vs real n=2: t = 9.320, df = 2, p = 0.01132. Visually in Fig. 7b (main_img4.png), the third data dot sits squarely on the top edge (exact mean) of every single bar.

**What This Violation Implies:**  
The claimed sample size (n = 3 biological replicates) is false across the entire Fig. 7b dataset, the plotted standard deviation error bars are artificially compressed by a factor of 1/sqrt(2) (~0.707), and all three published p-values are mathematically invalid—specifically turning a non-significant 6-hour comparison (p = 0.0575) into a seemingly strong p = 0.0023, while inflating apparent significance 50-fold at 12 hours and 131-fold at 18 hours. While the qualitative biological conclusion that BmTret1-like loss disrupts diapause is also supported by independent CRISPR knockout experiments (Fig. 7c), the qRT-PCR expression panel (Fig. 7b) relies on six fabricated data points.

**Honest Error vs. Apparent Misconduct:**  
Strong Level 3 Misconduct Indicator (artificial replicate fabrication / sample-size inflation). This cannot be dismissed as an accidentally mislabeled summary column: the six cells are explicitly labeled as 'Sample 3' alongside 'Sample 1' and 'Sample 2', plotted as individual third dots in Fig. 7b, described in the figure legend and caption as 'n=3' and 'Three biological duplications were conducted', and entered as independent n=3 observations (4 degrees of freedom) into two-tailed Student's t-tests. Even under the most charitable hypothesis (undisclosed mean imputation because the lab only ran two biological replicates), manufacturing a synthetic third biological measurement from the average of two existing measurements without disclosure—and claiming three independent biological replicates to achieve p < 0.05 at the 6-hour timepoint—constitutes fabrication of data points and statistical significance.

**Verbatim Quote / Table Excerpt:**
> Caption (p. 8): "b In embryonic stages at 6, 12, and 18 hours, the expression level of BmTret1-like in homozygotes (pnd/pnd) is significantly lower than that in heterozygotes (+pnd/pnd). Three biological duplications were conducted. Data are shown as mean ± SD." | Raw Source Data XML (MOESM14_ESM.xlsx, sheet 'Fig. 7b'): R4: C4=0.062818, D4=0.0546999, E4=FORMULA(AVERAGE(C4:D4))->0.05875895; F4=0.043, G4=0.0417577, H4=FORMULA(AVERAGE(F4:G4))->0.04237885; R5: E5=FORMULA(AVERAGE(C5:D5))->0.1157405, H5=FORMULA(AVERAGE(F5:G5))->0.05984324; R6: E6=FORMULA(AVERAGE(C6:D6))->0.0562329, H6=FORMULA(AVERAGE(F6:G6))->0.02118778.

### Finding 2: Plotted wild-type control bar in Fig. 7f (~0.117) is 3.8-fold lower than its published Source Data mean (0.442), exaggerating the apparent Wnt1 fold-change from 2.3-fold to 8.5-fold while retaining the Source Data p-value (p = 0.015)
- **Severity:** Level 2 (Serious Analytical Error)
- **Domain:** `source_data_integrity`
- **Exact Location in Paper:** `Main Text Fig. 7f (main_img4.png, page 8) vs Source Data file 41467_2022_33366_MOESM14_ESM.xlsx, sheet 'Fig. 7f' (cells B4:G4)`
- **How We Checked It:** Pixel-calibrated y-axis measurement of main_img4.png (Fig. 7f ticks at y=675.5, 750.5, 825.5, 900.5; exact spacing 75.0 px per 0.5 units) compared against raw values and two-tailed Student's t-test recalculation from MOESM14_ESM.xlsx sheet 'Fig. 7f'.

**Plain-English Explanation of the Method:**  
In Fig. 7f, the authors compare how strongly a color-patterning gene called Wnt1 is switched on in the skin of normal silkworms (+/+, green bar) versus mutant silkworms carrying a large DNA deletion (LC/+, blue bar), using a bar chart where taller bars mean higher gene activity and vertical error lines show the standard deviation (how spread out the three individual measurements are). Nature Communications requires authors to publish a 'Source Data' spreadsheet containing the exact numbers used to draw each chart so independent readers can verify the plot and statistics. When we measured the exact pixel height of the bars in Fig. 7f against the numbered vertical scale (0.0 to 1.5), the mutant blue bar sits at 0.99—matching its Source Data average of 1.00. However, the normal green bar is drawn at just 0.12, nearly four times shorter than the Source Data average of 0.44 for those same normal silkworms. Even more tellingly, the printed probability value (p-value = 0.015, from a two-sample Student's t-test) matches the Source Data numbers (0.44 versus 1.00 gives p = 0.0152), whereas the bars actually drawn in the picture (0.12 versus 1.00) would produce a p-value roughly seven times smaller (around 0.002). This proves the published bar chart and the published raw data table do not match, making the gene's increase look roughly 8.5-fold in the picture when the underlying Source Data only show a 2.3-fold increase.

**What the Paper Claimed:**  
In Fig. 7f, the authors plotted relative Wnt1 expression in normal (+/+) versus LC/+ mutant epidermis with a two-tailed Student's t-test p-value of 0.015, visually depicting an ~8.5-fold increase in Wnt1 expression in LC/+ (bar ~0.99) relative to +/+ (bar ~0.12), and stated 'Source data are provided as a Source Data file.'

**Why the Numbers / Images Break:**  
Pixel measurement of Fig. 7f (with exact tick spacing of 75.0 px per 0.5 y-axis units) places the LC/+ blue bar at 0.990 (matching Source Data LC mean = 1.0000 ± 0.2170) and the +/+ green bar at 0.117 (error bar ~0.08–0.16), whereas the published Source Data for Fig. 7f lists WT values of 0.5436, 0.3533, and 0.4285 (mean = 0.4418 ± 0.0958)—3.79 times higher than plotted. Furthermore, a two-tailed equal-variance Student's t-test on the Source Data yields t = -4.075, df = 4, p = 0.01516 (matching the printed p = 0.015), whereas the plotted bar heights and error bars (~0.117 ± 0.035 vs ~1.000 ± 0.217) would yield p ~ 0.0022. Thus the plotted +/+ bar is irreconcilable with both the Source Data and the printed p-value.

**What This Violation Implies:**  
Readers inspecting Fig. 7f are shown a visually exaggerated (~8.5-fold) upregulation of Wnt1 that directly contradicts the paper's own Source Data (~2.26-fold increase), and the plotted control bar cannot be reproduced from the provided Source Data. The qualitative direction (higher Wnt1 in LC/+) and statistical significance (p = 0.0152) still hold in the Source Data, so the core biological claim survives, but the figure and Source Data require correction to reconcile which dataset is authoritative.

**Honest Error vs. Apparent Misconduct:**  
Level 2 Serious Honest Error (major figure-versus-source-data discordance). Because the printed p-value (p = 0.015) matches the published Source Data (p = 0.01516) rather than the much smaller p-value implied by the plotted bar heights (p ~ 0.002), this is plausibly an honest version-control or plotting error (e.g., updating the Source Data file and p-value from a newer replicate set while leaving an older or differently scaled bar graphic for the +/+ control in the final figure) rather than conclusively intentional visual manipulation—though it seriously misleads readers about the magnitude of the effect.

**Verbatim Quote / Table Excerpt:**
> Fig. 7f (main_img4.png): y-axis 0.0–1.5, green (+/+) bar height ~0.117, blue (LC/+) bar height ~0.990, printed p = 0.015. | Source Data (MOESM14_ESM.xlsx, sheet 'Fig. 7f'): WT (B4:D4) = 0.543598, 0.353320, 0.428539 (mean = 0.4418, SD = 0.0958); LC (E4:G4) = 1.210614, 0.777111, 1.012276 (mean = 1.0000, SD = 0.2170).

### Finding 3: Undisclosed constant rescaling (×1.150531769839106 = 4219/3667) of all 40 BmE2F1 knockout cocoon shell weights in Fig. 6d Source Data without reporting the normalization or separate wild-type control batch
- **Severity:** Note
- **Domain:** `reporting_transparency`
- **Exact Location in Paper:** `Source Data file 41467_2022_33366_MOESM14_ESM.xlsx, sheet 'Fig. 6d' (cells C17:C56), and Main Text Fig. 6d caption/Methods`
- **How We Checked It:** Exact numerical factorization of all 40 values in MOESM14_ESM.xlsx sheet 'Fig. 6d' (C17:C56) showing 0.00e+00 floating-point residual across all 40/40 cells for raw_mg * 1.150531769839106 / 1000, where 4219/3667 = 1.1505317698391055... and sum(WT[:38]) = 4.219 g.

**Plain-English Explanation of the Method:**  
In Fig. 6d, the researchers weighed dried silkworm cocoon shells in grams to test whether knocking out a gene called BmE2F1 lowers silk yield and overexpressing it raises silk yield. The normal (wild-type) and overexpression weights in the spreadsheet are clean 3-decimal balance readings (like 0.116 grams), rounded to the nearest milligram. Every single one of the 40 knockout weights, however, has 15 to 17 decimal places because each raw milligram weight was multiplied by the exact same constant number: 1.150531769839106 (which equals the fraction 4219 divided by 3667). Because silkworms reared in different batches can differ in baseline cocoon weight, biologists sometimes rescale one batch using the ratio of the two batches' normal control averages so all groups can be drawn next to a single control bar. Importantly, multiplying the knockout weights by 1.15 actually made the knockout reduction look smaller (21.2% instead of 31.5%), so this was not done to exaggerate the result. The minor problem is simply one of transparency: neither the spreadsheet nor the paper explains that the knockout weights were rescaled or provides the separate control batch used to calculate the scaling factor.

**What the Paper Claimed:**  
The Source Data sheet 'Fig. 6d' presents columns 'WT (g)', 'KO (g)', and 'OE (g)' as raw cocoon shell weights in grams without stating that 'KO (g)' values were linearly rescaled from an underlying raw measurement set.

**Why the Numbers / Images Break:**  
While WT (n=39) and OE (n=39) are exact 0.001 g balance measurements, all 40 KO cells (C17:C56) are exact IEEE-754 products of integer-milligram values (0.046–0.106 g, raw mean 0.07610 g) multiplied by 1.150531769839106 (max residual 0.00e+00 across 40/40 cells). Neither the Methods, Fig. 6d caption, nor Source Data notes discloses this rescaling.

**What This Violation Implies:**  
Minor transparency gap: independent analysts cannot verify the original KO-versus-contemporary-WT comparison or control variance without the unscaled KO weights and the separate WT control batch, though the biological conclusion (strong reduction in cocoon shell weight upon BmE2F1 knockout) is unaffected.

**Honest Error vs. Apparent Misconduct:**  
Minor methodological/reporting transparency omission (Honest Practice Lacking Disclosure; NOT misconduct or digit splicing). Scaling the knockout values upward by 1.15053x actually reduces the apparent knockout effect (from -31.5% relative to the displayed WT column to -21.2%, matching the text's '22%' reduction) and widens the knockout standard deviation (from 0.0138 g to 0.0159 g). This is the opposite of data inflation or fabrication; it is consistent with routine cross-batch normalization (multiplying a separately reared knockout batch by WT_batch1 / WT_batch2, where 4.219 g / 38 = 0.11103 g and 3.667 g / 38 = 0.09650 g) to display WT, KO, and OE on a single shared WT axis—only the lack of disclosure and omission of the contemporary KO-batch WT control data represent a minor reporting shortcoming.

**Verbatim Quote / Table Excerpt:**
> Source Data (MOESM14_ESM.xlsx, sheet 'Fig. 6d'): R16: Sample | WT (g) | KO (g) | OE (g); R17: B17=0.116, C17=0.081687755658576514 (= 0.071 * 1.150531769839106), D17=0.133; R32: C32=0.1150531769839106 (= 0.100 * 1.150531769839106).

### Finding 4: Minor clerical labeling slips: Supplementary Fig. 1 caption cites '(h)' and '(i)' instead of '(g)' and '(h)', and Fig. 7g caption states 'Scale bar, 5 mm' while printed scale bars in the image read '1 mm'
- **Severity:** Note
- **Domain:** `editorial_hygiene`
- **Exact Location in Paper:** `Supplementary Information p. 3 (Supplementary Fig. 1 caption) and Main Text p. 8 (Fig. 7g caption vs main_img4.png)`
- **How We Checked It:** Direct text verification in TOP20-340_text.txt (lines 822–825 and 4065–4067) and visual inspection of main_img4.png (fig_01.png).

**Plain-English Explanation of the Method:**  
These are ordinary proofreading typos in figure captions and labels: in Supplementary Fig. 1, the caption describes two charts labeled g and h but accidentally writes '(h)' and '(i)' in the next sentence; in Fig. 7g, the caption says the scale bar equals 5 millimeters whereas the scale bars printed directly on the photographs say 1 millimeter, and the vertical axis spells 'expression' as 'expreesion'. None of these typos alters the underlying experiments or conclusions.

**What the Paper Claimed:**  
Supplementary Fig. 1 caption refers to expression level as '(h)' and tissue breadth as '(i)' while labeling them 'g and h', and Fig. 7g caption states 'Scale bar, 5 mm' for micrographs labeled '1 mm'.

**Why the Numbers / Images Break:**  
In Supplementary Fig. 1, panel g is expression level (FPKM), panel h is tissue breadth (Percentage of tissues), and panel i is GO annotation percentage; in Fig. 7g, the printed micrograph scale bars explicitly read '1 mm', contradicting the caption's '5 mm'.

**What This Violation Implies:**  
No impact on scientific validity; routine typographical errata.

**Honest Error vs. Apparent Misconduct:**  
Purely minor clerical/copy-editing oversights with zero scientific or integrity impact.

**Verbatim Quote / Table Excerpt:**
> Supplementary Fig. 1 caption (p. 3): "g and h, The expression of core, softcore, dispensable, and private genes. Core genes expressed at a higher level (h) and in more tissues (i) than dispensable and private genes." | Fig. 7g caption (p. 8): "CT, control (LC/+). Scale bar, 5 mm." (vs printed "1 mm" scale bars on both CT and RNAi micrographs in main_img4.png).

---

## 4. Automated Deterministic Triggers (Tier 0 v4)

- `excel_digit_splicing:1`
- `subpanel_photo_dup:3`

---

## 5. Independent Third-Party Verification (For Human Reviewers & AI Agents)

All structured metadata, verbatim quotes, exact table/figure coordinates, and grant records for this case are packaged in [`evidence.json`](evidence.json).

### One-Command Deterministic Reproduction
```bash
uv run audits/entomology_top1000_2006/l3_cases/04_rank701_nature_communications_2022_s41467_022_33366_x/verify.py
```

### Prompt for Independent Third-Party AI Agent Review
```text
Independently audit our forensic claims for DOI 10.1038/s41467-022-33366-x ("High-resolution silkworm pan-genome provides genetic insights into artificial selection and ecological adaptation", Nature Communications, 2022).
1. Read `evidence.json` in this folder and download the original open-access PDF and supplementary files from the publisher/PMC.
2. Check each `confirmed_forensic_findings` entry by verifying the exact `verbatim_quote` at `location` and recomputing every statistic, matrix eigenvalue, sample size, Excel formula, or image crop independently in Python.
3. Verify all listed grants in `funding_and_grants` against the paper's Funding/Acknowledgements section and CrossRef/OpenAlex.
4. Report CONFIRMED / PARTIALLY_CONFIRMED / REFUTED for each claim with your own exact numerical or visual proof.
```
