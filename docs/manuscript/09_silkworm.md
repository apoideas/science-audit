## Tong et al. — Calculated means in sample columns

**E701** · [Publisher article](https://doi.org/10.1038/s41467-022-33366-x) · [Archived findings](https://github.com/apoideas/science-audit/blob/aff9f9d5899d762e793c4ad3a94af0bce1fc9370/audits/entomology_top1000_2006/l3_cases/04_rank701_nature_communications_2022_s41467_022_33366_x/evidence.json)

The silkworm study [@silkworm] supplies a workbook containing both numeric measurements and live formulas. The distinction matters when computing degrees of freedom.

![Six-hour values from the source sheet for the original panel 7b. The calculated cells are shown to eight decimals. The second probability is a sensitivity calculation.](figures/silkworm.png){#fig:silkworm width=97% fig-alt="Six-hour values from the source sheet for the original panel 7b."}

For two values and their average, the sum of squared deviations stays fixed while the sample variance denominator doubles. [@eq:average] expresses this mechanical effect.

$$
s^2(x_1,x_2,\bar x)=\tfrac{1}{2}s^2(x_1,x_2).
$$ {#eq:average}

### Which cells contain independent measurements?

**Sheet 7b.** The publisher workbook contains averages in E4 through E6 and H4 through H6. Using just the two inputs per group yields a two-sided pooled test probability of 0.05748. Including their means yields 0.00230 under a false independence assumption, as [@fig:silkworm] illustrates.

### Wild-type bar height and worksheet mean

**Panel 7f.** The archive reports a discrepancy between the green bar and the wild-type worksheet mean. Rebuild the graph with the original normalization, baseline and axis limits.

### A common factor in shell weights

**Sheet 6d.** Several knockout measurements appear to follow a common scaling factor. A calibration or unit conversion could explain this. Compare with original balance records.

### Panel lettering and scale bars

**Supplement and panel 7g.** Check panel lettering and the micrograph scale against the legend before interpreting tissue size or expression.

**Next check.** Formula presence is observable. Whether those cells entered the published test remains unresolved without the statistical input file.
