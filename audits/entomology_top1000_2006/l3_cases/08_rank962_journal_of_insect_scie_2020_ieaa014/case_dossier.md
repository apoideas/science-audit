# Case 08: Effect of Diet on the Growth Performance, Feed Conversion, and Nutrient Content of the House Cricket

- **Audit Cohort:** Top 1,000 Entomology Papers Since 2006 (2006–2026)
- **Journal & Year:** *Journal of Insect Science* (2020)
- **Impact:** **138 citations** (Rank **#962** in cohort)
- **DOI:** [10.1093/jisesa/ieaa014](https://doi.org/10.1093/jisesa/ieaa014)
- **Journal Prestige (OpenAlex):** 2-Year Mean Citedness = `2.93` | `h-index` = `89`
- **Classification:** `Level 3 — Apparent Misconduct Indicator` *(forensic anomaly documented for independent verification; formal misconduct findings rest with journals/institutions)*

---

## 1. Plain-English Summary (No Jargon)

Forensic adjudication confirms a strong Level 3 misconduct indicator in the paper's nutritional tables (Tables 1, 3, 4, and 5), sharply distinguished from several Level 2 honest calculation/statistical errors and one refuted Tier 1 pseudoreplication false alarm. Specifically, while all four in-house growth outcomes in Table 2 match their reported Analysis of Variance F-statistics cleanly, 13 of 20 outsourced nutritional variables—including 100% (9/9) of all B-vitamins and minerals in Tables 4 and 5—exhibit 6× to 1,103× mismatches between reported F-statistics and printed summary tables, accompanied by a mathematically impossible non-negative concentration (Vitamin B12 in PB = 0.01 ± 0.17 mg/100 g for n = 3, requiring a negative replicate), Tukey post-hoc letters that contradict the printed standard deviations yet match the F-implied standard deviations, and scale-invariant F-implied standard deviations (~0.007–0.032) requiring physically impossible 0.0017%–0.0019% ICP-OES mineral precision across five orders of magnitude. Ten candidate honest-error models (unit scaling, standard error confusion, confidence intervals, ranges, variances, double square roots, percentage coefficients of variation, dropped decimal zeros, log/square-root transformations, wet-to-dry conversion, and Welch's ANOVA) were systematically tested and mathematically disproved. Separately, the paper contains two Level 2 serious honest errors—a conservation-of-mass error in Table 1 where PPFP's dry-matter nutrients were calculated by naively averaging wet weights (misstating its protein as 17.5% instead of 21.2%), and triplicate pseudoreplication in Pearson correlations that turns non-significant sodium (p = 0.058) and potassium (p = 0.052) correlations into P = 0.001—plus numerous minor text-table and superscript errors. Tier 1's concern about pseudoreplication in the growth/FCR trials is refuted by the full text's documentation of three independent seasonal replicates (2018–2019) and exact reconstruction of Table 2's F4,10 statistics.

---

## 2. Research Funding & Grants Supporting This Paper

| Funder / Agency | Grant / Award IDs | Verification Source(s) |
|---|---|---|
| Deutscher Akademischer Austauschdienst | *(Award ID not indexed in API)* | OpenAlex |
| Kasetsart University | *(Award ID not indexed in API)* | OpenAlex |
| Universität Hohenheim | *(Award ID not indexed in API)* | OpenAlex |

**Verbatim Funding / Acknowledgements Excerpt from Manuscript:**
> Acknowledgments This publication is an output of a scholarship from the Food Security Centre, University of Hohenheim, which is part of a DAAD programme exceed, with support from DAAD, and German Federal Ministry for Economic Cooper￾ation, and Development in cooperation, with Kasetsart University, Thailand. We wish to thank Dr. Attawit Kovitvadhi for the helpful comments and sug￾gestions.

---

## 3. Claim-by-Claim Forensic Evidence (Layman + Technical)

### Finding 1: Mathematically impossible standard deviation (0.01 ± 0.17), 6×–1,103× ANOVA F-statistic mismatches across 13 of 20 nutritional variables (100% of vitamins and minerals), contradictory post-hoc letters, and physically impossible 0.0017% chemical assay variation
- **Severity:** Level 3 (Apparent Misconduct Indicator)
- **Domain:** `statistics_and_math`
- **Exact Location in Paper:** `Results (Pages 3–5) and Tables 1, 3, 4, and 5 (Pages 4, 6, 7)`
- **How We Checked It:** Full Python mathematical reconstruction of one-way Analysis of Variance F-statistics, exact rounding-interval bounds, F-implied pooled standard deviations, non-negativity standard deviation bounds for n = 3, Tukey's Honestly Significant Difference thresholds, Welch's Analysis of Variance, and stress-testing of 10 candidate benign error models (standard error confusion, 95% confidence interval, range, variance, double square root, percentage coefficient of variation, 10× decimal-shift typo, log and square-root transformations, and wet-to-dry weight conversion) across all 24 reported F-statistics in Tables 1–5.

**Plain-English Explanation of the Method:**  
When scientists compare averages across several diet groups, they often run a one-way Analysis of Variance (often abbreviated ANOVA). Think of the F-statistic produced by this test as a signal-to-noise ratio: the 'signal' on top measures how spread out the diet averages are from one another, and the 'noise' on the bottom measures how much the individual replicate measurements bounce around within each diet (captured by the squared standard deviation, which measures typical scatter around a group average). Because every diet average and every group standard deviation is printed in the paper's tables—and each diet had three replicates—anyone can plug those printed numbers into the exact textbook formula to check whether the printed F-statistic could actually have come from the same data. A second, even simpler mathematical rule applies to concentrations like vitamins: you cannot have a negative amount of a vitamin in a cricket. If three non-negative measurements average 0.01, the most spread out they can possibly be is two zeros and one 0.03 (0, 0, and 0.03), which has a sample standard deviation of 0.0173—never 0.17. Finally, when deciding which specific pairs of diets differ reliably (Tukey's Honestly Significant Difference post-hoc test, shown by superscript letters a, b, c, d, e), the gap between two diet averages must clear a minimum hurdle proportional to the group standard deviation; if the gap is much smaller than the hurdle, those two diets cannot legitimately receive different letters. In real chemical testing using Inductively Coupled Plasma Optical Emission Spectrometry (ICP-OES, the instrument cited for minerals), repeated measurements of the same biological powder normally vary by about 0.5% to 5% of the measured amount (relative standard deviation, or coefficient of variation), meaning a potassium level near 1,200 milligrams per 100 grams should scatter by several milligrams, never by 0.02 milligrams (0.0017%).

