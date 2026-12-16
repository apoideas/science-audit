# Evidence behind the illustrated case review

[Results](manuscript/05_atlas.md) · [Discussion](manuscript/24_discussion.md) · [Finding index](finding-index.json) · [Figure inputs](case-data.json) · [Bibliography](manuscript/references.bib)

Results contains a subsection for each of 378 screening entries across 377 distinct DOIs. The ten illustrated profiles follow historical L3 referrals. The illustrated findings follow their archived evidence arrays. The shorter reviews include all 55 serious L2 records and all 313 minor L2 records. A matching value confirms a transcription or calculation only within the stated assumptions. The final paragraph specifies the records needed to resolve the question. The [source snapshot](https://github.com/apoideas/science-audit/tree/aff9f9d5899d762e793c4ad3a94af0bce1fc9370) preserves the original judgments.

## What was checked

| Profile | Location and comparison | Limit |
|---|---|---|
| [E307](manuscript/06_mao.md) | [Mao et al. supplement](https://static-content.springer.com/esm/art%3A10.1038%2Fncomms13925/MediaObjects/41467_2017_BFncomms13925_MOESM613_ESM.pdf), pp. 23 and 26. Five of seven mean and SD pairs match in Tables 2 and 5. | Sample identities remain unknown. |
| [E441](manuscript/07_resistance.md) | [Tong et al.](https://link.springer.com/content/pdf/10.1007/s10340-013-0505-y.pdf#page=9), Table 4, p. 607. Check the printed correlation and probability against the Pearson calculation. The eigenvalues use the archived lower triangle. | A common complete sample is a testable premise. |
| [E523](manuscript/08_interval.md) | [Perumalsamy et al.](https://link.springer.com/content/pdf/10.1186/s13071-015-0848-8.pdf), Table 3. Compare the estimate with both limits. | The text alone cannot identify the field to correct. |
| [E701](manuscript/09_silkworm.md) | [Tong et al. workbook](https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-022-33366-x/MediaObjects/41467_2022_33366_MOESM14_ESM.xlsx), Fig. 7b. Inspect the formulas in E4–E6 and H4–H6 before importing cached values. | Including derived means in the test is a counterfactual calculation. |
| [E807](manuscript/10_bee.md) | [Li et al. S1](https://doi.org/10.1371/journal.pone.0187505.s001). Compare all six printed counts with the squared SD to SE ratio. | The identity assumes an unweighted mean with independent observations. |
| [E944](manuscript/11_pollen.md) | [Bayram et al.](https://doi.org/10.1016/j.arabjc.2021.103004), p. 5. Compare the rendered Table 2 heading with its extracted text. The visible microgram prefix invalidates the archived thousandfold objection. | The separate dispersion check uses a rule fitted after seeing the table. |
| [E946](manuscript/12_plants.md) | [Chen et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC7109047/), captions to panels 3a and 5b. The diagram represents proposed correspondences. | The fitted transform transfers across the same panel. Genotype identities require original records. |
| [E962](manuscript/13_cricket.md) | [Bawa et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC7136006/), Table 4. Bound the vitamin B12 spread for the PB diet assuming three nonnegative measurements. | The definition of the uncertainty and the underlying observations matter. |
| [E997](manuscript/14_rice.md) | [Guo et al. workbook](https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-023-06197-z/MediaObjects/41586_2023_6197_MOESM12_ESM.xlsx), Fig. 5e. Compare the stored numbers in D11 and F11 as decimal strings. | The selected pair cannot estimate the frequency of matches. |
| [M869](manuscript/15_cold.md) | [Nguyen et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3371761/). The calculation uses the archived transcription of Supplementary Table 3. | All ten selected pairs agree with the supplement. The choice of comparator remains exploratory. |

## Coverage and publication updates

The [entomology](manuscript/16_register.md) and [multidisciplinary](manuscript/20_register.md) registers give a verification question for the principal recorded concern in each of 55 serious L2 entries. The [minor L2 extension](manuscript/21_discordance.md) identifies four remaining level-three entries within the full minor tier. The [entomology](manuscript/22_minor_ento.md) and [multidisciplinary](manuscript/23_minor_multi.md) sections follow cohort rank and contain 347 issue headings across 312 distinct articles. The [source ledger](fulltext.md) documents the material inspected, conditional checks and questions that remain open. The project retains all tiers in the [release analysis](summary.json). The paper also cites the Gill study when comparing cohorts.

The bibliography uses DOI metadata checked against [Crossref](https://api.crossref.org/works) in December 2026. To revisit a record, append its DOI to the works endpoint and inspect the title, date and update relations. For E715 we used [PubMed](https://pubmed.ncbi.nlm.nih.gov/29725219/). The register includes 26 notice links. For E240, the [publisher correction](https://doi.org/10.1371/journal.pone.0126043) changes the reported units. An update link alone does not resolve a screening question.

## Reproduce the figures

Run from the repository root after installing the [locked environment](manuscript/README.md).

```sh
uv run --no-sync python scripts/atlas.py
uv run --no-sync python scripts/case_figures.py --check
uv run --no-sync python scripts/case_figures.py > docs/case-data.json
```

The first command checks coverage, citation keys, DOI identity, finding labels and archived evidence digests. The second compares a fresh calculation with committed inputs. The third rewrites the case PNGs and their data. Review the changes before committing. The script reads literal data from historical verification programs without executing them. The plant mapping, vitamin inputs and rice values are transcribed constants. Offline checks cannot detect a mistake shared by a source and its transcription.

For E944, obtain the journal PDF and substitute its path below. The script checks the file hash, extracts numeric cells separately from the disputed heading, then scores each row under all three archived percentage patterns. It truncates the first column and rounds half up elsewhere at the displayed SD precision. Summing each row’s best score gives 149 of 154 detections. The [row scores](pollen-check.json) include nondetection rows. With only two decimals everywhere the count falls to 148 because one SD is printed as 1.226. This sensitivity is a reason to retain the exact rule.

```sh
uv run --no-sync python scripts/pollen.py /path/to/article.pdf | diff - docs/pollen-check.json
```

### SHA-256 fingerprints of selected source files

| Source | Digest |
|---|---|
| Mao supplement | `bafb1cdfb97f068212414d989d1d7cb7fbb0e39960914db258d3c9d371448de6` |
| Tong silkworm workbook | `6f951232ba07e7ee93e23e2f07141cc37a3c0599bdb96238dd8b304ee905ada2` |
| Bayram PDF | `e50780da3014c430897066abe391cb48c7fdf49f4c9e287ca46c6ec643eceae7` |
| Guo workbook | `1db9903a62bae7656e8738162f7ca1556da60d79ca7f36c291c4ffdb5b7b11db` |
