# Case 07: (E)-Nerolidol is a volatile signal that induces defenses against insects and pathogens in tea plants

- **Audit Cohort:** Top 1,000 Entomology Papers Since 2006 (2006–2026)
- **Journal & Year:** *Horticulture Research* (2020)
- **Impact:** **139 citations** (Rank **#946** in cohort)
- **DOI:** [10.1038/s41438-020-0275-7](https://doi.org/10.1038/s41438-020-0275-7)
- **Journal Prestige (OpenAlex):** 2-Year Mean Citedness = `9.39` | `h-index` = `122`
- **Classification:** `Level 3 — Apparent Misconduct Indicator` *(forensic anomaly documented for independent verification; formal misconduct findings rest with journals/institutions)*

---

## 1. Plain-English Summary (No Jargon)

Adjudicated as **L3_misconduct** (Evidence Level 3, top spotlight). Visual inspection and exact geometric image-registration analysis of the flagged figures conclusively confirm the Tier 0 v4 alert: the entire 6-plant growth-phenotype photograph in **Fig. 5b** (purportedly showing wild-type Arabidopsis and two independent *OPR3p::GUS* promoter-reporter transgenic lines, `pL1-1` and `pL2-5`) was constructed from the **exact same source photograph** used in **Fig. 3a** (a completely separate *CsOPR3* complementation experiment in the *opr3* mutant background). Specifically, the original `WT` row of Fig. 3a was cropped out, the remaining three rows (`opr3`, `oeL1`, `oeL2`) were rotated **+90.01° clockwise** (converting a 4×2 portrait array into a 2×3 landscape array) and scaled uniformly by 1.24×, the image was heavily darkened and color-shifted (blue-channel median crushed from 44 to 3; dark background area increased from 35.4% to 55.5%), and all three genotype pairs were relabeled as completely different genetic lines (`oeL2` → `WT`, `oeL1` → `pL1-1`, `opr3` → `pL2-5`). A single global 2D affine transform aligns **278 SIFT inliers** (<2.0 px threshold; 43–50 inliers on every single one of the 6 plants) with a **0.529 px median reprojection error**, and Fig. 5b preserves ~15 px of uncropped margin past the clipped bottom border of Fig. 3a, proving independent cropping from the same original camera file. The combination of cropping 8 plants down to 6, 90° rotation, heavy contrast/color alteration, and complete genotype relabeling strongly indicates deliberate image manipulation rather than accidental file misplacement. Separately, the GUS-stained leaves in Fig. 5c and 5e were verified to be distinct (no duplication), and minor Level 1 clerical/reporting slips were confirmed (Statistica misattributed to SAS Institute, 3 h vs. 12 h and 15-day vs. 20-day GUS reporting contradictions, and a `µg⁻¹ g FW` axis typo in Fig. 3d).

---

## 2. Research Funding & Grants Supporting This Paper

| Funder / Agency | Grant / Award IDs | Verification Source(s) |
|---|---|---|
| National Natural Science Foundation of China | `CARS-23`, `31401758` | OpenAlex |
| Modern Agricultural Technology Industry System of Shandong province | `CARS-23` | OpenAlex |

**Grant IDs parsed directly from manuscript PDF:** `31401758`

**Verbatim Funding / Acknowledgements Excerpt from Manuscript:**
> Acknowledgements We thank Dr. Yuchun Wang for invaluable assistance with the experiments. The study was jointly sponsored by the Central Public-interest Scientific Institution Basal Research Fund (1610212016019 and 1610212018015), the Modern Agricultural Industry Technology System (CARS-23), and the National Natural Science Foundation of China (31401758).

---

## 3. Claim-by-Claim Forensic Evidence (Layman + Technical)

### Finding 1: Entire 6-plant phenotype photo in Fig. 5b is a 90° clockwise-rotated, cropped, darkened, and relabeled reuse of the Fig. 3a plant photo from a different genetic experiment
- **Severity:** Level 3 (Apparent Misconduct Indicator)
- **Domain:** `image_integrity`
- **Exact Location in Paper:** `Figure 3a (Page 4, main_img3.png / fig_01.png) vs. Figure 5b (Page 6, main_img5.png / fig_02.png)`
- **How We Checked It:** Direct visual inspection of fig_01.png (Fig. 3) and fig_02.png (Fig. 5) confirmed by exact read-only OpenCV SIFT + RANSAC 2D affine registration and per-channel tone-curve analysis. Registration between the isolated plant-photo boxes (Fig. 3a: 249×481 px; Fig. 5b: 491×306 px) yielded 278 geometrically consistent SIFT inliers within <2.0 px (303 inliers within <3.0 px out of 343 Lowe-ratio matches) under a single global rigid-scale affine transform: exact +90.01° clockwise rotation (Fig. 3a -> Fig. 5b), uniform scaling of 1.24× (scale_x = 1.2419, scale_y = 1.2356), and median reprojection error of 0.529 px (mean 0.638 px). Every single one of the 6 plants matched individually: Fig. 3a oeL2 (Left/Right) <-> Fig. 5b WT (Top/Bottom: 44/45 inliers), oeL1 (Left/Right) <-> pL1-1 (Top/Bottom: 47/49 inliers), and opr3 (Left/Right) <-> pL2-5 (Top/Bottom: 50/43 inliers). Mean Blue channel intensity dropped from 48.1–62.4 (median 44.0) in Fig. 3a to 8.8–18.4 (median 3.0) in Fig. 5b, while dark background area (<25 grayscale) rose from 35.4% to 55.5%; after a 1D cubic tone-curve fit, Green and Red channel Pearson correlations reached r = 0.9394 and r = 0.9237. Additionally, 100% of the leftmost 15 px of Fig. 5b extended past the clipped bottom border of Fig. 3a, proving separate cropping from the same original source file. (Independent checking of the 8 GUS-stained leaves in Fig. 5c and 5e confirmed 0–1 CLAHE-SIFT matches per pair, ruling out leaf duplication there.)

**Plain-English Explanation of the Method:**  
In this study, the authors ran two completely separate genetic-engineering experiments in the small model plant Arabidopsis (a standard laboratory mustard plant) and published two separate photographs to prove that neither set of genetically modified plants suffered stunted or abnormal growth. In Experiment 1 (Figure 3a), they took a mutant plant line missing an important defense-hormone gene (called opr3) and inserted a tea-plant defense gene into it, creating four distinct groups of plants shown in four horizontal rows of two plants each: normal unmodified plants (wild type), the broken mutant (opr3), a modified line carrying one copy of the tea gene (oeL1), and a modified line carrying two copies of the tea gene (oeL2). In Experiment 2 (Figure 5b), they built a completely different kind of genetically modified "sensor" plant—inserting a blue-dye indicator gene into normal unmodified plants—to screen tea-plant scents, and presented a photograph of three groups arranged in three vertical columns of two plants each: normal unmodified plants (wild type), sensor line 1 (pL1-1), and sensor line 2 (pL2-5). However, visual inspection and computerized feature-matching prove that Figure 5b is NOT a photograph of those sensor plants at all. Instead, both Figure 3a and Figure 5b were cut from the exact same original camera photograph of eight potted plants. To create Figure 5b, the row of normal unmodified plants was cropped off to leave six plants; the remaining six plants were turned sideways by 90 degrees clockwise; the brightness and colors were heavily darkened so the pale beige peat pots blended into a pitch-black background and the leaves looked richer green; and all three pairs were given new labels for completely different plant varieties. Specifically, the two double-copy mutant-rescue plants (oeL2) from Figure 3a were relabeled as normal unmodified plants (WT) in Figure 5b; the single-copy rescue plants (oeL1) were relabeled as sensor line pL1-1; and the broken mutant plants (opr3) were relabeled as sensor line pL2-5. Computer alignment matches 278 distinct visual landmarks—individual leaf angles, stem curves, and soil-pot wrinkles—across all six plants simultaneously (43 to 50 landmarks on every single plant) with a typical alignment error of just half of one pixel (0.53 pixels on a 491-by-306-pixel image). It is physically impossible for two different sets of living plants, or even the same plants photographed on two different occasions, to line up with sub-pixel accuracy across all six pots. Because creating Figure 5b required actively cutting away two plants to match the three new labels, rotating the photo sideways, heavily altering its darkness and colors, and mislabeling every single plant line, this strongly indicates deliberate image reuse and manipulation rather than an honest mix-up.

**What the Paper Claimed:**  
That Fig. 3a shows 20-day-old growth phenotypes of Arabidopsis WT, opr3 mutant, and two 35S::CsOPR3 complementation lines (oeL1, oeL2 in the opr3 background), whereas Fig. 5b independently shows 20-day-old growth phenotypes of Arabidopsis WT and two separate OPR3p::GUS promoter-reporter transgenic lines (pL1-1, pL2-5 in the WT background) demonstrating no apparent growth difference.

**Why the Numbers / Images Break:**  
All six plants in Fig. 5b are mathematically proven (278 SIFT inliers at 0.529 px median error under a single +90.01° clockwise rotation and 1.24× scaling) to come from the exact same original photograph as the bottom three rows (opr3, oeL1, oeL2) of Fig. 3a, with the WT row cropped out, contrast/color balance heavily darkened, and every plant pair assigned a false genetic identity (oeL2 -> WT; oeL1 -> pL1-1; opr3 -> pL2-5).

**What This Violation Implies:**  
The paper provides no genuine visual evidence for the growth phenotype of the OPR3p::GUS transgenic Arabidopsis lines (pL1-1 and pL2-5) in Fig. 5b. More broadly, because Fig. 5b was altered via cropping, 90° rotation, and aggressive contrast/color darkening before being relabeled as completely different transgenic lines, the integrity of the paper's other unverified photographic and blot panels (including Western blots, trypan blue cell-death assays, and microscopy) is seriously called into question.

**Honest Error vs. Apparent Misconduct:**  
Strong Level 3 misconduct indicator (image manipulation/fabrication rather than accidental copy-paste). An inadvertent file drag-and-drop during figure assembly cannot explain four simultaneous, coordinated alterations: (1) cropping an 8-plant (4-genotype) source photograph down to exactly 6 plants (3 genotypes) by cutting off the original wild-type row so it fits the 3-column layout of Fig. 5b; (2) rotating the photograph by 90° clockwise relative to Fig. 3a (changing a 4×2 portrait array into a 2×3 landscape array, which visually conceals duplication); (3) aggressively darkening the shadows/background and shifting color levels (crushing the blue channel median from 44 to 3 and increasing dark-background area from 35.4% to 55.5%), making the foliage and black backdrop appear visually distinct from Fig. 3a; and (4) completely relabeling every plant pair as unrelated transgenic lines—even labeling the double-copy CsOPR3-overexpressing opr3 mutant line (oeL2) as wild-type (WT) and the opr3 mutant as pL2-5. Moreover, Fig. 5b includes ~15 pixels of extra margin beyond the clipped bottom edge of Fig. 3a (revealing the full leaf tip of oeL2-Right / WT-Bottom), proving both panels were separately cropped from the same original camera photograph rather than accidentally copying a finished figure panel.

**Verbatim Quote / Table Excerpt:**
> Fig. 3 ... a Growth phenotypes of WT, opr3 and opr3-overexpressing CsOPR3 (oeL1 and oeL2) lines in 20-day-old plants. ... No apparent growth difference was observed between WT plants and the transgenic lines (Fig. 5b). ... Fig. 5 ... b Growth phenotypes of WT plants and OPR3p::GUS lines (pL1-1 and pL2-5) at 20 days of age.

### Finding 2: Minor clerical misattribution of Statistica software to SAS Institute and minor protocol/unit reporting discrepancies around Figs. 3d and 5c–d
- **Severity:** Note
- **Domain:** `methodology_reporting`
- **Exact Location in Paper:** `Page 14 (Statistical analysis), Page 5 vs. Page 6 (Fig. 5c–d legend), Page 13 (Quantitative GUS methods), and Fig. 3d y-axis (fig_01.png)`
- **How We Checked It:** Direct comparison of Results text (Page 5, line 342), Figure 5 legend (Page 6, line 426), Materials and Methods (Page 13, line 887; Page 14, line 988), and visual inspection of the Fig. 3d y-axis label in fig_01.png.

**Plain-English Explanation of the Method:**  
These are minor proofreading and writing mistakes rather than signs of scientific misconduct. First, the authors wrote that they ran their statistical calculations using "Statistica (SAS Institute, USA)," but Statistica is actually made by a different company (StatSoft, later acquired by Dell and TIBCO), whereas SAS Institute makes a separate statistical program called SAS. Second, the paper contradicts itself on minor experimental timing and plant-age details for the blue-dye reporter test: the main text says leaves were stained 3 hours after jasmonic acid treatment, whereas the Figure 5 caption says 12 hours; likewise, the Figure 5 caption says the quantitative dye measurement used 15-day-old seedlings, whereas the Methods section says 20-day-old seedlings. Finally, the vertical axis label on the Figure 3d bar graph prints the hormone concentration unit with the minus-one exponent on the wrong symbol ("µg⁻¹ g FW" instead of "µg g⁻¹ FW," meaning micrograms per gram of fresh weight). None of these slips alters the main scientific interpretation by itself, though they reflect sloppy proofreading.

**What the Paper Claimed:**  
That statistical analysis was performed using Statistica attributed to SAS Institute, and that GUS assays were performed at the reported post-treatment times and seedling ages with JA concentrations labeled on Fig. 3d.

**Why the Numbers / Images Break:**  
Statistica is a StatSoft/TIBCO software package rather than a SAS Institute product; Results text (3 h) contradicts Fig. 5c–d legend (12 h) for JA-induced GUS staining; Fig. 5d legend (15-day-old seedlings) contradicts Methods (20-day-old seedlings); and Fig. 3d's y-axis prints the inverted unit 'JA (µg⁻¹ g FW)' instead of 'JA (µg g⁻¹ FW)'.

**What This Violation Implies:**  
Minor reporting sloppiness and copyediting errors that reduce methodological precision but do not by themselves invalidate the study's conclusions.

**Honest Error vs. Apparent Misconduct:**  
Clear Level 1 minor honest clerical/proofreading errors with no indication of misconduct. Software vendor misattribution, mismatched timing/age descriptions between Results text, figure legends, and Methods, and a misplaced negative exponent in an axis unit are routine manuscript-preparation and copyediting slips.

**Verbatim Quote / Table Excerpt:**
> Statistical analysis was conducted with Statistica (SAS Institute, USA). ... Three hours after JA treatment, the foliar tissues of pL1-1 and pL2-5 leaves were stained blue by GUS staining ... GUS staining (c) and GUS activity (d) in 15-day-old OPR3p::GUS Arabidopsis seedlings, 12 h after treatment with jasmonic acid (JA) ... Young leaves of 20-day-old homozygous T2 Arabidopsis seedlings subjected to different treatments were used for quantitative GUS analysis

---

## 4. Automated Deterministic Triggers (Tier 0 v4)

- `subpanel_photo_dup:1`

---

## 5. Independent Third-Party Verification (For Human Reviewers & AI Agents)

All structured metadata, verbatim quotes, exact table/figure coordinates, and grant records for this case are packaged in [`evidence.json`](evidence.json).

### Prompt for Independent Third-Party AI Agent Review
```text
Independently audit our forensic claims for DOI 10.1038/s41438-020-0275-7 ("(E)-Nerolidol is a volatile signal that induces defenses against insects and pathogens in tea plants", Horticulture Research, 2020).
1. Read `evidence.json` in this folder and download the original open-access PDF and supplementary files from the publisher/PMC.
2. Check each `confirmed_forensic_findings` entry by verifying the exact `verbatim_quote` at `location` and recomputing every statistic, matrix eigenvalue, sample size, Excel formula, or image crop independently in Python.
3. Verify all listed grants in `funding_and_grants` against the paper's Funding/Acknowledgements section and CrossRef/OpenAlex.
4. Report CONFIRMED / PARTIALLY_CONFIRMED / REFUTED for each claim with your own exact numerical or visual proof.
```
