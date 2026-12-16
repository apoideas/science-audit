# Review of the December 2026 release

Baseline [aff9f9d](https://github.com/apoideas/science-audit/tree/aff9f9d5899d762e793c4ad3a94af0bce1fc9370) contains two published cohorts. This review covers their exports and dossiers, the current v3 path, selected deterministic checks and portability of older tools. The historical registries, evidence JSON and author narratives remain the record of the original audit. Changes to routing and screening apply prospectively.

## Corrections to interpretation

* Four shared DOIs leave 1,996 unique identifiers. One has different labels and two have different citation counts. See the overlap object in [summary.json](summary.json). Adding the two citation totals counts repeated papers twice.
* The multidisciplinary median is 1,627. Some historical images may retain the earlier value of 1,629. Entomology has a median of 207.5. Its ten L3 counts by successive hundreds are 0, 0, 0, 1, 1, 1, 0, 1, 1, 4. The decline at ranks 601–700 contradicts a monotonic rise.
* Across these releases, 15 of 15 synthetic entries reached serious L2 or L3 and 12 reached L3. The three serious L2 entries all used the control designed for level two. All 15 matched their intended broad triage level, while 14 matched on the separate numerical field. Five repeated templates do not measure general sensitivity or recognition of a particular defect. The previous five-audit claim requires three additional cohorts. Neither false-positive rates nor population prevalence can be inferred from this control set.
* The reports sometimes infer motives, intentional changes or effects of prestige. Registry labels alone cannot resolve those questions. Grant entries and statements of blinding also need independent source checks.

## What the cross-tabulation adds

Numerical evidence level three includes ten L3 decisions, 23 serious L2 and four minor L2. All 27 entries with an L2 outcome ended at stage 2A. All ten L3 decisions ended at 2B. The last stage cannot reveal earlier votes or reviewer intent. The [decision analysis](manuscript/01_decisions.md) explains why software-derived levels at the initial screen complicate any agreement statistic.

The [control analysis](manuscript/03_controls.md) compares intended levels with both recorded outcomes. A [separate calculation](worked-example.json) checks the inserted survival percentage and two-sided probability. The synthetic identifier encodes a donor DOI. The v3 preparation path now removes the donor DOI from the text before injection. This change cannot establish retrospective masking.

## Software findings and remedies

| Failure mode | Consequence | Change |
|---|---|---|
| Absent Tier 1 rows defaulted to clean and repeated IDs overwrote decisions | Incomplete audits appeared complete | Require unique IDs and cohort coverage, valid tiers and queued adjudications, including escalations |
| A checkpoint key used only an opaque ID | A reshuffled cohort could inherit a prior response | Bind reuse to prompt, item, file bytes, schema and model selector, and check returned IDs |
| The photo flag producer and router used different names | A duplicate alert could miss direct review | Recognize the producer prefix and refresh changed image links |
| Locked DOIs could disappear during merging | Counts could use a false denominator | Require 1,000 distinct locked identifiers and coverage before merging |
| Statistical checks could truncate exponents | A small p-value could become a large one | Share a numeric token and parser across tests and clustering |
| Example scripts printed unconditional conclusions | Running a script could be mistaken for verifying a paper | Scope outputs to calculations and test that distributed scripts match their sources |

## Remaining limits

The release lacks the full private source files and original agent exchanges. This review did not repeat model adjudication, reverify grant disclosures, reclassify papers or certify the older phase 1 and v2 pipelines. Model aliases may change. Always start a new run directory when inputs or harness versions change. Historical report builders embed cohort-specific narrative and chart annotations. Review them manually before any republication. A successful manuscript validation checks technical consistency and numeric support, not the meaning of a claim.

## Changes after checking primary material

The [illustrated case review](atlas.md) distinguishes the archived claims from what the published material supports. In E944, a visible microgram prefix was extracted as milligrams. The resulting thousandfold objection should be withdrawn. E240 has a publisher correction to the reported dose units. Neither observation changes the historical counts. The serious L2 register covers each principal concern, without treating the registry as a complete account of the paper.
