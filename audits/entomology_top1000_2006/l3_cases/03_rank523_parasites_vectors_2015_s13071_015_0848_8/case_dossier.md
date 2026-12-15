# Case 03: Larvicidal activity and possible mode of action of four flavonoids and two fatty acids identified in Millettia pinnata seed toward three mosquito species

- **Audit Cohort:** Top 1,000 Entomology Papers Since 2006 (2006–2026)
- **Journal & Year:** *Parasites & Vectors* (2015)
- **Impact:** **204 citations** (Rank **#523** in cohort)
- **DOI:** [10.1186/s13071-015-0848-8](https://doi.org/10.1186/s13071-015-0848-8)
- **Journal Prestige (OpenAlex):** 2-Year Mean Citedness = `4.87` | `h-index` = `172`
- **Classification:** `Level 3 — Apparent Misconduct Indicator` *(forensic anomaly documented for independent verification; formal misconduct findings rest with journals/institutions)*

---

## 1. Plain-English Summary (No Jargon)

Adversarial forensic adjudication of TOP20-159 produces a striking reversal in mechanism alongside an upheld Level 3 misconduct triage (L3_misconduct, evidence level 3; is_top_spotlight = false). First, we completely REFUTE the Tier 0 v4 / Tier 1 primary trigger ('constant_cv_template', median SD/mean = 12.928%, relative MAD = 0.01688): inspecting the full text (pp. 4–11 had been trimmed from Tier 1's input) reveals that the flagged window consists of rearing temperature (27 ± 1°C) plus the first 7 probit regression 'Slope ± SE' entries in Table 3. By an exact mathematical theorem of probit Fisher information, SE(slope)/slope is strictly invariant to slope magnitude and naturally equals ~11.6%–13.5% under standardized 4–5 dose × 60-larvae bioassay designs (and varies naturally from 10.77% to 26.90% across all 39 probit rows in Tables 3–5). Second, however, full-text forensic auditing uncovered three independent, genuinely severe integrity failures: (1) Extreme, physically impossible binomial underdispersion across BOTH Table 6 (22 partial-mortality formulation assays, quantized to 20-larvae cups via SE = 1.7%, 2.9%, 3.3%, yet 0/22 cells exceed SE = 3.35% vs. 12.69 expected; exact p = 1.29 × 10⁻⁹, dispersion φ = 0.253) AND all 39 probit assays in Tables 3–5 (Σχ² = 139.86 on Σdf = 420, φ = 0.333, Z = −9.67, 26/39 assays with goodness-of-fit p ≥ 0.99); (2) Mathematically impossible one-way ANOVA F-statistics for Table 6 (reported F = 556.94, 795.42, and 1564.84 are 3.0×–9.5× larger than mathematically achievable from Table 6 under raw or arcsine-square-root scales, alongside omitted groups and an impossible equal-n Bonferroni grouping declaring 59% vs. 68% non-significant while 68% vs. 73% is significant); and (3) Verbatim copy-paste of oleic acid's 1H and 13C NMR peak lists into saturated palmitic acid (p. 7) with only the double-bond peaks deleted, retaining chemically impossible allylic signals (δ 2.03/2.05 ppm and δ 27.3 ppm), plus a Table 3 transcription error placing palmitic acid's LC50 (34.50 mg/L) outside its own 95% confidence interval (36.36–40.72 mg/L).

---

## 2. Research Funding & Grants Supporting This Paper

| Funder / Agency | Grant / Award IDs | Verification Source(s) |
|---|---|---|
| National Research Foundation | *(Award ID not indexed in API)* | OpenAlex |
| National Research Foundation of Korea | *(Award ID not indexed in API)* | OpenAlex |

**Verbatim Funding / Acknowledgements Excerpt from Manuscript:**
> Acknowledgments This work was supported by Brain Korea 21 PLUS through the National Research Foundation of Korea funded by the Ministry of Education of the Korean Government to Y.-J. Ahn. Author details 1 Research Institute of Agriculture and Life Sciences, Seoul National University, Seoul 151-921, Republic of Korea. 2 Department of Agricultural Biotechnology, Seoul National University, Seoul 151-921, Republic of Korea. 3 National Academy of Agricultural Science, Rural Development Administration, Wanju 565-851Jeollabuk-do, Republic of Korea. 4 Department of Zoology, Bharathiar University, Coimbatore 641046Tamil Nadu, India. Received: 4 March 2015 Accepted: 8 April 2015

---

## 3. Claim-by-Claim Forensic Evidence (Layman + Technical)

### Finding 1: Extreme, physically impossible lack of random variation (binomial underdispersion) across 61 mosquito mortality experiments in Tables 3–6
- **Severity:** Level 3 (Apparent Misconduct Indicator)
- **Domain:** `statistical_data_integrity`
- **Exact Location in Paper:** `Methods (p. 5), Tables 3–5 (pp. 8–9), and Table 6 (p. 11)`
- **How We Checked It:** Exact binomial probability enumeration and 100,000-trial Monte Carlo simulation for all 22 partial-mortality cells in Table 6 (n = 3 replicates × 20 larvae), exact discrete granularity check confirming N = 20 larvae per cup and SE (not SD), and exact chi-square survival-function inversion reconstructing integer degrees of freedom (df = 3k − 2) and pooled dispersion across all 39 probit bioassays in Tables 3–5.

**Plain-English Explanation of the Method:**  
Imagine flipping 20 fair coins three separate times and counting how many heads you get each time. Even when every coin has the exact same 50% chance of landing heads, random luck guarantees that your three counts will bounce around—you might get 8, 12, and 10 heads, not 10, 10, and 10 every time. Testing a mosquito larvicide works the exact same way: when researchers put 20 mosquito larvae into each of three identical cups at a dose that kills roughly half of them, each individual larva either lives or dies like a coin flip. Probability theory sets a hard, unbreakable mathematical floor on how much those three cups must bounce around from pure chance—at around 50% death, the typical spread across three cups (measured by a number called the Standard Error, which tracks how much replicate averages wobble around their true value) should average about 6.4 percentage points, and in more than half of all experiments it must exceed 3.4 percentage points. In real biology, tiny differences between cups only add even more wobble on top of that coin-flip floor; nothing in nature can remove coin-flip randomness. Yet in Table 6, across 22 separate experiments, not a single one ever wobbles by more than 3.3 percentage points—every single triplet of cups agrees to within roughly one single dead larva out of 20. The chance of 22 real experiments staying that uncannily quiet by luck is roughly 1 in 775 million. Independently, when the authors ran 39 dose-response tests in Tables 3–5 and checked how closely the raw cup counts matched a smooth mathematical death curve (using Pearson's chi-square goodness-of-fit test, where a probability value—or p-value—close to 1.0 means the data fit the curve suspiciously too closely with almost no natural noise), 26 out of 39 tests had a goodness-of-fit probability value of 0.99 or higher, when fewer than 1 out of 39 should occur by chance. Seeing the exact same 70–75% disappearance of coin-flip noise in two separate sets of experiments strongly points to numbers that were either invented by hand (humans consistently underestimate random scatter when making up data) or heavily cherry-picked by throwing out any cup that did not closely match the others.

**What the Paper Claimed:**  
In 39 compound toxicity bioassays (Tables 3–5) and 12 experimental liquid formulation bioassays across three mosquito species (Table 6), every treatment was tested in 3 independent replicates of 20 third-instar mosquito larvae per cup, with mortalities recorded at 24 hours and analyzed via probit regression and Analysis of Variance.

**Why the Numbers / Images Break:**  
In Table 6, 17 of 22 partial-mortality cells map to exact discrete 3-cup integer combinations of 20 larvae (SE = 1.7% [= 5/3] in 12 cells, 2.9% [= 5/√3] in 6 cells, 3.3% [= 10/3] in 2 cells; plus 2.4% in 2 cells), proving N = 20 larvae per replicate and proving the ± column is Standard Error (not Standard Deviation, whose minimum non-zero value for 20-larvae multiples of 5% is 2.9%). Yet 0 of 22 cells exceed SE = 3.35%, whereas exact Binomial(20, p) sampling expects 12.69 of 22 cells to exceed 3.35%. The exact probability that all 22 cells have SE ≤ 3.35% is p = 1.29 × 10⁻⁹ (p = 2.21 × 10⁻¹⁰ for 0 < SE ≤ 3.35%), and the pooled variance ratio is φ = 0.253 (sum of scaled variances = 11.12 on df = 44, p = 1.11 × 10⁻⁷; 0/100,000 Monte Carlo trials). Independently, in Tables 3–5, every (χ², p) pair matches SAS PROC PROBIT with exact unpooled df = 3k − 2 ∈ {7, 10, 13, 16} to ±0.001, yet Σχ² = 139.86 across Σdf = 420 (φ = 0.333, Z = −9.67, p ≪ 10⁻²⁰), with 26/39 bioassays showing p ≥ 0.99 (expected: 0.39) and 30/39 showing p ≥ 0.95.

**What This Violation Implies:**  
The reported replicate mortality data in Table 6 and the dose-response data underlying Tables 3–5 cannot have arisen from normal, unfiltered independent bioassays of 20 larvae per replicate. Both datasets exhibit an artificial 67%–75% reduction below the theoretical binomial variance floor, casting grave doubt on the authenticity and integrity of the experimental mortality counts across the study.

**Honest Error vs. Apparent Misconduct:**  
Strong Level 3 misconduct indicator (data fabrication, smoothing, or aggressive selective discarding of discordant replicates). Unlike a software entry bug—which could theoretically explain the tiny chi-square values in Tables 3–5 if averaged counts were duplicated across rows—Table 6 explicitly reports replicate-to-replicate Standard Errors that are mathematically quantized to 20-larvae cups (1.7%, 2.9%, 3.3%) yet still suppress natural binomial sampling variance by 75% across all 22 partial-mortality groups (exact probability 1.29 in a billion). No honest laboratory procedure, biological uniformity, or Abbott control correction (which only increases Standard Error) can reduce independent binomial variance to one-quarter of its mathematical floor across 61 independent experiments.

**Verbatim Quote / Table Excerpt:**
> All treatments were replicated three times using 20 larvae per replicate. ... MPS-ME-0.5 35 ± 2.9 e* 25 ± 2.9 f* 0 g* | MPS-ME-1 59 ± 2.4 d 40 ± 2.9 e 17 ± 1.7 f | MPS-ME-2.5 73 ± 1.7 c 67 ± 1.7 d 37 ± 3.3 e | MPS-ME-5 97 ± 1.7 b 85 ± 2.9 c 58 ± 1.7 d ... Karanjin (1)b 14.61 (12.11–17.81) 2.2 ± 0.30 1.41 0.999 | Linoleic acid 20.15 (17.13–24.44) 2.2 ± 0.29 1.17 0.999

### Finding 2: Mathematically impossible Analysis of Variance F-statistics (3× to 9.5× too large) and contradictory Bonferroni significance letters for Table 6
- **Severity:** Level 3 (Apparent Misconduct Indicator)
- **Domain:** `statistical_data_integrity`
- **Exact Location in Paper:** `Results (p. 10) and Table 6 (p. 11)`
- **How We Checked It:** Direct one-way ANOVA F-statistic reconstruction from Table 6 means and Standard Errors across raw percentages, arcsine-square-root transformed proportions (both exact reconstructed triples and delta-method bounds), arcsine, square-root, and log transformations, including worst-case favorable rounding (SE − 0.05) and full subset enumeration; direct comparison of pairwise raw and arcsine-square-root differences against equal-n Bonferroni minimum significant difference.

**Plain-English Explanation of the Method:**  
To test whether the 12 experimental liquid mosquito-killing mixtures actually differed from one another, the authors ran a standard statistical comparison called a one-way Analysis of Variance. You can think of an Analysis of Variance F-statistic as a simple signal-to-noise ratio: the top number measures how far apart the average death rates of the different mixtures are (the signal), and the bottom number measures how much the three replicate cups within each mixture wobble around their own average (the noise). Because Table 6 already prints the average and the replicate wobble (Standard Error) for every single mixture, and the text prints the exact number of mixtures and replicates included in the test (called the degrees of freedom), anyone can recompute this signal-to-noise ratio directly from Table 6. When we do that math—both on the raw death percentages and after applying the mathematical 'arcsine square-root' stretch that the authors say they used—the true F-statistics are 3 to 9.5 times smaller than what the paper reports (for example, the data in Table 6 yield an F-statistic of around 270 to 290 for Aedes albopictus, yet the text claims 1,564.84). To get F-statistics that huge, the three replicate cups would have to wobble by less than 1 percentage point on average—contradicting Table 6 itself, where every partial-mortality group wobbles by 1.7 to 3.3 percentage points. On top of that, the authors attached comparison letters ('a', 'b', 'c', 'd', 'e') to Table 6 using a strict equal-sample-size test called the Bonferroni multiple-comparison method, which applies one single fixed cutoff distance to decide whether any two averages are far enough apart to be meaningfully different. Yet for Culex pipiens pallens, the table declares that 59% and 68% (a gap of 9 percentage points) are NOT meaningfully different (both get the letter 'd'), while 68% and 73% (a much smaller gap of only 5 percentage points) ARE meaningfully different ('d' versus 'c'). That is mathematically impossible—a 9-point gap cannot be 'too small to count' at the same time a 5-point gap is 'big enough to count' under the exact same ruler.

**What the Paper Claimed:**  
One-way Analysis of Variance (after arcsine square-root transformation of percentage mortalities) and Bonferroni multiple-comparison tests on the Table 6 liquid formulations yielded F = 556.94 (df = 6, 14) for C. pipiens pallens, F = 795.42 (df = 8, 18) for A. aegypti, and F = 1564.84 (df = 8, 18) for A. albopictus, with Bonferroni grouping letters reported in Table 6.

**Why the Numbers / Images Break:**  
First, the reported degrees of freedom (6, 14; 8, 18; 8, 18) fix one-way ANOVAs of k = 7, 9, and 9 groups with n = 3 replicates each—omitting 4 to 6 of the 13 formulations in Table 6 (and for A. albopictus, failing to accommodate all 8 partial-mortality groups plus both 0% and 100%, which require at least 10 groups). Second, including all partial-mortality rows plus one zero-variance boundary group yields maximum possible F-statistics of 184.59 raw / 109.80 arcsine-sqrt for C. pipiens (vs. reported 556.94, 3.0×–5.1× higher), 129.44 raw / 83.98 arcsine-sqrt for A. aegypti (vs. reported 795.42, 6.1×–9.5× higher), and 270.46 raw / 290.11 arcsine-sqrt for A. albopictus (vs. reported 1564.84, 5.4×–5.8× higher). Even subtracting 0.05 from every SE (max rounding benefit) caps raw F at 188.06, 131.61, and 274.88, and even pooling all 13 rows (contradicting df) reaches only 313.37, 198.59, and 573.60. Third, in C. pipiens (Table 6), 59 ± 2.4% (d) vs. 68 ± 1.7% (d) differ by 9% (5.37° after arcsine-sqrt) yet are declared non-significant, whereas 68 ± 1.7% (d) vs. 73 ± 1.7% (c) differ by only 5% (3.14° after arcsine-sqrt) yet are declared significant—impossible under equal-n Bonferroni multiple comparisons.

**What This Violation Implies:**  
The reported ANOVA F-statistics, degrees of freedom, and Bonferroni significance groupings are mathematically irreconcilable with the data presented in Table 6, indicating that the reported test statistics were either computed on a completely different, unreported dataset or fabricated/altered independently of the table.

**Honest Error vs. Apparent Misconduct:**  
Level 3 misconduct indicator in combination with Finding 1 (at minimum an egregious, unverified statistical fabrication or severe dataset mismatch). No standard transformation (untransformed percentages, arcsine-square-root, arcsine, square-root, or logarithmic), linear rescaling (including Abbott's correction), or favorable rounding of the Table 6 values can produce F-statistics anywhere near 556.94, 795.42, or 1564.84 on the stated degrees of freedom (6, 14 and 8, 18). Moreover, the implied average within-group Standard Error (0.80%–1.09%) is even smaller than Table 6's already-underdispersed Standard Errors and is physically impossible for 3 cups of 20 larvae unless more than half of all partial-mortality treatments had zero variance (which contradicts Table 6). Together with the impossible equal-sample-size Bonferroni grouping (59% and 68% declared equal while 68% and 73% are declared different), the reported ANOVA outputs cannot have been generated from the data shown in Table 6.

**Verbatim Quote / Table Excerpt:**
> The control efficacy of 12 liquid formulations significantly differed toward C. pipiens pallens (F = 556.94; df = 6, 14; p < 0.0001), A. aegypti (F = 795.42; df = 8, 18; p < 0.0001), and A. albopictus (F = 1564.84; df = 8, 18; p < 0.0001) (Table 6). ... MPS-ME-1 59 ± 2.4 d ... MPS-ME-2.5 73 ± 1.7 c ... MPS-HD-1 68 ± 1.7 d

### Finding 3: Palmitic acid (saturated fatty acid) NMR peak lists copied verbatim from oleic acid (unsaturated fatty acid), retaining chemically impossible double-bond neighbor signals
- **Severity:** Level 2 (Serious Analytical Error)
- **Domain:** `chemistry_data_integrity`
- **Exact Location in Paper:** `Results (p. 7) and Figure 2 caption (p. 7)`
- **How We Checked It:** Direct character-by-character comparison of reported 1H and 13C NMR peak lists for compounds 3 and 4 on p. 7, combined with standard organic chemistry shift verification for saturated (C16:0) vs. monounsaturated (C18:1) fatty acids in CDCl3 and molecular formula/molar mass audit of Figure 2 caption.

**Plain-English Explanation of the Method:**  
To prove the exact chemical identity of each compound they purified from plant seeds, chemists run a test called Nuclear Magnetic Resonance spectroscopy. This technique places the purified chemical inside a strong magnet and measures unique radio-frequency fingerprints—called chemical shifts—for every hydrogen atom and every carbon atom in the molecule. The exact position of each fingerprint peak depends on what chemical neighbors sit next to that atom. Here, the authors isolated two different fatty acids: oleic acid, which is an 'unsaturated' fat containing a carbon-to-carbon double bond in the middle of its chain, and palmitic acid, which is a 'saturated' fat containing only single bonds and zero double bonds. In oleic acid, the two hydrogen atoms sitting directly on the double bond produce distinctive peaks around 5.29 and 5.34, while the four hydrogen atoms and two carbon atoms sitting right next door to that double bond (called 'allylic' positions) produce unmistakable neighbor peaks at 2.03 and 2.05 in the hydrogen scan and at 27.3 in the carbon scan. Because palmitic acid has NO double bond anywhere in its molecule, it is physically and chemically impossible for pure palmitic acid to have those double-bond neighbor peaks—its scan is completely flat in those regions. Yet when you compare the paper's printed fingerprint lists for oleic acid and palmitic acid side by side, every single remaining peak is identical digit-for-digit: someone took the oleic acid list, erased the two double-bond peaks (5.29/5.34 and 130.0/130.2), tweaked only the final acid-end peak, and accidentally left behind the impossible double-bond neighbor peaks at 2.03, 2.05, and 27.3. Compounding the sloppiness, the Figure 2 caption even prints the wrong chemical formula for palmitic acid (18 carbons instead of 16).

**What the Paper Claimed:**  
Purified compound 4 from Millettia pinnata seeds was spectroscopically characterized as the saturated fatty acid palmitic acid (C16H32O2; misprinted as C18H32O2 in the Figure 2 caption) based on 600 MHz 1H NMR and 150 MHz 13C NMR spectra.

**Why the Numbers / Images Break:**  
All 8 aliphatic 1H NMR peaks [0.88 (3H, s), 1.29 (16H, m), 1.30 (2H, s), 1.33 (2H, s), 1.64 (2H, m), 2.03 (2H, m), 2.05 (2H, m), 2.35 (2H, s)] and all 11 aliphatic 13C NMR peaks [14.1 q, 22.7 t, 24.8 t, 27.3 t, 29.0 t, 29.3 t, 29.4 t, 29.5 t, 29.6 t, 31.9 t, 34.2 t] reported for palmitic acid (4) are 100% identical to oleic acid (3), differing only by removing the two vinylic signals (5.29/5.34 ppm in 1H; 130.0/130.2 ppm in 13C) and changing the carboxylic acid shift (11.3→11.6 ppm; 180.6→179.8 ppm). Saturated palmitic acid has no carbon–carbon double bond and therefore cannot exhibit allylic CH2 proton signals at δ 2.03 (2H, m) and δ 2.05 (2H, m) (pure palmitic acid in CDCl3 has zero proton resonances between δ 1.65 and δ 2.30 ppm) nor an allylic carbon resonance at δ 27.3 t (which is diagnostic of the C8/C11 carbons adjacent to the cis-double bond in oleic acid). Additionally, Figure 2's caption misstates palmitic acid's formula as C18H32O2 (linoleic acid) instead of C16H32O2.

**What This Violation Implies:**  
The published NMR characterization of isolated palmitic acid (compound 4) is chemically invalid and was not transcribed from an authentic palmitic acid NMR spectrum; at minimum it reflects unreviewed copy-paste editing from oleic acid, undermining verification of compound 4's isolated structure and purity.

**Honest Error vs. Apparent Misconduct:**  
Level 2 Serious Error (with suspicious misconduct risk that cannot be definitively separated from careless template editing without inspecting Additional files 7 and 8). A plausible honest-error mechanism is that the authors used the oleic acid text block as a word-processing template when writing the palmitic acid paragraph—correctly updating the mass spectrometry peaks, deleting the two double-bond peaks, and editing the acid peak, but carelessly failing to re-transcribe the aliphatic NMR region and accidentally leaving behind oleic acid's allylic signals. However, given the concurrent severe statistical impossibilities in Tables 3–6, this could also reflect hand-constructed NMR text written without reading a genuine palmitic acid spectrum. Because Additional files 7 and 8 are unavailable under strict blinding, this finding is conservatively graded as Severity 2 rather than standalone Level 3 misconduct.

**Verbatim Quote / Table Excerpt:**
> Oleic acid (3): ... 1H NMR (CDCl3, 600 MHz): δ 0.88 (3H, s), 1.29 (16H, m), 1.30 (2H, s), 1.33 (2H, s), 1.64 (2H, m), 2.03 (2H, m), 2.05 (2H, m), 2.35 (2H, s), 5.29 (1H, m), 5.34 (1H, m), 11.3 (1H, br) (Additional file 5). 13C NMR (CDCl3, 150 MHz): δ 14.1 q , 22.7 t, 24.8 t, 27.3 t, 29.0 t, 29.3 t, 29.4 t, 29.5 t, 29.6 t, 31.9 t, 34.2 t, 130.0 d, 130.2 d, 180.6 s (Additional file 6). Palmitic acid (4): ... 1H NMR (CDCl3, 600 MHz): δ 0.88 (3H, s), 1.29 (16H, m), 1.30 (2H, s), 1.33(2H, s), 1.64 (2H, m), 2.03 (2H, m), 2.05 (2H, m), 2.35 (2H, s), 11.6 (1H, br) (Additional file 7). 13C NMR (CDCl3, 150 MHz): δ 14.1 q, 22.7 t, 24.8 t, 27.3 t, 29.0 t, 29.3 t, 29.4 t, 29.5 t, 29.6 t, 31.9 t, 34.2 t, 179.8 s (Additional file 8).

### Finding 4: Palmitic acid 50% lethal concentration (LC50) falls strictly outside its own 95% confidence interval in Table 3
- **Severity:** Level 2 (Serious Analytical Error)
- **Domain:** `statistical_reporting`
- **Exact Location in Paper:** `Table 3 (p. 8)`
- **How We Checked It:** Direct mathematical bounds check (LCL ≤ LC50 ≤ UCL) and Fieller log-width consistency check [log10(UCL/LCL) × Slope] across all 39 rows of Tables 3–5.

**Plain-English Explanation of the Method:**  
In toxicology studies, researchers summarize how deadly a chemical is using its Lethal Concentration for 50% mortality (written LC50)—the estimated dose needed to kill half of the test insects. Because every experiment has some uncertainty, researchers also report a 95% Confidence Interval: a range from a lower limit to an upper limit that brackets the best estimate. By basic mathematical definition, the best estimate must always sit inside its own uncertainty range, somewhere between the lower limit and the upper limit—just as your measured height must sit between your minimum and maximum possible height. In Table 3, however, the authors report that palmitic acid's best estimate is 34.50 milligrams per liter, while its uncertainty range is 36.36 to 40.72 milligrams per liter. The best estimate (34.50) sits completely below the bottom of its own uncertainty range (36.36). Checking the width of the range against the other rows in Table 3 shows it is only half as wide as expected, which strongly indicates a simple typing mistake in the first digit of the lower number (such as typing 36.36 instead of 30.36 or 29.36).

**What the Paper Claimed:**  
The 24-hour LC50 of palmitic acid against Culex pipiens pallens third-instar larvae was 34.50 mg/L with a 95% confidence limit of 36.36–40.72 mg/L.

**Why the Numbers / Images Break:**  
34.50 mg/L is strictly less than its reported lower 95% confidence limit of 36.36 mg/L. Furthermore, log10(40.72/36.36) × 3.6 = 0.177, roughly half the 0.31–0.45 range observed in all other rows of Table 3, whereas a lower limit near 29.36–30.36 mg/L would both bracket 34.50 mg/L and restore the expected interval width.

**What This Violation Implies:**  
Because a point estimate cannot fall outside its own 95% confidence interval, at least one reported number (most likely the lower confidence limit) is misprinted, corrupting the non-overlapping confidence-limit comparisons the authors use to test pairwise toxicity differences.

**Honest Error vs. Apparent Misconduct:**  
Clear Level 2 honest transcription/typographical error (Error ≠ Fraud). The log-scale interval width times slope for this row (0.177) is roughly half of the consistent 0.31–0.45 seen across all other rows in Table 3, pointing strongly to a single-digit typo in the lower confidence limit (e.g., 30.36 or 29.36 mistyped as 36.36).

**Verbatim Quote / Table Excerpt:**
> Palmitic acid (4)b 34.50 (36.36–40.72) 3.6 ± 0.48 2.55 0.999

### Finding 5: Minor reporting and clerical inconsistencies (NMR spectrometer frequency mismatch, saturated/unsaturated fatty acid typo, Table 2 major-constituent asterisk errors, and pongarotene molar mass typo)
- **Severity:** Note
- **Domain:** `methods_and_reporting_hygiene`
- **Exact Location in Paper:** `Methods (p. 2), Table 2 (p. 6), Figure 2 caption (p. 7), Discussion (p. 12), Additional files 1–12 (p. 13)`
- **How We Checked It:** Cross-checking Methods instrument parameters against Results and Additional files 1–12, checking Table 2 percentages against its footnote threshold (>3%), checking Discussion terminology, and recalculating molecular weights from stated chemical formulae in Figure 2.

**Plain-English Explanation of the Method:**  
Several minor copyediting mistakes appear across the manuscript: (1) the Methods section says the Nuclear Magnetic Resonance machine operated at 400 and 100 megahertz, whereas the Results and supplementary file list state 600 and 150 megahertz (matching the named 600-megahertz instrument); (2) the Discussion accidentally writes 'unsaturated fatty acids' twice in the same sentence when comparing unsaturated fatty acids against saturated fatty acids; (3) Table 2 puts a 'major constituent (>3%)' asterisk on linolenic acid (1.8%) and arachidic acid (1.3%) even though both are below 3%; and (4) the Figure 2 caption lists pongarotene's molecular weight as 291.06 grams per mole instead of 290.27 grams per mole for its stated formula C18H10O4. These are minor proofreading errors rather than evidence of misconduct.

**What the Paper Claimed:**  
NMR spectra were recorded on an AVANCE 600 spectrometer at 400/100 MHz (p. 2) vs. 600/150 MHz (pp. 7–8, 13); Table 2 flags >3% constituents with an asterisk; Figure 2 lists pongarotene (C18H10O4) molar mass as 291.06 g/mol; Discussion summarizes prior fatty acid toxicity comparisons.

**Why the Numbers / Images Break:**  
An AVANCE 600 spectrometer operates at 600 MHz (1H) and 150 MHz (13C), not 400/100 MHz; myristic, palmitic, and stearic acids are saturated fatty acids; 1.8% and 1.3% are less than the >3% major-constituent threshold in Table 2; and C18H10O4 has an exact molar mass of 290.27 g/mol (matching its EI-MS [M]+ peak at m/z 290), not 291.06 g/mol.

**What This Violation Implies:**  
Indicates generally weak proofreading and quality control across the manuscript, though none of these minor clerical errors independently affect scientific validity or indicate misconduct.

**Honest Error vs. Apparent Misconduct:**  
Routine Level 1 honest clerical/proofreading errors (Error ≠ Fraud), consistent with boilerplate Methods reuse and careless copyediting.

**Verbatim Quote / Table Excerpt:**
> 1H and 13C NMR spectra were recorded in CDCl3 on an AVANCE 600 spectrometer (Bruker, Rheinstetten, Germany) at 400 and 100 MHz, respectively ... Unsaturated fatty acids (oleic acid, linoleic acid, and linolenic acid) were reported to be more toxic than unsaturated fatty acids (myristic acid, palmitic acid, and stearic acid) toward A. albopictus larvae [58].

---

## 4. Automated Deterministic Triggers (Tier 0 v4)

- `flat_cv_sd_template:1`

---

## 5. Independent Third-Party Verification (For Human Reviewers & AI Agents)

All structured metadata, verbatim quotes, exact table/figure coordinates, and grant records for this case are packaged in [`evidence.json`](evidence.json).

### One-Command Deterministic Reproduction
```bash
uv run audits/entomology_top1000_2006/l3_cases/03_rank523_parasites_vectors_2015_s13071_015_0848_8/verify.py
```

### Prompt for Independent Third-Party AI Agent Review
```text
Independently audit our forensic claims for DOI 10.1186/s13071-015-0848-8 ("Larvicidal activity and possible mode of action of four flavonoids and two fatty acids identified in Millettia pinnata seed toward three mosquito species", Parasites & Vectors, 2015).
1. Read `evidence.json` in this folder and download the original open-access PDF and supplementary files from the publisher/PMC.
2. Check each `confirmed_forensic_findings` entry by verifying the exact `verbatim_quote` at `location` and recomputing every statistic, matrix eigenvalue, sample size, Excel formula, or image crop independently in Python.
3. Verify all listed grants in `funding_and_grants` against the paper's Funding/Acknowledgements section and CrossRef/OpenAlex.
4. Report CONFIRMED / PARTIALLY_CONFIRMED / REFUTED for each claim with your own exact numerical or visual proof.
```