**What the Paper Claimed:**  
The authors stated that frozen crickets and experimental diets were analyzed in triplicate at a certified laboratory (Thai Central Lab) and reported mean ± standard deviation values across five or seven diets in Tables 1, 3, 4, and 5 alongside exact one-way Analysis of Variance F-statistics and Tukey post-hoc significance letters computed in SPSS version 17.

**Why the Numbers / Images Break:**  
Four independent mathematical failures converge on the same nutritional tables: (1) Mathematically impossible cell: Table 4 reports Vitamin B12 in the PB diet as 0.01 ± 0.17 mg/100 g (n = 3). For three non-negative measurements averaging 0.01, the maximum possible sample standard deviation is 0.0173 (or 0.0260 under worst-case rounding, 6.35× smaller than the minimum rounded printed value of 0.165); obtaining 0.01 ± 0.17 requires at least one replicate below −0.088 mg/100 g. (2) Massive 6×–1,103× F-statistic mismatches across 13 of 20 nutritional variables: while all 4 growth variables in Table 2 match within rounding bounds, Table 1 Crude Protein is 26.4× above reconstructed F (7,679,216.54 vs 290,968.42; max rounding bound 576,400); Table 3 fails on Protein (6.4×; note a single-digit typo 0.11→0.01 in PPDP alone could fix Protein, but nothing else), Carbohydrate (40.9×: 57,706.66 vs 1,410.51), and Ash (1,103×: 5,031,932.58 vs 4,561.76, also reporting impossible denominator degrees of freedom 5 instead of 10); Table 4 fails on 3/3 vitamins—B2 (77× with zero for not-detected, or 657× across 4 detected groups), B3 (360×: 18,483.44 vs 51.39), and B12 (493×: 530,118 vs 1,074.23); and Table 5 fails on 6/6 minerals—Sodium (380×), Calcium (423×), Iron (208×), Phosphorus (31×), Potassium (63×), and Zinc (41×). (3) Contradictory Tukey post-hoc letters: across Table 3 (Carbohydrate), Table 4 (B2, B3, B12), and Table 5 (Iron, Zinc), pairs differing by 0.05–0.50 receive distinct significance letters even though those gaps are far smaller than Tukey's Honestly Significant Difference (and even an uncorrected t-test) computed from the printed standard deviations—for example, Vitamin B12 PPF (0.31 ± 0.14 c) vs PPFP (0.26 ± 0.07 d) differs by 0.05 against a printed Tukey threshold of 0.408—yet every single pair becomes significant under the tiny F-implied standard deviations (B12 implied Tukey threshold 0.0184). (4) Physically impossible precision: the F-implied pooled standard deviations for Phosphorus (0.0195 on 1,038.9 mg/100 g) and Potassium (0.0205 on 1,211.1 mg/100 g) require triplicate measurements to agree to 0.0017%–0.0019% relative standard deviation—300× to 1,000× tighter than ICP-OES instrumental capability.

