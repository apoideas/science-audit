# A bound on the spread of nutrient values

**E962** · [Publisher article](https://doi.org/10.1093/jisesa/ieaa014) · [Archived findings](https://github.com/apoideas/science-audit/blob/aff9f9d5899d762e793c4ad3a94af0bce1fc9370/audits/entomology_top1000_2006/l3_cases/08_rank962_journal_of_insect_scie_2020_ieaa014/evidence.json)

The house cricket study [@cricket] reports a vitamin concentration close to zero with a much larger standard deviation. The first check requires only nonnegative measurements and the reported sample size.

![Rounding-aware upper bound for the sample SD and lower bound for the printed SD. Both values use the dry-matter basis shown in the article.](figures/cricket.png){#fig:cricket width=97% fig-alt="Rounding-aware upper bound for the sample SD and lower bound for the printed SD."}

::: {.proposition #prop:spread title="Nonnegative observations"}
For $n>1$ nonnegative observations of mean $m$, the sample SD is at most $m\sqrt{n}$.
:::

Since the sum of squares cannot exceed the square of the sum, [@prop:spread] follows from [@eq:spread].

$$
s^2=\frac{\sum_i x_i^2-nm^2}{n-1}\leq\frac{(nm)^2-nm^2}{n-1}=nm^2.
$$ {#eq:spread}

## Findings and qualifications

**Spread and tests · Table 4.** The PB entry reads 0.01 ± 0.17. Even with rounding, [@fig:cricket] gives an upper bound near 0.026 against a lower limit of 0.165. Verify the decimal point and error definition. Compare the disputed grouping letters with adjusted contrasts from the original ANOVA.

**Diet composition · Table 1.** Recompute the mixture using dry weights. Wet weights give moisture-rich components more influence.

**Correlations · Tables 3 and 5.** Diet means and technical triplicates imply different independent sample sizes. Recompute uncertainty at the diet level.

**Rankings · Results.** Recheck the vitamin rankings and feeding costs against the column headers and treatment codes. For each percentage change, identify which diet supplied the baseline.

## What would resolve the question?

The inequality identifies an incompatible set of assumptions. It cannot tell which table field or convention requires correction.
