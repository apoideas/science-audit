# Science Audit

Science Audit publishes screening decisions for two cohorts of highly cited empirical papers selected from 2006–2026. Each cohort has 1,000 empirical entries. Four DOIs appear in both, giving **1,996 distinct DOIs**. A flag invites investigation. It cannot establish intent, fraud or the reliability of an entire paper.

[Read the essay: Bug Hunt](docs/index.html) · [Documentation](docs/README.md) · [Methods manuscript](docs/manuscript/README.md) · [Recomputed results](docs/summary.json) · [Review findings](docs/review.md)

## Publication and analysis

[Six graphical abstracts](docs/manuscript/assets/visual-abstracts.pdf) · [Read the manuscript](docs/publication/Science-Audit.pdf) · [Browse the complete paper register](docs/publication/paper-register.pdf) · [Explore the 2,000 records](docs/publication/all/papers.csv) · [Inspect PDF provenance](docs/publication/README.md)

The Results section contains 378 screening entries for 377 distinct papers and 434 issue headings. The [configurable explorer](docs/explore.md) reproduces the full registry, all [313 minor L2 entries](docs/publication/minor/papers.csv) and two narrower historical selections. The [issue index](docs/publication/issues.csv) links each paper to a numbered issue and a page in this edition. Each minor L2 figure pairs its screening context with the inspected version and issue locators. The [source review](docs/fulltext.md) covers 312 screenings with article text and one with supplementary material alone. We revisited all 60 open minor questions and resolved 42. The [referral ledger](docs/referrals.json) adds 87 issue assessments across all 55 serious L2 entries and ten L3 profiles. Across tiers, 145 issues include a conditional recalculation and 24 remain open. See the [methods and source guide](docs/fulltext.md) for the scope of each check. The [context data](docs/publication/minor/contexts.json) explain which registry field supplied the text. All 93 records without headlines ended at the initial screen. A headline filter would omit that entire stage.

## From screening signals to case review

The [methods paper by Tucker Chambers and Daniel Ari Friedman](docs/manuscript/README.md) examines why queries on numerical evidence and final triage produce different case lists. Its [illustrated atlas](docs/atlas.md) follows all ten L3 dossiers and gives each serious L2 entry a cited review question. See the [unit correction](docs/manuscript/11_pollen.md) before using the archived pollen case.

The [publication-year analysis](docs/standardized.json) compares the combined serious L2 and L3 percentages. The observed gap of 4.5 percentage points changes to 4.474 after both cohorts are weighted to the same distribution of shared years. These percentages describe screening outcomes in the selected lists.

![Of 37 empirical entries carrying numerical evidence level three, ten received L3 triage, 23 serious L2 and four minor L2.](docs/manuscript/assets/graphical-abstract.png)

## Published decisions

| Cohort | Recorded citations | Median | Serious L2 | L3 indicators | Explore |
|---|---:|---:|---:|---:|---|
| Entomology | 269,587 | 207.5 | 46 (4.6%) | 9 (0.9%) | [CSV](audits/entomology_top1000_2006/registry.csv) · [Dashboard](audits/entomology_top1000_2006/dashboard.html) · [Cases](audits/entomology_top1000_2006/l3_cases/INDEX.json) |
| Nature and Science | 2,350,420 | 1,627 | 9 (0.9%) | 1 (0.1%) | [CSV](audits/nature_science_top1000_2006/registry.csv) · [Dashboard](audits/nature_science_top1000_2006/dashboard.html) · [Cases](audits/nature_science_top1000_2006/l3_cases/INDEX.json) |

Counts use final triage and exclude 33 controls. Of 15 synthetic controls, 12 reached L3 and three reached serious L2. All matched the intended broad triage level across five repeated challenge types. The difference between cohorts is descriptive. Selection, availability of supporting data and repeated papers complicate comparisons. The [entomology](audits/entomology_top1000_2006/README.md) and [multidisciplinary](audits/nature_science_top1000_2006/README.md) reports and dashboards preserve historical interpretations. Read the [review notes](docs/review.md) before citing them.

## Reproduce the table

From the checkout root with Python 3.11 or newer, run the standard-library checker. No credentials, model or publisher files are needed.

```sh
PYTHONPATH=src python3 -m ento_audit.release
```

To install the locked dependencies and run the full offline regression suite, including six standalone calculations, use [uv](https://docs.astral.sh/uv/).

```sh
uv sync --locked --python 3.12
uv run --no-sync python -m unittest discover -s tests -v
```

The initial installation can require network access. Download the repository and open a dashboard locally for interactive use. See [verification](docs/verification.md) for the distinction between checking records, reproducing a calculation and reviewing primary evidence. For new cohorts see [the pipeline guide](docs/pipeline.md).

## Data credits

The original audits draw on [OpenAlex](https://openalex.org), [Crossref](https://www.crossref.org), [Europe PMC](https://europepmc.org) and [Retraction Watch](https://retractionwatch.com). Obtain original articles and supplements through authorized sources. Keep raw publisher files, private mappings, credentials and agent logs out of contributions.