**What This Violation Implies:**  
The statistical results for the paper's core nutritional composition claims (diet protein, cricket proximate composition, B-vitamins, and all six minerals) are completely irreconcilable with the published summary tables. The dual scale-invariance signature—F-implied pooled standard deviations flat around 0.007–0.032 across five orders of magnitude (0.01 to 1,211.1 milligrams per 100 grams, yielding 0.0017% variation on ICP-OES potassium and F-values up to 317,530,254), paired with printed Table 4–5 standard deviations flat around 0.11–0.19 (65.9% of all 44 entries)—strongly indicates that single laboratory numbers (n = 1) were likely padded with tiny synthetic perturbations (~±0.01–0.03) to force SPSS to compute Analysis of Variance and assign distinct significance letters to every diet, after which larger-looking standard deviations were manually typed or substituted into the published tables without checking mathematical feasibility (producing 0.01 ± 0.17).

**Honest Error vs. Apparent Misconduct:**  
Strong Level 3 misconduct indicator (synthetic micro-perturbed triplicates entered into statistical software combined with manually substituted or fabricated standard deviations in the published tables). Every plausible honest error was explicitly tested and mathematically disproved: (1) unit conversions or linear rescaling leave an Analysis of Variance F-statistic completely unchanged; (2) confusing standard error with standard deviation pushes reconstructed F-values 3× lower (the wrong direction); (3) printing 95% confidence intervals or data ranges instead of standard deviations can increase F by at most 6.17× or 4.0×, far short of the 31×–1,103× gaps; (4) printing variance instead of standard deviation makes values smaller than the standard deviation whenever standard deviation is below 1 (the wrong direction); (5) taking a double square root, printing percentage coefficient of variation, running log or square-root transformations, converting wet weight to dry weight, or running Welch's Analysis of Variance all fail across every affected variable by 14×–5,270×; and (6) dropping a leading decimal zero (dividing printed standard deviations by 10) still leaves 10 out of 10 variables in Tables 3–5 outside rounding bounds in BOTH directions (5 too high, 5 too low) AND still implies an instrumentally impossible 0.0017%–0.0019% variation for mineral spectroscopy. By contrast, all 4 in-house growth outcomes in Table 2 match their reported F-statistics cleanly, isolating the anomaly exclusively to the outsourced nutritional tables.

