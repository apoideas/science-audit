# Calibration with synthetic controls

We decoded the synthetic identifiers, matched each challenge to the expected level in the original injection function and compared that target separately with the final triage and the numerical evidence field [@release]. We treated a final L2 decision as level two for this comparison. Each observed L2 control was in the serious category.

## Five challenges, each used three times

| Inserted challenge | Intended level | Triage matches | Evidence matches |
|:------------------------|:-----------:|-------------:|--------------:|
| Percentage and test statistic | 3 | 3 of 3 | 3 of 3 |
| Reordered assay values | 3 | 3 of 3 | 3 of 3 |
| Repeated arithmetic steps | 3 | 3 of 3 | 3 of 3 |
| Implausible biological claims | 3 | 3 of 3 | 3 of 3 |
| Percentages treated as counts | 2 | 3 of 3 | 2 of 3 |
: Agreement with the programmed level. These targets apply only to the inserted examples. {#tbl:targets}

The synthetic entries in [@tbl:targets] used 15 distinct donor DOIs. None appears in the empirical groups. Twelve entries received L3 and three received serious L2, matching the intended level in all 15 instances. The numerical field matched in 14. The exception involved the use of a count test on continuous means. Counting only L3 outcomes would wrongly treat the three intended L2 decisions as failures.

## Worked example from a synthetic passage

One inserted passage reports that 47.4% of 37 individuals reached a specified outcome. If each individual contributes one binary observation with equal weight, the numerator must be an integer. The enclosing fractions in [@eq:fractions] bracket the reported value.

$$
100(17/37) \approx 45.95\% \quad\text{and}\quad 100(18/37) \approx 48.65\% \quad\text{(rounded).}
$$ {#eq:fractions}

Neither rounds to the stated percentage. This is the same granularity principle that GRIM applies to means of integer observations [@grim]. The conclusion changes if the reported quantity is a weighted estimate or an average across groups with different denominators.

The passage also pairs a test statistic of 1.42 on 35 degrees of freedom with a reported probability of 0.008. Under a two-sided Student test the recalculated probability is approximately 0.1645. Recalculation follows the logic of statcheck [@statcheck]. Our parser is a separate implementation. A reviewer should first confirm the test family, tail convention and whether a correction was applied.

## What agreement cannot establish

The same passage contains several clues. A reviewer could recognize the mismatch in topic or the abrupt insertion without resolving either calculation. A correct tier alone cannot distinguish those explanations. The 18 retracted records pose a different problem. Their reasons for retraction need not coincide with the checks in this package, so we excluded them from the target comparison.

A more informative challenge would pair each altered passage with an unchanged donor passage and conceal the pairing. Reviewers would have to locate the affected sentence, identify the violated assumption and supply the corrected calculation. Scoring each step would separate detection from explanation.
