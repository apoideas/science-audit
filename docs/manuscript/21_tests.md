\RegisterGroup{Minor L2 — Recomputing reported probabilities}

**How often does the discrepancy change the threshold decision?**

We selected 13 contrasts in 11 papers where a reported probability appeared inconsistent with the printed F statistic and both degrees of freedom were available. We treated the reported test as an ordinary upper-tail F test. For each printed statistic we allowed half a unit in its last decimal place on either side. Because the upper tail decreases with F, evaluating the two endpoints bounds the probability attributable to rounding. We applied the same half-unit rule to the printed probability.

![Printed and recomputed probabilities for selected F tests. The dashed line marks 0.05.](figures/tails.png){#fig:tails width=98% fig-alt="Ten of thirteen pairs straddle the 0.05 threshold after allowing for rounding."}

In [@fig:tails] all 13 recomputed intervals are disjoint from their printed counterparts. Ten pairs fall on opposite sides of 0.05 even with the rounding allowance. Three pairs stay on the same side. We selected the contrasts because they looked discrepant. These counts cannot estimate the prevalence of errors in the cohort.

**Two kinds of disagreement**

For E815 [@e815], 4.43 with five and twelve degrees of freedom gives 0.01615, below the conventional threshold, while the article gives 0.058. For E636 [@e636], the year effect remains above 0.05 under either calculation. A mismatch can therefore matter to numerical reproducibility even when the verbal interpretation survives.

The calculation cannot identify whether a statistic, a degree of freedom, a test label or a probability was transcribed incorrectly. A probability attached to an adjusted contrast can also differ from the omnibus probability. The review for E246 [@e246] illustrates that ambiguity. Inspect the relevant model output before revising a conclusion.