**Verbatim Quote / Table Excerpt:**
> PB <0.020 ± 0.0a 5.9 ± 0.16a 1.1 ± 0.12d – 0.01 ± 0.17e – ... crude ash (F4,5 = 5031932.58, P < 0.001), and carbohydrate (F4,10 = 57706.66, P < 0.001) contents in crickets (Table 3). ... Those fed on PPDP had the highest amount of B12 (F4,10 = 530118, P < 0.001) ... the highest amount of sodium (F4,10 = 32888966.92, P < 0.001), calcium (F4,10 = 11049659.12, P < 0.001), phosphorus (F4,10 = 258370288.97, P < 0.001), and potassium (F4,10 = 317530254.22, P <0.001) were observed in fed crickets on PPF, the lowest in those fed on BF. However, crickets fed on BF had the highest amount of iron (F4,10 = 61424.53, P < 0.001) compared to PPF, whereas those fed on PPDP had the highest amount of zinc (F4,10 = 45128.15, P < 0.001), the lowest in PPFP (Table 5).

### Finding 2: Formulated diet composition (PPFP) in Table 1 violates conservation of mass by 3.7 percentage points of protein because dry-matter percentages were naively averaged using wet weights, contradicting the claim of certified lab analysis; PB dry matter (98.9%) also exceeds both parent feeds
- **Severity:** Level 2 (Serious Analytical Error)
- **Domain:** `methodology`
- **Exact Location in Paper:** `Materials and Methods (Pages 2–3) and Table 1 (Page 4)`
- **How We Checked It:** Python conservation-of-mass verification comparing dry-matter-weighted blend compositions against naive as-fed-weight averages (250/350 and 100/350; 50/50) for PB, PPFP, and PPDP in Table 1.

**Plain-English Explanation of the Method:**  
Dry matter (DM) is the solid portion of a food left over after all water is removed. Commercial cricket feed is mostly dry (91.3% dry matter, only 8.7% water), whereas fresh pumpkin pulp is mostly water (11.3% dry matter, 88.7% water). When you combine 250 grams of dry cricket feed with 100 grams of watery fresh pumpkin pulp, almost all of the actual dry food solids come from the cricket feed: 250 × 0.913 = 228.25 grams of dry cricket feed versus only 100 × 0.113 = 11.3 grams of dry pumpkin solids. That means dry cricket feed makes up 95.3% of the dry mixture and pumpkin makes up only 4.7%. Therefore, by basic conservation of mass, the dry-matter protein percentage of the physical mixture MUST be 95.3% of the cricket feed's protein (21.9%) plus 4.7% of the pumpkin's protein (6.3%), which equals 21.16%—not 17.5%. You only get 17.5% if you mistakenly treat wet pumpkin grams as if they were dry grams and compute (250/350) × 21.9% + (100/350) × 6.3% = 17.44% on a calculator. Similarly, mixing two feeds that are 91.3% dry and 88.7% dry in equal halves must yield a 90.0% dry mixture; it cannot suddenly become 98.9% dry.

**What the Paper Claimed:**  
The authors stated that the experimental diets were sent to Thai Central Lab for triplicate proximate analysis and labeled the PPFP diet (250 g Pure Pride feed + 100 g fresh pumpkin pulp) as an '18% protein diet' containing 17.5% crude protein and 69.1% carbohydrate on a dry matter basis, and PB (50% PPF + 50% BF) as containing 98.9% dry matter.

**Why the Numbers / Images Break:**  
Every single one of the six values reported for PPFP in Table 1—Dry Matter 68.5%, Protein 17.5%, Fat 1.7%, Fiber 6.0%, Ash 5.7%, Carbohydrate 69.1%—matches the mathematically erroneous wet-weight average (250/350)×PPF + (100/350)×FP (68.44%, 17.44%, 1.66%, 6.04%, 5.67%, 69.11%) within 0.06 percentage points, while missing the true dry-matter-weighted physical composition (Protein 21.16%, Fat 1.44%, Carbohydrate 65.68%) by up to 3.7 percentage points. Meanwhile, PB (50% PPF at 91.3% DM + 50% BF at 88.7% DM) matches the 50/50 average on all five proximate nutrients within 0.1 percentage points yet reports an impossible Dry Matter of 98.9% (8.9 percentage points above the true 90.0% mixture average).

