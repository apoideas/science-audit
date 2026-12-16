## Tong et al. — A correlation matrix under a common sample

**E441** · [Publisher article](https://doi.org/10.1007/s10340-013-0505-y) · [Archived findings](https://github.com/apoideas/science-audit/blob/aff9f9d5899d762e793c4ad3a94af0bce1fc9370/audits/entomology_top1000_2006/l3_cases/02_rank441_journal_of_pest_scienc_2013_s10340_013_0505_y/evidence.json)

A correlation table makes a joint claim about all variables. The field resistance study [@resistance] allows a check that would be invisible in any single comparison.

![Eigenvalues in increasing order, recomputed from the ten-variable transcription of the published correlation table. Orange identifies the negative eigenvalue.](figures/resistance.png){#fig:resistance width=97% fig-alt="Eigenvalues in increasing order, recomputed from the ten-variable transcription of the published correlation table."}

For a single complete standardized data matrix $Z$ with $n$ rows, [@eq:gram] applies to every real vector $v$.

$$
v^{\mathsf T} R v = \lVert Zv\rVert^2/(n-1) \geq 0.
$$ {#eq:gram}

### Compatibility of the reported correlations

**Table 4.** The minimum eigenvalue in [@fig:resistance] is about −0.2259. Pairwise deletion can break the common-sample premise. For the printed correlation of −0.373 and 14 independent pairs, a two-sided Pearson test gives 0.189, compared with the printed 0.034.

### Repeated estimates and resistance ratios

**Table 3.** Two Yiyang entries for different compounds share the same estimate and interval. Verify the laboratory baseline used for each resistance ratio before comparing them. An incorrect denominator could change the direction of a reported time trend.

### Symmetry of the reported limits

**Tables 1–3.** Many limits look symmetric on the original scale. The fitted link and method for obtaining limits determine the appropriate scale. Symmetry alone cannot diagnose an error.

### Counting treated and control larvae

**Methods.** The stated concentrations and replicates appear to exhaust the reported sample before controls are added. Establish whether the row count excludes controls.

**Next check.** Recompute all coefficients using a single population list, record missing observations and compare both raw and transformed values.
