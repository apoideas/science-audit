# Case 01: Jasmonate response decay and defense metabolite accumulation contributes to age-regulated dynamics of plant insect resistance

- **Audit Cohort:** Top 1,000 Entomology Papers Since 2006 (2006–2026)
- **Journal & Year:** *Nature Communications* (2017)
- **Impact:** **261 citations** (Rank **#307** in cohort)
- **DOI:** [10.1038/ncomms13925](https://doi.org/10.1038/ncomms13925)
- **Journal Prestige (OpenAlex):** 2-Year Mean Citedness = `20.81` | `h-index` = `790`
- **Classification:** `Level 3 — Apparent Misconduct Indicator` *(forensic anomaly documented for independent verification; formal misconduct findings rest with journals/institutions)*

---

## 1. Plain-English Summary (No Jargon)

Adversarial Tier 2B forensic adjudication of TOP20-338 confirms **Level 3 Misconduct Indicators** (`L3_misconduct`, evidence level 3, top spotlight) while decisively refuting both automated Tier 0 image-duplication flags as benign false positives. Direct programmatic verification of Supplementary Tables 1–6 (pp. 22–27, underlying Figure 7a, c, f, h and Supplementary Figure 17a, b) confirms that **20 of 23 columns (145 of 169 numeric cells)** use exact synthetic constant-percentage standard deviation templates (20.00% across 14 columns in Tables 2, 4, and 5; 19.51% across both genotypes in Table 3; 17.56% across all three treatments in Table 6; and 22.26% in Table 1 16D), with `Total` standard deviations equaling the arithmetic sum of individual compound standard deviations rather than root-sum-of-squares, and even the 3 remaining columns showing exact 20.00% anchors with round manual perturbations (+0.20, −0.80, etc.). Beyond Tier 2A Flash's findings, Tier 2B verification uncovered two additional serious defects: (1) **copy-and-tweak duplication** between Supplementary Table 2 (`WT 16 D`, 16-day-old rapidly expanding leaves) and Supplementary Table 5 (`Vigor`, 14-day-old first two leaves), where 5 of 7 compounds are verbatim identical to two decimal places while `4MSOB` and `I3M` were bumped by exact tenths (+0.30 and +0.10) with live-formula 20.00% SD and Total recalculation; and (2) **statistical failure of the key leaf-excision claim** in Figure 7h / Supplementary Table 6 (`Intact` 36.48±6.41 vs. `Cut` 28.16±4.94, n = 3), which yields `t = 1.781`, two-tailed `p = 0.1496` (and one-tailed `p = 0.0748`), contradicting the text's claim of significance at `p < 0.05`. Conversely, visual and pixel-level inspection of the flagged figures (`fig_01.png`, `fig_02.png`, `fig_03.png`) confirms that `main_img11.png` vs. `main_img12.png` are distinct bar charts (Figure 3a vs. 3b) sharing axis/legend templates, and `main_img14.png` `panel_r2c0` vs. `panel_r3c0` are blank negative-control yeast spots with near-zero interior correlation (`ZNCC = 0.0512` once white borders are excluded).

---

## 2. Research Funding & Grants Supporting This Paper

| Funder / Agency | Grant / Award IDs | Verification Source(s) |
|---|---|---|
| Chinese Academy of Sciences | `XDB11030000` | OpenAlex |

---

## 3. Claim-by-Claim Forensic Evidence (Layman + Technical)

### Finding 1: Synthetic constant-percentage standard deviation templates across Supplementary Tables 1–6 (20 of 23 columns; 145 of 169 numeric cells), with manual round-number tweaks in the remaining columns
- **Severity:** Level 3 (Apparent Misconduct Indicator)
- **Domain:** `statistical_integrity`
- **Exact Location in Paper:** `Supplementary Tables 1–6 (pp. 22–27), plotted in Figure 7a, c, f, h (p. 9) and Supplementary Figure 17a, b (p. 17)`
- **How We Checked It:** Full programmatic audit in Python of all 169 numeric mean ± standard deviation cells across all 23 columns of Supplementary Tables 1–6 (pp. 22–27), testing exact two-decimal rounding feasibility intervals for a single constant ratio k = SD / mean per column, comparing arithmetic sums of individual standard deviations against Total standard deviations and independent root-sum-of-squares benchmarks, and inspecting residual deviations from 0.20 × mean in the 3 non-uniform columns.

**Plain-English Explanation of the Method:**  
To measure how much bitter defense chemical (called glucosinolates) plants make at different ages, the researchers ran leaf extracts through a laboratory chemical-weighing machine called liquid chromatography–mass spectrometry. They reported running three separate plant samples per condition (written as n = 3) and summarized each chemical as an average plus-or-minus a standard deviation—where the standard deviation measures how much the three plant samples bounced up and down around their average. In real biological experiments, that bounce (spread) changes randomly from one chemical to the next and from one group of plants to the next: one chemical might vary by 6%, another by 19%, another by 31%. Here, however, across 20 out of 23 data columns in six separate tables (145 out of 169 numbers), every single chemical's spread—and even the spread of the combined Total row—is an exact, fixed percentage of its average: 20.00% in 14 separate columns across Tables 2, 4, and 5; 19.51% in both columns of Table 3; 17.56% in all three columns of Table 6; and 22.26% in the 16-day column of Table 1. Worse still, when you add seven independent chemicals together into a Total, random up-and-down fluctuations partly cancel out (just as weighing seven items separately produces less total wobble than adding all seven worst-case wobbles together). Mathematically, the spread of a Total can equal the simple sum of the seven individual spreads only if all seven chemicals rose and fell in exact, 100% mathematical lockstep across every plant—something impossible in real biology, but guaranteed automatically if someone multiplies every average in a spreadsheet by a single fixed percentage such as 0.20. Even the remaining three columns reveal the same template, keeping exact 20.00% spreads on several chemicals while altering others by neat round numbers like +0.20 or −0.80.

**What the Paper Claimed:**  
The authors claimed to quantify seven individual glucosinolates and total glucosinolate concentrations in six separate liquid chromatography–mass spectrometry (LC-MS) experiments across multiple plant ages, leaf stages, mutant genotypes (myb28 myb29, cyp79b2 cyp79b3, 35S:MIR156, SPL9:rSPL9, coi1-2), and leaf-cutting treatments, reporting each value as the mean ± standard deviation of three independent replicates (n = 3) and testing group differences with Student's t-tests (Figure 7a, c, f, h; Supplementary Figure 17a, b; Supplementary Tables 1–6).

**Why the Numbers / Images Break:**  
Exact numerical auditing shows that 20 of 23 columns (145 of 169 numeric cells; note: Tier 2A Flash slightly overcounted Table 2 as 36 cells instead of 33 because myb28 myb29 has 3 non-'n.d.' rows per column) conform to an exact constant ratio k = SD / mean within two-decimal rounding precision: (1) k = 0.2000 across all 6 columns of Table 2 (33/33 cells), 6 of 8 columns of Table 4 (48/48 cells), and both columns of Table 5 (16/16 cells); (2) k = 0.1951 (interval [0.1950, 0.1953]) across both columns of Table 3 (16/16 cells); (3) k = 0.1756 (interval [0.1755, 0.1757]) across all 3 columns of Table 6 (24/24 cells); and (4) k = 0.2226 (interval [0.2223, 0.2229]) in Table 1 16D (8/8 cells). In every affected column, the sum of the individual compound standard deviations equals the reported Total standard deviation (ratio 0.998–1.002) rather than the root-sum-of-squares (e.g., Table 4 20D WT: sum(SD) = 6.30 = Total SD vs. root-sum-of-squares = 3.33), which by the Minkowski/Cauchy–Schwarz inequality requires impossible perfect r = +1.0000 linear correlation among all seven compounds. Even the 3 remaining columns confirm the same synthetic origin: in Table 4, 40D WT and 40D 35S:MIR156 retain exact 20.00% ratios on 3 of 7 compounds each while deviating on others by exact round manual edits (+0.20, +0.20, −0.80, −0.06 in 40D 35S:MIR156; −0.20, −0.04 in 40D WT) with sum(SD) still matching Total SD (14.32 vs. 14.31 vs. root-sum-of-squares 8.74); and Table 1 24D shows 6 of 7 compounds at 19.6%–20.3% (including the manual typing artifact '3.38±0.0.67') with sum(SD) = 4.50 vs. Total SD = 4.48. Automated Tier 0 screening missed this solely because the PDF encoded '±' using a private-use Symbol-font character (\uf0b1).

**What This Violation Implies:**  
All glucosinolate dispersion estimates (error bars) and downstream statistical significance tests (Student's t-tests) in Figure 7a, c, f, h, Supplementary Figure 17a, b, and Supplementary Tables 1–6—which underpin the paper's central compensation model that constitutive glucosinolate accumulation and leaf-to-leaf recycling explain age-related insect resistance—are scientifically invalid and appear not to derive from genuine independent n = 3 biological replicates.

**Honest Error vs. Apparent Misconduct:**  
Clear Level 3 misconduct indicator (fabricated/synthetic error bars). Benign laboratory explanations—such as shared variation in dried leaf weight or in the sinigrin internal chemical standard across three replicates—are mathematically ruled out because: (1) seven chemically distinct glucosinolates in three real plants vary independently and cannot maintain identical peak ratios across all compounds to four decimal places; (2) completely separate genotypes and experimental treatments (such as wild-type vs. cyp79b2 cyp79b3 in Table 3 at 19.51%, Intact vs. Wounded vs. Cut in Table 6 at 17.56%, and 14 separate groups across Tables 2, 4, and 5 at 20.00%) cannot share the exact same three dry weights or internal-standard fluctuations; and (3) the two non-uniform columns of Table 4 retain exact 20.00% values on three compounds each while departing on the other compounds by exact hand-edited round increments (+0.20, +0.20, −0.80, −0.06, −0.20, −0.04). Presenting formula-generated percentage error bars as biological triplicates (n = 3) and running Student's t-tests on them is not an honest clerical error.

**Verbatim Quote / Table Excerpt:**
> Supplementary Table 2 (WT 16 D): 3MSOP 0.32±0.06, 4MSOB 11.34±2.27, 5MSOP 0.70±0.14, 4MTB 2.13±0.43, 8MSOO 1.28±0.26, I3M 3.11±0.62, 1MO-I3M 0.07±0.01, Total 18.95±3.79 ... Supplementary Table 3 (WT / cyp79b2 cyp79b3): 4MSOB 19.82±3.87 / 20.64±4.03, Total aliphatic 29.42±5.74 / 27.57±5.38 ... Supplementary Table 6 (Intact / Wounded / Cut): Total 36.48±6.41 / 50.91±8.94 / 28.16±4.94 ... Figure 7 legend: 'GLSs content was detected by LC-MS (a,c,f,h). Error bars represent ±s.d. (n = 3).'

### Finding 2: Unacknowledged copy-and-tweak duplication of 5 of 7 glucosinolate measurements from Supplementary Table 2 (16-day-old rapidly expanding leaves) into Supplementary Table 5 (14-day-old first two leaves) with live-formula 20% SD recalculation
- **Severity:** Level 3 (Apparent Misconduct Indicator)
- **Domain:** `data_fabrication_or_duplication`
- **Exact Location in Paper:** `Supplementary Table 2 ('WT 16 D', p. 23, plotted in Fig. 7a) vs. Supplementary Table 5 ('Vigor', 14-day-old first two leaves, p. 26, plotted in Fig. 7f)`
- **How We Checked It:** Exhaustive pairwise cross-table comparison in Python across all 23 columns of Supplementary Tables 1–6 (pp. 22–27), verifying exact value matches, arithmetic differences, and exact preservation of the 20.00% SD/mean ratio and column summation.

**Plain-English Explanation of the Method:**  
In two supposedly separate experiments, the authors measured seven plant defense chemicals (glucosinolates) using a chemical-weighing machine: one experiment tested rapidly expanding leaves from 16-day-old plants (Supplementary Table 2), and another tested the first two leaves of 14-day-old plants to compare young vigorous leaves against dying 28-day-old leaves (Supplementary Table 5). When we place those two columns side by side, five of the seven chemicals have the exact same average and the exact same spread down to the hundredth decimal place (0.32, 0.70, 2.13, 1.28, and 0.07). In real laboratory chemistry, two different sets of plants harvested at different ages do not produce five identical two-decimal measurements by luck. Even more revealing are the only two chemicals that differ: one moved up by exactly 0.30 (from 11.34 to 11.64, changing a single digit from 3 to 6) and the other moved up by exactly 0.10 (from 3.11 to 3.21, changing a single digit from 1 to 2). If that were an accidental typing mistake while copying an old table, the spread numbers next to them and the Total at the bottom would not have changed. Instead, the spread numbers updated automatically to stay at exactly 20% of the newly altered averages (2.27 became 2.33; 0.62 became 0.64), and the Total automatically increased by 0.40 with its spread updating to exactly 20% (18.95 ± 3.79 became 19.35 ± 3.87). That is the digital fingerprint of copying a column in a spreadsheet programmed to fake 20% error bars, then tweaking two numbers by hand so the column looks like a brand-new experiment.

**What the Paper Claimed:**  
Supplementary Table 2 ('WT 16 D', Fig. 7a) reports glucosinolate measurements from rapidly expanding leaves of 16-day-old plants in long days, while Supplementary Table 5 ('Vigor', Fig. 7f) presents a separate leaf-senescence experiment measuring the first two leaves of 14-day-old plants vs. 28-day-old plants.

**Why the Numbers / Images Break:**  
Five of seven individual glucosinolate values in Table 5 ('Vigor', 14D) are verbatim identical to Table 2 ('WT 16 D') to two decimal places in both mean and standard deviation (3MSOP: 0.32±0.06; 5MSOP: 0.70±0.14; 4MTB: 2.13±0.43; 8MSOO: 1.28±0.26; 1MO-I3M: 0.07±0.01). The remaining two compounds differ by exact tenths-place single-digit increments (4MSOB: 11.34→11.64, +0.30; I3M: 3.11→3.21, +0.10), with both standard deviations simultaneously updating to exact 20.00% (2.27→2.33, +0.06; 0.62→0.64, +0.02) and the Total updating from 18.95±3.79 to 19.35±3.87 (+0.40 / +0.08). No other pair among the 23 columns across Tables 1–6 shares even two identical compound means.

**What This Violation Implies:**  
Beyond fabricating constant-percentage standard deviations, this finding demonstrates active manipulation of the underlying mean values themselves—reusing a prior table column and manually editing two cells to disguise it as an independent experiment supporting Figure 7f (glucosinolate decline during leaf senescence).

**Honest Error vs. Apparent Misconduct:**  
Unmistakable Level 3 misconduct indicator (deliberate data duplication with manual alteration). Independent laboratory measurements of two different ages/leaf sets cannot match to 0.01 micromoles per gram dry weight across five separate chemicals by coincidence. Crucially, this cannot be dismissed as honest reuse of a baseline control accompanied by an accidental transcription typo: if '11.34' and '3.11' had been accidentally mistyped as '11.64' and '3.21' while copying text into a manuscript table, their paired standard deviations ('2.27' and '0.62') and the Total ('18.95±3.79') would have stayed unchanged. Instead, both standard deviations and the Total mean and standard deviation recalculated automatically to exact 20.00% values ('2.33', '0.64', and '19.35±3.87'), proving that the Table 2 column was duplicated inside a spreadsheet with live =0.20*mean and =SUM formulas and that two cells were deliberately bumped by +0.30 and +0.10 to present the reused data as a distinct 14-day-old experiment.

**Verbatim Quote / Table Excerpt:**
> Supplementary Table 2 (WT 16 D, 16-day-old rapidly expanding leaves): 3MSOP 0.32±0.06, 4MSOB 11.34±2.27, 5MSOP 0.70±0.14, 4MTB 2.13±0.43, 8MSOO 1.28±0.26, I3M 3.11±0.62, 1MO-I3M 0.07±0.01, Total 18.95±3.79 | Supplementary Table 5 (Vigor, 14-day-old first two leaves): 3MSOP 0.32±0.06, 4MSOB 11.64±2.33, 5MSOP 0.70±0.14, 4MTB 2.13±0.43, 8MSOO 1.28±0.26, I3M 3.21±0.64, 1MO-I3M 0.07±0.01, Total 19.35±3.87

### Finding 3: Claimed statistically significant glucosinolate reduction after older-leaf removal ('Cut' vs. 'Intact', Figure 7h / Supplementary Table 6) fails Student's t-test under both two-tailed and one-tailed testing
- **Severity:** Level 2 (Serious Analytical Error)
- **Domain:** `statistical_integrity`
- **Exact Location in Paper:** `Page 8 (Results, lines 1143–1146), Figure 7h (p. 9), and Supplementary Table 6 (p. 27)`
- **How We Checked It:** Exact analytical Student's t-test calculation (df = 4, n = 3 per group) in Python using the exact Student-t cumulative distribution function for df = 4, verified under equal-variance two-tailed, equal-variance one-tailed, Welch's unequal-variance, and unadjusted population-SD (ddof = 0) variants.

**Plain-English Explanation of the Method:**  
To test whether older dying leaves recycle and ship their defense chemicals to younger leaves, the researchers snipped off the first five leaves of young plants ('Cut'), injured those leaves without removing them ('Wounded'), or left plants untouched ('Intact'), and then measured defense chemicals in the remaining four leaves across three samples per group. To decide whether the drop from the Intact average (36.48) to the Cut average (28.16) was real rather than random noise, they reported using a Student's t-test—a standard mathematical test that compares the gap between two averages against how widely the measurements scatter, producing a probability called a p-value. By scientific convention, a p-value below 0.05 (less than a 5% chance of seeing such a gap by luck alone) is required to call a difference 'statistically significant.' However, when we plug the paper's own published numbers for Intact (36.48 ± 6.41) and Cut (28.16 ± 4.94) with three samples per group into the Student's t-test formula, the p-value is 0.15—meaning a 15% chance of occurring by random luck, well above the 0.05 threshold. Even if the researchers used a less strict one-sided test (which only checks for a drop in one direction), the p-value is still 0.075, which still fails the 0.05 cutoff. Two other comparisons in Figure 7 (16-day vs. 20-day wild-type plants in Figure 7a, and Intact vs. Wounded in Figure 7h) also fail standard two-sided t-tests (p = 0.069 and p = 0.086) and would only pass if undisclosed one-sided tests were used.

**What the Paper Claimed:**  
The authors claimed that removing the first five leaves ('Cut') produced a statistically significant reduction in total glucosinolates in leaves #6–9 compared with untouched control plants ('Intact') using Student's t-test (*P < 0.05, n = 3), serving as the primary experimental evidence for vegetative leaf-to-leaf glucosinolate recycling.

**Why the Numbers / Images Break:**  
Using the published Total glucosinolate values in Supplementary Table 6 (Intact: 36.48 ± 6.41 vs. Cut: 28.16 ± 4.94; n = 3 per group, df = 4), an unpaired two-sample Student's t-test yields t = 1.781, two-tailed p = 0.1496 (not significant). It remains non-significant under an undisclosed one-tailed test (p = 0.0748), Welch's t-test (two-tailed p = 0.1530), and even if the reported SDs were miscomputed with denominator N instead of N−1 (two-tailed p = 0.0946). In addition, Fig. 7a WT 16D vs. 20D (18.95 ± 3.79 vs. 28.77 ± 5.76; t = −2.467, two-tailed p = 0.0692) and Fig. 7h Intact vs. Wounded (36.48 ± 6.41 vs. 50.91 ± 8.94; t = −2.272, two-tailed p = 0.0855) also fail standard two-tailed Student's t-tests at p < 0.05.

**What This Violation Implies:**  
The key experimental test supporting the paper's leaf-to-leaf glucosinolate transport/recycling model (Figure 7h) does not achieve statistical significance against the intact control using the paper's own published data, weakening a major mechanistic conclusion independently of the synthetic standard deviation templates.

**Honest Error vs. Apparent Misconduct:**  
Level 2 serious statistical error on its own (failed significance calculation / undisclosed one-tailed testing), which compounds the Level 3 synthetic-SD findings in Supplementary Table 6. Even if the reported means and synthetic 17.56% standard deviations are taken at face value, the claimed statistically significant drop in Cut vs. Intact plants (p < 0.05) cannot be reproduced under standard Student's t-testing (two-tailed p = 0.1496; one-tailed p = 0.0748), implying that the reported statistical significance either was asserted without calculation or came from unreported numbers discordant with Supplementary Table 6.

**Verbatim Quote / Table Excerpt:**
> Page 8: 'Indeed, removal of the first five leaves reduced the accumulation of GLSs in the rest four leaves: the content was significantly lower than that in the wounding control and significantly lower than that in the intact control (Fig. 7h and Supplementary Table 6).' | Figure 7 caption: 'Error bars represent ±s.d. (n = 3)... Asterisk indicates significant difference (Student's t-test, *P<0.05, **P<0.01).' | Supplementary Table 6: 'Total: Intact 36.48±6.41, Wounded 50.91±8.94, Cut 28.16±4.94'

---

## 4. Automated Deterministic Triggers (Tier 0 v4)

- `subpanel_photo_dup:2`

---

## 5. Independent Third-Party Verification (For Human Reviewers & AI Agents)

All structured metadata, verbatim quotes, exact table/figure coordinates, and grant records for this case are packaged in [`evidence.json`](evidence.json).

### Prompt for Independent Third-Party AI Agent Review
```text
Independently audit our forensic claims for DOI 10.1038/ncomms13925 ("Jasmonate response decay and defense metabolite accumulation contributes to age-regulated dynamics of plant insect resistance", Nature Communications, 2017).
1. Read `evidence.json` in this folder and download the original open-access PDF and supplementary files from the publisher/PMC.
2. Check each `confirmed_forensic_findings` entry by verifying the exact `verbatim_quote` at `location` and recomputing every statistic, matrix eigenvalue, sample size, Excel formula, or image crop independently in Python.
3. Verify all listed grants in `funding_and_grants` against the paper's Funding/Acknowledgements section and CrossRef/OpenAlex.
4. Report CONFIRMED / PARTIALLY_CONFIRMED / REFUTED for each claim with your own exact numerical or visual proof.
```