**What This Violation Implies:**  
The blended diets (PB, PPFP, PPDP) in Table 1 were almost certainly calculated arithmetically from the base ingredients rather than physically analyzed as mixtures—and the calculation for PPFP was performed incorrectly, misstating its offered dry-matter protein by 3.7 percentage points (17.5% reported vs 21.2% true) and its carbohydrate by 3.4 percentage points (69.1% vs 65.7%). Consequently, the paper's repeated framing of PPFP as an '18% protein diet' is physically incorrect, and the reported diet-protein-versus-FCR correlation uses a distorted protein value for PPFP. Additionally, reporting microwaved dry pumpkin powder (DP) as having more than double the dry-matter protein (13.6% vs 6.3%) and nearly double the dry-matter fat (4.1% vs 2.3%) of fresh pumpkin pulp (FP) while retaining identical ash (5.6%) defies dry-matter mass balance unless different pumpkin batches or different plant parts (e.g., seeds) were used.

**Honest Error vs. Apparent Misconduct:**  
Level 2 serious honest calculation and reporting error (Error ≠ Fraud). In animal nutrition studies, authors frequently analyze base ingredients and then compute blended-diet nutrient profiles in a spreadsheet rather than paying to assay every mixture. Forgetting to weight dry-matter percentages by each ingredient's dry-matter content when mixing a dry feed (91.3% dry matter) with a high-moisture vegetable (11.3% dry matter) is a classic, recognizable arithmetic mistake—and reporting PB dry matter as 98.9% instead of the exact 50/50 average of 90.0% is a plausible digit transposition typo (e.g., 89.9% → 98.9%). However, it directly contradicts the Methods claim that the formulated experimental diets were analyzed at Thai Central Lab and misclassifies the protein level of the PPFP diet throughout the paper.

**Verbatim Quote / Table Excerpt:**
> The frozen crickets, experimental diets, fresh pumpkin pulp, and dry pulp pumpkin powder were sent to a certified lab, Thai central lab, in Bangkok for nutritional composition analysis. All nutritional analyses were conducted in triplicates. ... PPF 91.3 ± 0.01a 21.9 ± 0.01a 1.4 ± 0.01g 5.9 ± 0.03e 5.7 ± 0.01c 65.0 ± 0.02f ... PB 98.9 ± 0.02b 18.9 ± 0.02c 3.4 ± 0.02c 5.6 ± 0.02f 6.7 ± 0.13b 65.3 ± 0.01g ... FP 11.3 ± 0.01g 6.3 ± 0.01g 2.3 ± 0.01d 6.4 ± 0.03b 5.6 ± 0.02c 79.4 ± 0.01a ... PPFP 68.5 ± 0.01f 17.5 ± 0.01d 1.7 ± 0.01f 6.0 ± 0.01d 5.7 ± 0.01c 69.1 ± 0.02c

### Finding 3: Triplicate pseudoreplication in Pearson's correlations turns non-significant diet-level protein–mineral relationships (true p = 0.058 and p = 0.052) into reported P = 0.001
- **Severity:** Level 2 (Serious Analytical Error)
- **Domain:** `statistics_and_math`
- **Exact Location in Paper:** `Results (Page 4) and Discussion (Page 8)`
- **How We Checked It:** Exact Python computation of Pearson's r, Student's t-statistics, and exact two-tailed p-values for both n = 5 diet means (df = 3) and n = 15 triplicates (df = 13) using the published values in Tables 1, 2, 3, and 5.

**Plain-English Explanation of the Method:**  
A Pearson correlation coefficient (written as r) measures how closely two quantities move together along a straight line, from −1 (perfect opposite lockstep) to +1 (perfect lockstep). To test whether a correlation could easily happen by random chance, statisticians calculate a p-value (the probability of seeing a correlation that strong if there were actually no real link), which depends critically on how many independent data points exist. Here, there are only five diets. With only five data points (leaving 3 degrees of freedom), even a seemingly large correlation of r = 0.87 can happen by chance more than 5% of the time (p > 0.05, not statistically significant). However, if you copy each diet's measurements three times into the spreadsheet—treating three laboratory sub-readings of the same diet as if they were three completely separate diets (a classic error called pseudoreplication)—the software thinks you have 15 independent diets instead of 5, artificially shrinking the p-value from a non-significant 0.058 down to a highly significant 0.00003 (reported as P = 0.001).

