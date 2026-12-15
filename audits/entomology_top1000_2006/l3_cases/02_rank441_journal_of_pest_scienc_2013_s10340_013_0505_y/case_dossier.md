# Case 02: Field resistance of Spodoptera litura (Lepidoptera: Noctuidae) to organophosphates, pyrethroids, carbamates and four newer chemistry insecticides in Hunan, China

- **Audit Cohort:** Top 1,000 Entomology Papers Since 2006 (2006–2026)
- **Journal & Year:** *Journal of Pest Science* (2013)
- **Impact:** **219 citations** (Rank **#441** in cohort)
- **DOI:** [10.1007/s10340-013-0505-y](https://doi.org/10.1007/s10340-013-0505-y)
- **Journal Prestige (OpenAlex):** 2-Year Mean Citedness = `5.26` | `h-index` = `115`
- **Classification:** `Level 3 — Apparent Misconduct Indicator` *(forensic anomaly documented for independent verification; formal misconduct findings rest with journals/institutions)*

---

## 1. Plain-English Summary (No Jargon)

Adversarial forensic audit of blinded paper TOP20-080 confirms a definitive Level 3 misconduct indicator in Table 4 alongside two serious Level 2 computational/data-integrity defects in Tables 1–3 and one minor Level 1 reporting discrepancy. Recomputing all 45 pairwise Pearson correlations from the 140 field LC50 values in Tables 2–3 proves that 41 of 45 published Table 4 entries match the raw (untransformed) LC50 correlations to exact 3-decimal precision (maximum absolute difference 0.000494), contradicting the paper's repeated claim of using log-transformed LC50 values. Crucially, the remaining 4 cells show unmistakable post-hoc alteration: three genuinely significant positive correlations were suppressed by lowering only their leading digit while preserving their trailing two digits and replacing their p-values with 'ns'—Chlorfenapyr–Indoxacarb (0.567, p = 0.034 -> 0.267 ns), Thiodicarb–Chlorfenapyr (0.574, p = 0.032 -> 0.374 ns), and Methomyl–Thiodicarb (0.889, p = 0.00002 -> 0.289 ns)—while Methomyl–Abamectin (true raw r = -0.130, p = 0.658; true log10 r = +0.0095, p = 0.974) was fabricated into r = -0.373 with an impossible p = 0.034 (transplanting the exact p-value erased from Chlorfenapyr–Indoxacarb; at n = 14, r = -0.373 yields two-tailed p = 0.189, and p = 0.034 would require n = 33). These four edits render the published 10x10 correlation matrix mathematically impossible (non-positive-semidefinite, minimum eigenvalue -0.2259; still -0.0641 even if Methomyl–Thiodicarb is restored) and directly fabricate the paper's headline Abstract and Discussion cross-resistance claim. Independent table-wide auditing also uncovered two serious Level 2 errors not caught in prior triage: (1) Emamectin benzoate Yiyang Cotton Aug-12 in Table 3 is a 100% verbatim copy of Abamectin Yiyang Cotton Aug-12 (including RR = 22.5 computed from Abamectin's 0.28 baseline rather than Emamectin's 0.67), paired with wrong-denominator Abamectin RRs in Yueyang (10.55 / 0.67 = 15.7 instead of 37.7), manufacturing two false multi-year increasing-resistance trends in the Results text; and (2) 129 of 140 field bioassays (and 5 of 10 Lab-BJ baselines) report arithmetically symmetric or backward left-skewed 95% fiducial limits incompatible with the claimed POLO-Plus log-probit analysis (21 strictly violating Fieller's theorem bounds), alongside 8 of 10 Table 1 baseline probit equations failing to reproduce their reported LC50 values. Conversely, our skeptical check refuted a potential false positive on the low chi-square values in Tables 2–3 (mean 1.10 at df = 4), showing that 4 * chi-square closely follows chi-square(df = 4) (p = 0.524) and simply reflects POLO-Plus heterogeneity factors (chi-square/df) placed in the chi-square column.

---

## 2. Research Funding & Grants Supporting This Paper

| Funder / Agency | Grant / Award IDs | Verification Source(s) |
|---|---|---|
| National Natural Science Foundation of China | `NCET-10`, `201203038` | OpenAlex |
| Program for New Century Excellent Talents in University | `NCET-10` | OpenAlex |

**Grant IDs parsed directly from manuscript PDF:** `31071716`

**Verbatim Funding / Acknowledgements Excerpt from Manuscript:**
> Acknowledgments This research was financially supported by the Special Agricultural Research Projects for Public Welfare, China (201203038), the National Natural Science Foundation of China (31071716), and the Program for New Century Excellent Talents in University (NCET-10-0163).

---

## 3. Claim-by-Claim Forensic Evidence (Layman + Technical)

### Finding 1: Table 4 correlation matrix is mathematically impossible (negative eigenvalue = -0.226) due to targeted alteration of 4 cells—suppressing 3 true significant correlations by lowering their leading digits and fabricating a headline Methomyl–Abamectin significance with an impossible p = 0.034
- **Severity:** Level 3 (Apparent Misconduct Indicator)
- **Domain:** `statistics`
- **Exact Location in Paper:** `Table 4 (p. 607), Data analysis (p. 601), Abstract (p. 599), Results (p. 606), Discussion (p. 607)`
- **How We Checked It:** Independent Python (NumPy/SciPy) recomputation of all 45 pairwise Pearson correlations and exact two-tailed Student's t p-values (n = 14, df = 12) on raw LC50, log10(LC50), Spearman rank, RR, and n = 15 (including Lab-BJ) datasets; eigenvalue decomposition and single-cell perturbation sensitivity analysis of the published 10x10 Table 4 matrix.

**Plain-English Explanation of the Method:**  
To test whether insect populations resistant to one chemical pesticide are also resistant to another (called cross-resistance), researchers measure the lethal concentration needed to kill 50 percent of tested caterpillars (abbreviated LC50) for each pesticide across 14 different field populations. They then calculate a correlation score (Pearson correlation coefficient, abbreviated r, ranging from -1 to +1) for every possible pair of pesticides, plus a probability value (called a p-value) showing how likely that score is to occur by pure chance if no real link exists. Usually, a probability value below 0.05 is labeled statistically significant, while anything higher is labeled not significant (abbreviated ns). Because there are 10 pesticides, there are 45 pairs, forming a 10-by-10 grid of correlations. Just as the sides of a real triangle must obey geometry rules (for instance, two sides cannot sum to less than the third), a 10-by-10 grid of real correlations must obey a strict mathematical consistency test called positive semidefiniteness—when broken down into mathematical building blocks called eigenvalues, none of them can be negative. We typed all 140 lethal concentration numbers from the paper's Tables 2 and 3 into Python, recalculated all 45 correlation scores and probability values both on the raw numbers and on logarithm-transformed numbers (converting ratios into equal steps on a base-10 scale), and ran the geometric consistency test on the grid printed in Table 4.

**What the Paper Claimed:**  
The authors claimed in Methods (p. 601), Results (p. 606), Table 4 (p. 607), and Discussion (p. 607) that pairwise Pearson correlations of log LC50 values across the 14 field populations revealed no significant correlations between newer-chemistry insecticides and older conventional insecticides (nor among newer-chemistry insecticides) except for a statistically significant negative correlation between abamectin and methomyl (r = -0.373, p = 0.034), which they highlighted in the Abstract and Discussion as evidence of possible cross-resistance driving elevated abamectin resistance via shared detoxifying isoenzymes. They also stated in the Abstract and Results that a significant correlation existed between thiodicarb, methomyl, and deltamethrin (p < 0.01), while printing methomyl–thiodicarb as r = 0.289 (ns) in Table 4.

**Why the Numbers / Images Break:**  
First, 41 of the 45 correlation values in Table 4 match the raw (untransformed) LC50 values from Tables 2–3 to exact 3-decimal rounding (max |diff| = 0.000494), along with all three valid p-values (0.804 -> p = 0.00053 -> 0.001; 0.683 -> p = 0.00709 -> 0.007; 0.639 -> p = 0.01393 -> 0.014). Second, exactly 4 cells deviate from the raw LC50 matrix: three truly significant positive correlations were suppressed by reducing only their leading digit while keeping their last two digits identical and replacing their p-values with 'ns'—Chlorfenapyr–Indoxacarb (true r = 0.5672, p = 0.0344 -> reported 0.267 ns), Thiodicarb–Chlorfenapyr (true r = 0.5742, p = 0.0318 -> reported 0.374 ns), and Methomyl–Thiodicarb (true r = 0.8894, p = 0.00002 -> reported 0.289 ns)—while Methomyl–Abamectin (true raw r = -0.1301, p = 0.6577; true log10 r = +0.0095, p = 0.9744) was replaced with r = -0.373 and p = 0.034. Third, at n = 14 (12 degrees of freedom), the critical |r| for two-tailed p < 0.05 is 0.5324; r = -0.373 yields t = -1.3926 and two-tailed p = 0.1890 (one-tailed p = 0.0945), making p = 0.034 mathematically impossible (it would require n = 33 populations) and contradicting 9 larger correlations (r = 0.400 to 0.517) marked 'ns' in the same table. Fourth, the published 10x10 correlation matrix is non-positive-semidefinite with minimum eigenvalue -0.2259 (versus +0.0260 for the rounded true raw matrix); even restoring Methomyl–Thiodicarb to 0.889 leaves the matrix impossible (minimum eigenvalue -0.0641) because Methomyl–Abamectin = -0.373 alone produces a negative eigenvalue (-0.0777).

**What This Violation Implies:**  
The paper's headline cross-resistance conclusions in the Abstract, Results, and Discussion are completely fabricated and directly inverted relative to the paper's own data. Under the paper's claimed log-transformed LC50 analysis, there are actually 9 significant positive correlations—6 of them linking newer-chemistry insecticides to conventional insecticides—and zero correlation between methomyl and abamectin (r = +0.0095, p = 0.974). Even under the raw LC50 analysis actually run by the authors, abamectin–methomyl is completely non-significant (r = -0.130, p = 0.658), whereas chlorfenapyr–indoxacarb (r = 0.567, p = 0.034), thiodicarb–chlorfenapyr (r = 0.574, p = 0.032), and methomyl–thiodicarb (r = 0.889, p = 0.00002) were all genuinely significant before being suppressed. Moreover, the Discussion's biochemical interpretation is backwards: a negative correlation would imply negative cross-resistance (inverse susceptibility), not positive cross-resistance via shared isoenzymes.

**Honest Error vs. Apparent Misconduct:**  
Unmistakable Level 3 misconduct indicator (targeted post-hoc alteration of 4 specific cells in an otherwise verbatim statistical output table). While running the correlation analysis on raw untransformed LC50 values instead of the claimed log-transformed values could by itself be an honest methodological slip, the 4 discrepant cells cannot be explained by rounding, software bugs, missing data, or typographical errors: (1) 41 of 45 cells match raw LC50 correlations from Tables 2–3 to exact 3-decimal precision (maximum absolute difference 0.000494), proving the exact input dataset was identical; (2) out of 39 truly non-significant pairs, 38 are reproduced with zero typos and the sole altered pair is Methomyl–Abamectin (true r = -0.130, p = 0.658; log r = +0.0095, p = 0.974), turned into r = -0.373 with an impossible p = 0.034; (3) the 3 other altered pairs are all truly significant correlations (0.567, 0.574, 0.889) where only the leading digit was dropped to 2 or 3 (0.267, 0.374, 0.289) while the trailing two digits stayed identical and their p-values were manually overwritten with 'ns'; (4) the exact p-value stripped from Chlorfenapyr–Indoxacarb (0.0344, rounded to 0.034) reappears verbatim on Methomyl–Abamectin; (5) the resulting 10-by-10 matrix is mathematically impossible for any real dataset (minimum eigenvalue -0.2259, and still -0.0641 even if Methomyl–Thiodicarb is restored to 0.889); and (6) these exact edits create the paper's central Abstract and Discussion claim of unique abamectin–methomyl cross-resistance and absence of cross-resistance among newer insecticides.

**Verbatim Quote / Table Excerpt:**
> Methomyl 0.517ns -0.3730.034 0.282ns 0.400ns 0.304ns 0.289ns -0.357ns ... Deltamethrin 0.446ns -0.022ns 0.418ns 0.498ns 0.148ns 0.8040.001 0.236ns 0.6830.007 ... Table 4 Pairwise correlation coefficient comparison between log LC50 values of tested insecticides on field populations of Spodoptera litura ... The pairwise correlation coefficients of LC50 values indicated that the newer chemistry insecticides and old generation insecticides were not significant except abamectin, which was negatively significantly correlated with methomyl. ... suggest that resistance to abamectin might due to a possible cross-resistance mechanism to conventional insecticides.

### Finding 2: Verbatim cross-insecticide row duplication and wrong-denominator resistance ratios in Table 3 manufacture two false temporal resistance-increase claims in the Results text
- **Severity:** Level 2 (Serious Analytical Error)
- **Domain:** `data_integrity`
- **Exact Location in Paper:** `Table 3 (p. 605), Results (p. 602)`
- **How We Checked It:** Automated parsing of all 140 rows in Tables 2 and 3 in Python to recompute RR = LC50 / Lab-BJ LC50 against Table 1 baselines and detect exact duplicate rows and duplicate (slope, SE, chi-square) tuples across insecticides.

**Plain-English Explanation of the Method:**  
To measure how much pesticide resistance wild caterpillars have evolved, scientists divide the lethal concentration that kills 50 percent of wild caterpillars (the field LC50) by the lethal concentration that kills 50 percent of pampered laboratory caterpillars that have never been exposed to pesticides (the baseline LC50). That division gives a resistance ratio (abbreviated RR): for example, a ratio of 10 means wild insects tolerate 10 times more poison than laboratory insects. Each row in Table 3 is supposed to summarize an independent toxicity test of one pesticide on one insect population, including the tested dose range, the lethal concentration, its 95 percent uncertainty range (fiducial limits), the resistance ratio, the steepness of the dose-response curve (slope plus or minus its standard error, which measures estimation uncertainty), and a statistical fit score (chi-square). We checked every single row of Table 3 by recalculating each resistance ratio from the baseline table (Table 1) and scanning for identical rows or identical statistical values copied across different pesticides.

**What the Paper Claimed:**  
Table 3 presents independent bioassay results for 14 field populations across four newer-chemistry insecticides, and the Results text (p. 602) claims that emamectin benzoate resistance reached 22-fold and increased from 2010 to 2012 in Yiyang, and that abamectin resistance showed an increasing trend from 2010 to 2012 in Yueyang.

**Why the Numbers / Images Break:**  
All 9 numeric fields of Emamectin benzoate Yiyang Cotton Aug-12 (1.25–20; 6.29 (5.40–7.19); RR = 22.5; slope 1.35 ± 0.33; chi-square = 0.35; df = 4; n = 240) are 100% identical to Abamectin Yiyang Cotton Aug-12. Dividing 6.29 by Abamectin's Lab-BJ LC50 (0.28 mg/L) gives 22.46 (~22.5), whereas dividing by Emamectin's Lab-BJ LC50 (0.67 mg/L) gives 9.39—a 140% error proving the row was copied from Abamectin. Because Emamectin's Yiyang LC50 actually fell from 11.58 (RR = 17.3) in July-11 to 6.29 (true RR = 9.39) in Aug-12, the claim of increasing emamectin resistance in Yiyang from 2010 to 2012 and the reported 22-fold maximum RR are both false. Furthermore, the exact same probit fit triplet (1.35 ± 0.33, chi-square = 0.35) appears a third time in Indoxacarb Changsha Cotton Oct-12. Separately, for Abamectin in Yueyang, the Sep-10 LC50 of 10.55 mg/L divided by Abamectin's baseline (0.28) yields RR = 37.7, yet Table 3 reports RR = 15.7 (which equals 10.55 / 0.67, accidentally using Emamectin's baseline), and Aug-11 LC50 of 4.41 mg/L yields RR = 15.8 rather than the reported 19.4; thus true Yueyang Abamectin resistance was V-shaped (37.7 -> 15.8 -> 34.6), refuting the Results text claim of an increasing trend (15.7 -> 19.4 -> 34.6).

**What This Violation Implies:**  
The actual bioassay data for Emamectin benzoate on Yiyang Cotton Aug-12 are missing from the paper (overwritten by Abamectin's row), the reported peak resistance ratio for emamectin (22-fold) is completely spurious (true peak in Table 3 is 17.3-fold), two of the paper's reported multi-year increasing-resistance trends (Emamectin in Yiyang and Abamectin in Yueyang) are artifacts of duplicated and miscomputed resistance ratios, and the duplicated LC50 value (6.29) contaminated the Emamectin correlations in Table 4.

**Honest Error vs. Apparent Misconduct:**  
Level 2 Serious Honest Error (severe spreadsheet copy-paste and wrong-baseline formula reference errors during table assembly). Because Abamectin is placed immediately below Emamectin benzoate in Table 3, pasting an entire Abamectin row (Yiyang Cotton Aug-12) into the matching Emamectin slot and referencing Emamectin's baseline lethal concentration (0.67 mg/L) in an Abamectin row (Yueyang Sep-10: 10.55 / 0.67 = 15.7) is a plausible, non-malicious spreadsheet mistake. However, it is a serious empirical defect because it erased an entire field bioassay, corrupted the input to Table 4, and caused the authors to publish two demonstrably false temporal trends in the Results text.

**Verbatim Quote / Table Excerpt:**
> Emamectin benzoate ... Yiyang ... Cotton Aug-12 1.25–20 6.29 (5.40–7.19) 22.5 1.35 ± 0.33 0.35 4 240 ... Abamectin ... Yiyang ... Cotton Aug-12 1.25–20 6.29 (5.40–7.19) 22.5 1.35 ± 0.33 0.35 4 240 ... Indoxacarb Changsha ... Cotton Oct-12 0.25–4 1.01 (0.72–1.30) 12.6 1.35 ± 0.33 0.35 4 240 ... Abamectin ... Yueyang Lotus Sep-10 1.875–30 10.55 (7.92–13.17) 15.7 ... Cotton Aug-11 1.25–20 4.41 (3.29–5.52) 19.4 ... Emamectin benzoate is a synthetic analog of abamectin and the RR ranged from 1- to 22-fold ... The resistance to emamectin from Changsha, Yiyang, and Chenzhou populations showed increasing levels of resistance from 2010 to 2012. ... Populations collected from four locations, Changsha, Yueyang, Yiyang, and Chenzhou showed increasing trends in resistance levels

### Finding 3: 129 of 140 field bioassays (and 5 of 10 laboratory bioassays) report arithmetically symmetric or backward left-skewed 95% fiducial limits impossible under the claimed POLO-Plus log-probit analysis, compounded by 8 of 10 Table 1 regression equations failing to match their reported LC50 values
- **Severity:** Level 2 (Serious Analytical Error)
- **Domain:** `statistics`
- **Exact Location in Paper:** `Table 1 (p. 602), Table 2 (pp. 603–604), Table 3 (pp. 605–606), Data analysis (p. 601)`
- **How We Checked It:** Python geometric vs arithmetic symmetry audit of all 140 field bioassays (Tables 2–3) and 10 laboratory bioassays (Table 1), exact Fieller's theorem log-shift inversion against reported dose ranges and slope standard errors, linear-Fieller correlation check, and algebraic solution of 10^((5-a)/b) (and alternative log bases e and 2) for all 10 Table 1 probit equations.

**Plain-English Explanation of the Method:**  
When scientists estimate the lethal pesticide concentration that kills 50 percent of caterpillars (the LC50), they use a specialized statistical method called probit analysis on the logarithm (base-10 scale) of the chemical doses, using a standard program called POLO-Plus. Because doses are analyzed on a multiplying scale (for example, doubling from 10 to 20 to 40) and then converted back to normal units, the 95 percent uncertainty range around the lethal concentration—called 95 percent fiducial limits—is inherently lopsided toward higher numbers: the distance from the middle estimate up to the upper limit must be noticeably larger than the distance down to the lower limit (for example, if the lower limit is half the estimate, the upper limit should be roughly double the estimate, not an equal number of units above and below). In addition, the straight-line dose-response equation reported for each laboratory baseline pesticide in Table 1 (written as Y = a + bX, where a probit score Y of 5 corresponds to 50 percent mortality) must mathematically solve back to that pesticide's reported lethal concentration. We checked every single uncertainty range across all 140 field tests and 10 laboratory tests in Python to see whether they obeyed log-scale probit mathematics, and solved every Table 1 equation for its implied lethal concentration.

**What the Paper Claimed:**  
Methods (p. 601) state that all LC50 values and 95% fiducial limits were computed via probit analysis in POLO-Plus (LeOra 2003), and that statistical significance between LC50 values was judged strictly by non-overlap of their 95% fiducial limits. Table 1 presents baseline toxic regression equations alongside LC50 and 95% FLs for all 10 insecticides.

**Why the Numbers / Images Break:**  
Across the 140 field bioassays in Tables 2–3, only 11 rows (all collected in 2012, across Methomyl, Deltamethrin, Bifenthrin, and Chlorfenapyr) display log-symmetric intervals (e.g., 562.91 (304.55–1040.43), where LC50/lower = 1.8483 and upper/LC50 = 1.8483). The remaining 129 rows (92.1%) are arithmetically symmetric or left-skewed: 72 have |lower + upper - 2*LC50| <= 0.01 (31 exact to 0.00, e.g., 2725.87 (1214.17–4237.57), exactly ±1511.70), 57 are physically backward left-skewed (upper - LC50 < LC50 - lower, e.g., 786.21 (317.26–1254.25), where LC50/lower = 2.478 vs upper/LC50 = 1.595), and 13 have exact integer midpoint offsets to the hundredths place (including 8 rows off by ±2.00). Under POLO-Plus log10-probit Fieller's theorem, inverting the observed negative log-midpoint shift using each row's reported slope and SE proves that at least 21 rows would require a weighted mean log-dose strictly exceeding the maximum concentration tested (e.g., Thiodicarb Yueyang Aug-11, range 125–2000 mg/L, requires mean dose 10,856 mg/L), which is mathematically impossible; a linear-dose Fieller model is likewise refuted (correlation between observed midpoint shift and linear-Fieller prediction r = -0.022, p = 0.807, and slopes 0.67–3.43 are log-dose slopes). In Table 1, 5 of 10 baselines have exact arithmetic FL symmetry while 3 (Methomyl, Deltamethrin, Bifenthrin) are log-symmetric, and solving Y = a + bX at Y = 5 fails to match reported LC50s in 8 of 10 rows under log10, natural log, log2, or any uniform unit conversion (e.g., Indoxacarb implies 3.76 mg/L vs reported 0.08 mg/L, a 47-fold discrepancy; Chlorfenapyr implies 7.69 vs 0.54; Bifenthrin 5.18 vs 0.51; Methomyl 5.55 vs 1.28; Thiodicarb 3.30 vs 6.42; Profenofos 2.66 vs 3.75).

**What This Violation Implies:**  
The reported 95% fiducial limits in 92% of field bioassays and 50% of laboratory baselines could not have been produced by POLO-Plus log-probit analysis as described, and systematically truncate upper confidence bounds (often by hundreds to nearly two thousand mg/L). Because every pairwise LC50 significance comparison in the paper relies solely on whether these 95% fiducial limits overlap, those statistical comparisons are systematically unreliable. Additionally, 8 of the 10 baseline probit equations in Table 1 cannot reproduce the reported Lab-BJ LC50 values used to compute all 140 resistance ratios in the paper.

**Honest Error vs. Apparent Misconduct:**  
Level 2 Serious Methodological/Computational Error (undisclosed mixed-software or erroneous linear-approximation workflow rather than confirmed misconduct). Although 21 rows strictly violate Fieller's theorem bounds on log-dose probit analysis and 13 rows show exact integer midpoint offsets (including 8 rows off by ±2.00 to the hundredths place), we cannot rule out an undocumented, error-prone calculation pipeline (such as applying an arithmetic delta-method formula or manual interval calculation to most 2010–2012 rows while using a log-symmetric formula on 11 rows in 2012 and 3 rows in Table 1, alongside inconsistent dose coding in Table 1). Notably, multiplying the reported chi-square values by df = 4 matches the theoretical chi-square(4) distribution (p = 0.524), consistent with genuine underlying bioassay heterogeneity factors rather than wholly invented dose-response tables. Still, this is a serious Level 2 defect because the paper's sole stated statistical test for comparing LC50 values relies entirely on whether these 95% fiducial limits overlap.

**Verbatim Quote / Table Excerpt:**
> Data obtained were corrected for control mortality using Abbott's formula (1925) where necessary, and were analyzed by probit analysis through POLO-Plus (LeOra 2003) to estimate LC50 values and their 95 % fiducial limits (FLs). ... LC50 values were considered significantly different when they did not overlap with each other at their respective 95 % fiducial values ... Table 1: Indoxacarb Y = 2.814 + 3.798X 0.08 (0.05–0.11) ... Table 2: Thiodicarb Yiyang Cotton Aug-12 625–10000 2725.87 (1214.17–4237.57) ... Methomyl Changsha Cotton Oct-12 200–3200 786.21 (317.26–1254.25) ... Deltamethrin Changsha Cotton Oct-12 37.5–2200 562.91 (304.55–1040.43)

### Finding 4: Minor reporting discrepancy between Methods bioassay design (240 treated larvae before controls) and Table 2–3 footnotes stating n = 240 'including controls'
- **Severity:** Note
- **Domain:** `methodology`
- **Exact Location in Paper:** `Bioassays (p. 601), Table 2 footnote (p. 604), Table 3 footnote (p. 606)`
- **How We Checked It:** Direct cross-check of Methods sample-size specification against reported n = 240 and df = 4 (139 rows) and df = 3 (1 row, Thiodicarb Yueyang Sep-10) in Tables 2 and 3.

**Plain-English Explanation of the Method:**  
In toxicity tests, scientists expose groups of caterpillars to several different concentrations of pesticide plus an untreated control group (water only) to check natural death rates. The methods section says each test used at least six pesticide concentrations with 40 caterpillars each, which already equals 240 treated caterpillars before counting the untreated control group. However, the footnotes under Tables 2 and 3 report a total sample size of 240 for every single test while defining that number as including the controls. This indicates a minor labeling slip in the table footnote rather than a serious flaw in the experiment.

**What the Paper Claimed:**  
Methods state that at least six concentrations of 40 larvae each (240 treated larvae) plus controls were used, while Table 2 and Table 3 footnotes define n = 240 as the total number of larvae used including controls.

**Why the Numbers / Images Break:**  
Six treated concentrations at 40 larvae per concentration equal 240 treated larvae (matching df = 6 - 2 = 4 in 139 of 140 rows), leaving no room within n = 240 for control larvae unless only 5 concentrations (df = 3) were tested. Conversely, the single row with df = 3 (Thiodicarb Yueyang Lotus Sep-10) still prints n = 240.

**What This Violation Implies:**  
Minor ambiguity in whether control larvae (presumably an additional 40 insects) were excluded from the reported n = 240 count, and why the lone df = 3 bioassay (5 concentrations, Table 2 line 371) still lists n = 240; no material effect on study conclusions.

**Honest Error vs. Apparent Misconduct:**  
Level 1 Minor Hygiene / Boilerplate Reporting Error. The wording 'n number of larvae used in bioassay, including controls' is standard phrasing widely copied across insecticide bioassay papers (including several cited in the References), while the table entries consistently report the 6 treated concentrations x 40 larvae = 240 treated larvae (consistent with df = 4 = 6 - 2 concentrations). This is a minor documentation slip, not evidence of omitted controls or fabricated sample sizes.

**Verbatim Quote / Table Excerpt:**
> At least six concentrations and four replications (10 larvae per replication) were used to estimate each concentration mortality line thus total numbers of tested larvae per concentration were 40. ... n number of larvae used in bioassay, including controls

---

## 5. Independent Third-Party Verification (For Human Reviewers & AI Agents)

All structured metadata, verbatim quotes, exact table/figure coordinates, and grant records for this case are packaged in [`evidence.json`](evidence.json).

### One-Command Deterministic Reproduction
```bash
uv run audits/entomology_top1000_2006/l3_cases/02_rank441_journal_of_pest_scienc_2013_s10340_013_0505_y/verify.py
```

### Prompt for Independent Third-Party AI Agent Review
```text
Independently audit our forensic claims for DOI 10.1007/s10340-013-0505-y ("Field resistance of Spodoptera litura (Lepidoptera: Noctuidae) to organophosphates, pyrethroids, carbamates and four newer chemistry insecticides in Hunan, China", Journal of Pest Science, 2013).
1. Read `evidence.json` in this folder and download the original open-access PDF and supplementary files from the publisher/PMC.
2. Check each `confirmed_forensic_findings` entry by verifying the exact `verbatim_quote` at `location` and recomputing every statistic, matrix eigenvalue, sample size, Excel formula, or image crop independently in Python.
3. Verify all listed grants in `funding_and_grants` against the paper's Funding/Acknowledgements section and CrossRef/OpenAlex.
4. Report CONFIRMED / PARTIALLY_CONFIRMED / REFUTED for each claim with your own exact numerical or visual proof.
```
