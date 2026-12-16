# From a screening question to a source check

The [ledger](fulltext.json) records one source and one assessment per issue for all 313 minor L2 screenings. The [issue index](publication/issues.csv) combines the printed section, manuscript page, original prompt, assessment, source URL and locator. A screening rank identifies a review event. E2 and M386 share an article and source digest.

## Inspection coverage

We searched by DOI, matched bibliographic metadata, retrieved available journal articles and repository copies, and inspected the text, tables or figure legends relevant to each prompt. Review was assisted by text extraction and targeted retrieval. The project does not claim a fresh blinded adjudication, a human reading of every line or access to all supplementary workbooks. Source checks leave the historical registries unchanged.

| Inspected material | Screenings | What to verify on reuse |
|---|---:|---|
| Published article PDF | 165 | Check corrections and supplement versions separately. |
| Repository text or copy | 135 | Includes 117 BioC texts, eight PMC HTML documents and ten other repository copies. Pagination and article versions can differ. |
| Preprint | 9 | Recheck the version of record before relying on panel or table numbers. |
| Accepted manuscript | 2 | Typesetting and online appendices may differ. |
| Article and targeted supplement | 1 | E935 links to the supplement. The article has a separate digest. |
| Supplement alone | 1 | E834 identifies the outcomes in Figure S6. The main-text references remain unresolved. |

The counts above describe the material used, including repeated screenings. The repository metadata can describe a deposited file as submitted even when it contains journal pagination. We preserve those original labels separately where available. E734 retains the registry preaccept DOI and the published DOI. For E600 the web reader exposed the accepted manuscript without a retained binary. The source has a page locator and no checksum. Empty fields mean the corresponding evidence is unavailable.

## Read an assessment

| Classification | Issues | Interpretation |
|---|---:|---|
| Reported | 158 | The review identifies a source observation pertinent to the question. |
| Qualified | 60 | Additional source evidence limits or changes the proposed interpretation. |
| Recomputed | 69 | A calculation was performed with specified inputs or assumptions. This includes agreements and disagreements. |
| Unresolved | 60 | The accessible evidence did not settle the specific question. |

These categories describe the action or evidential limit. They are unsuitable as a severity scale. For example, E496 has two identical rounded means with different but overlapping letter groups. Both share the letter c. A difference in the complete letter strings does not by itself show a contradiction. In M830 the two-sided exact binomial tail for at least 14 successes out of 15 under equal probabilities is twice the sum of 15 and 1 divided by 32,768. This gives 0.0009765625. The printed value is about one hundred times smaller. Both are below 0.001 under those assumptions.

## Resolve a source locator

1. Open the inspected source URL in the issue index. Follow the DOI separately for any later correction. Compare the SHA-256 digest with the recorded file if available. The [archive](publication/README.md) supplies a subset of the exact PDFs.
2. Count PDF pages starting at one, including repository covers. For BioC XML, count all direct passage children of the document from one, including references even when they are omitted from search text. The stored passage count excludes references. The last indexed passage can have a larger ordinal.
3. For PMC HTML, use the main article body and count h2, h3, h4, p, table and figcaption elements together in document order from one. Live HTML can change. Use the distinctive numbers or section names in the observation to confirm the match.
4. Recheck the surrounding context and any cited correction. A text extraction can flatten superscripts or transpose columns. Inspect the original rendering where a conclusion depends on a symbol, a unit or a panel boundary. For an alternate version preserve both locators and explain any difference.

## Reproduce the numerical checks

Run the following after the [offline setup](../README.md). The command validates ranks, DOI bindings, source metadata, ordered issues, locators and selected inputs. The [configuration](../configs/probabilities.toml) preserves trailing zeros in the statistics and probabilities.

```sh
uv run --no-sync python -m ento_audit.fulltext
uv run --no-sync python -m unittest discover -s tests
uv run --no-sync python -m scripts.publication
```

The [machine-readable report](publication/minor/verification.json) includes an executable subset of the recalculations. It covers 13 deliberately selected F tests across 11 articles. For a statistic rounded to the nearest last printed digit, the code evaluates the upper tail at each end of the rounding interval, holding both degrees of freedom fixed. It checks overlap with the printed probability interval and whether the two intervals stay on opposite sides of the configured threshold. It does not estimate a population error rate. A different test, an adjusted contrast or a mislabelled degree of freedom may explain a disagreement. The remaining arithmetic in the ledger is documented in the observations and is outside this automated subset.

To update an assessment, edit the corresponding issue in the ledger, preserve its prompt order, regenerate the [graphics and sections](explore.md#reproduce-the-minor-l2-figures-and-questions), check the overview totals and run the [publication build](publication/README.md). The figure digests cover the source observation and locator as well as its registry context.

The report's quantities index preserves numeric literals and machine-readable values from each source observation alongside the issue, locator and URL. This lets the template trace typeset quantities back to the ledger. The index is a transcription aid. Only the separate probability module independently recalculates the selected F tails.