**What the Paper Claimed:**  
The authors claimed highly statistically significant (P = 0.001) positive correlations between cricket protein content and cricket sodium (r = 0.866), potassium (r = 0.874), and phosphorus (r = 0.913), as well as a strong negative correlation with fat (r = −0.987).

**Why the Numbers / Images Break:**  
Exact recalculation from the five diet means in Tables 3 and 5 reproduces every printed correlation coefficient to three decimal places (sodium r = +0.8663, potassium r = +0.8745, phosphorus r = +0.9127, fat r = −0.9869), as well as diet protein vs FCR (r = −0.6190). However, for n = 5 diets (df = 3), the exact two-tailed p-values are p = 0.266 for diet protein vs FCR (matching the reported P = 0.266!), but p = 0.0575 for sodium (non-significant), p = 0.0524 for potassium (non-significant), p = 0.0306 for phosphorus, and p = 0.0018 for fat—none of which equals P ≤ 0.001. Only by erroneously treating the n = 15 triplicates (df = 13) as independent observations do those p-values drop to p < 0.00003 (reported as P = 0.001).

**What This Violation Implies:**  
Two of the three reported protein–mineral correlations (sodium and potassium) do not actually reach the authors' own P < 0.05 threshold for statistical significance when analyzed at the proper diet level (n = 5), and phosphorus reaches only p = 0.031 rather than P = 0.001. Moreover, all four correlations are overwhelmingly driven by a single outlier diet (PPFP at 48.06% protein vs 70.38%–76.19% for the other four diets).

**Honest Error vs. Apparent Misconduct:**  
Level 2 serious honest statistical error (pseudoreplication). Entering triplicate measurements per diet (15 rows) instead of diet averages (5 rows) into SPSS's Bivariate Correlations dialog is a very common software-usage mistake rather than deliberate fraud, especially since the authors properly used n = 5 for their diet-protein-versus-FCR correlation (r = −0.618, P = 0.266). Nevertheless, it materially inflates statistical significance and creates two false-positive P = 0.001 claims for mineral correlations.

**Verbatim Quote / Table Excerpt:**
> The data obtained from Pearson’s correlation analysis also suggested that high protein content in crickets resulted in high sodium (r = 0.866, P = 0.001), potassium (r = 0.874, P = 0.001), phosphorus (r = 0.913, P = 0.001), and low fat (r = −0.987, P = 0.001) content.

### Finding 4: Multiple internal contradictions between Results/Discussion text and Tables 2 and 4, misordered/invalid Tukey superscripts in Tables 1–3, systematic percentage-base inversions, and duplicated sentences
- **Severity:** Note
- **Domain:** `editorial_hygiene`
- **Exact Location in Paper:** `Materials and Methods (Page 2), Results (Page 4), Tables 1–4 (Pages 4, 6, 7), Discussion (Pages 6, 8), Conclusion (Page 9)`
- **How We Checked It:** Line-by-line cross-checking of every prose claim, percentage comparison, and superscript letter ordering against Tables 1–5 in Python.

**Plain-English Explanation of the Method:**  
In scientific tables, superscript letters (a, b, c, d) rank diet averages from highest to lowest and indicate which differences are statistically reliable. When a larger number gets a worse rank letter than a smaller number, or when the prose summary names a different 'highest' or 'lowest' diet than the table itself, readers receive contradictory conclusions. Similarly, a 'percentage more than X' calculation divides the difference by X (the baseline); dividing instead by the larger number understates how much larger it is (for example, 43.9% fat vs 8.9% fat is 393% more fat, not 80% more).

**What the Paper Claimed:**  
The text states that PPFP was second-highest and tied for lowest in B2, PPFP was lowest in B12, PPDP was highest in both B3 and B12 (Conclusion), BF had the lowest feeding cost per kilogram live weight gain, and PPF crickets had '9% more mean body weight and length' than BF, while PPFP had '80% more' fat than PPF and PPF had '27% more' iron than beef and '64% more' than chicken.

