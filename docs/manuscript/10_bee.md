## Li et al. — Group sizes implied by standard errors

**E807** · [Publisher article](https://doi.org/10.1371/journal.pone.0187505) · [Archived findings](https://github.com/apoideas/science-audit/blob/aff9f9d5899d762e793c4ad3a94af0bce1fc9370/audits/entomology_top1000_2006/l3_cases/05_rank807_plos_one_2017_journal_pone_0187505/evidence.json)

The honey bee study [@bee] reports the same sample count for each group in its first supporting table. Its printed dispersions permit a second, conditional reconstruction.

![Six groups in the publisher’s S1 table. Orange shows disagreement with the recorded count. The implied values assume ordinary independent observations.](figures/bee.png){#fig:bee width=97% fig-alt="Six groups in the publisher’s S1 table."}

For an unweighted mean of independent observations, [@eq:effective] follows from the usual definition of its standard error.

$$
n_{\rm implied}=\left(\frac{\mathrm{SD}}{\mathrm{SE}}\right)^2.
$$ {#eq:effective}

### Reconciling counts and degrees of freedom

**S1, S3 and S4.** The S1 standard deviations and errors imply counts of 24 and 22, 23 and 21, then 24 and 23 in day order. The publisher file confirms the inputs in [@fig:bee]. The dossier also questions group differences and residual degrees of freedom. Compare each with the original statistical output rather than treating the implied counts as observed enrollment.

### Cages, wells and independent units

**Methods.** Cage assignments and repeated technical wells may induce dependence. A count of wells is not a count of independently assigned cages. Identify the experimental unit for each outcome before fitting a model. For S2, establish what justifies pairing the taxon means.

### Missing time points and treatment effects

**S3 and Results.** The supporting table appears to cover fewer days than its caption describes. Group ordering, denominator degrees of freedom and the stated time points need a joint check. The dossier also raises multiple survival comparisons and the possibility of direct antibiotic effects independent of gut bacteria.

**Next check.** Start with the [publisher’s S1 table](https://doi.org/10.1371/journal.pone.0187505.s001). Request an observation map linking wells to individual bees and cages. Missing values, model-based errors and unequal weights can each break the simple identity.
