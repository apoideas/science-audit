## Guo et al. — Matching digits in a rice workbook

**E997** · [Publisher article](https://doi.org/10.1038/s41586-023-06197-z) · [Archived findings](https://github.com/apoideas/science-audit/blob/aff9f9d5899d762e793c4ad3a94af0bce1fc9370/audits/entomology_top1000_2006/l3_cases/09_rank997_nature_2023_s41586_023_06197_z/evidence.json)

The rice resistance study [@rice] provides expression measurements in spreadsheets. A string comparison can locate a pattern precisely even when its origin remains unknown.

![Two numeric cells from the source workbook for the original panel 5e. The highlighted suffix is shared after conversion to decimal strings. Digits are aligned from the right.](figures/rice.png){#fig:rice width=97% fig-alt="Two numeric cells from the source workbook for the original panel 5e."}

The two values in [@fig:rice] agree in their last nine digits. Those digits occupy different places after the decimal point. Equal suffixes therefore do not imply similar expression levels. The length depends on the representation chosen for the stored numbers.

### A shared suffix in two cells

**Source data.** The dossier reports several candidate matches across main panel 5e and extended panels 5h, 7j, 7k, 8e and 10c. We checked D11 and F11 in the publisher file for panel 5e. That pair establishes a common suffix. It does not establish how often the entire collection would produce matches under a realistic processing model. Preserve the original cell types, formulas and displayed precision for the other panels.

### Design disclosures and the expression test

**Methods and extended data.** The methods describe limits on randomization, blinding and sample-size planning. The dossier also questions an expression comparison in extended panel 5h. Reproduce that test using the original grouping, transformation and multiple-comparison procedure. Its validity cannot be inferred from a suffix in another sheet.

**Next check.** Define a match rule before searching the other sheets. Enumerate all eligible pairs and compare them with data processed by the same normalization and spreadsheet export. A reference distribution that ignores common denominators or shared precision would give a misleading probability.