**Why the Numbers / Images Break:**  
(1) Text-vs-table contradictions: In Table 4, B2 is second-highest in PPDP (5.6 b), not PPFP (4.2 c); B12 is lowest in PB (0.01 e), not PPFP (0.26 d); and B3 is highest in PPFP (3.01 a), not PPDP (2.07 b). In Table 2, feeding cost is lowest in PPF (20.06 d), not BF (21.58 c), and BF does not share a letter with PB (21.47 d). (2) Superscript ordering and Tukey HSD errors in Tables 1–3: Table 2 Body Length gives PPF (20.56) letter 'c' while the lower PB (19.89) gets 'b', and assigns distinct letters to gaps of 0.67–0.99 mm that fall below Tukey's HSD (1.09 mm); Table 2 Cost groups 20.06 and 21.47 (gap 1.41) under 'd' while separating 21.47 ('d') from 21.58 ('c', gap 0.11 vs Tukey HSD 1.51); Table 1 Carbohydrate assigns 65.0 'f' and 65.3 'g'; Table 3 Ash assigns 2.9 'c' and 4.4 'd'. (3) Consistent percentage-base inversion: dividing by the cricket value rather than the reference value yields 27% vs beef (true +37.5%), 64% vs chicken (true +175%), 80% more fat in PPFP vs PPF (true +393%), and 9% for length (+9.8% true) erroneously extended to body weight (+24.8% true). (4) Consecutive verbatim duplicated sentences occur on Page 2 (pumpkin supplementation) and Page 8 (r = −0.618, P = 0.266 correlation).

**What This Violation Implies:**  
Readers relying on the Results, Discussion, or Conclusion prose are given incorrect rankings of which diet minimizes cost or maximizes/minimizes specific B-vitamins, and Table 2's body length and cost post-hoc letters cannot be relied upon as printed.

**Honest Error vs. Apparent Misconduct:**  
Level 2 minor / editorial and copy-editing carelessness (Error ≠ Fraud). None of these individual errors suggests fabrication on its own, but their high frequency reflects poor quality control during manuscript preparation and peer review.

**Verbatim Quote / Table Excerpt:**
> Those fed on PB had the highest amount of B2 (F4,10 = 18719.54, P < 0.001), followed by fed crickets on PPFP, whereas those fed on BF and PPFP were the lowest. Those fed on PPDP had the highest amount of B12 (F4,10 = 530118, P < 0.001), the lowest in fed crickets on PPFP ... Cost of feeding per kg live weight gain on a low-protein diet (BF) was significantly lower compared to the other groups, except fed crickets on PB (Table 2).

---

## 5. Independent Third-Party Verification (For Human Reviewers & AI Agents)

All structured metadata, verbatim quotes, exact table/figure coordinates, and grant records for this case are packaged in [`evidence.json`](evidence.json).

### One-Command Deterministic Reproduction
```bash
uv run audits/entomology_top1000_2006/l3_cases/08_rank962_journal_of_insect_scie_2020_ieaa014/verify.py
```

### Prompt for Independent Third-Party AI Agent Review
```text
Independently audit our forensic claims for DOI 10.1093/jisesa/ieaa014 ("Effect of Diet on the Growth Performance, Feed Conversion, and Nutrient Content of the House Cricket", Journal of Insect Science, 2020).
1. Read `evidence.json` in this folder and download the original open-access PDF and supplementary files from the publisher/PMC.
2. Check each `confirmed_forensic_findings` entry by verifying the exact `verbatim_quote` at `location` and recomputing every statistic, matrix eigenvalue, sample size, Excel formula, or image crop independently in Python.
3. Verify all listed grants in `funding_and_grants` against the paper's Funding/Acknowledgements section and CrossRef/OpenAlex.
4. Report CONFIRMED / PARTIALLY_CONFIRMED / REFUTED for each claim with your own exact numerical or visual proof.
```
