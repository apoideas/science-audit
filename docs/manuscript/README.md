# From screening signals to case review

**Tucker Chambers and Daniel Ari Friedman** · Unreleased methods manuscript

[Study scope](00_abstract.md) · [Decision fields](01_decisions.md) · [Cohorts and rank](02_cohorts.md) · [Controls](03_controls.md) · [Independent review](04_reuse.md) · [Year sensitivity](04_years.md) · [Results](05_atlas.md) · [Discussion](24_discussion.md) · [Case evidence](../atlas.md) · [Serious L2 register](16_register.md) · [References](references.bib)

[Six graphical abstracts](assets/visual-abstracts.pdf) · [Complete manuscript](../publication/Science-Audit.pdf)

![Cover showing the full distribution of screening decisions and scope of Results](assets/graphical-abstract.png)

## Reading and extending Results

Pages 1–6 summarize both cohorts, all reviewed tiers, issue status and worked examples. In the manuscript, select an author line on pages 5 or 6 to jump to that paper. The automatic table of contents on page 7 links to each opening section, the illustrated papers, the serious and minor L2 registers, the Discussion and the bibliography. The PDF outline includes each individual issue. The printed contents stays on one page by grouping the shorter reviews by citation rank.

Each paper starts with a second-level Markdown heading. Every identified issue has its own third-level heading and a separate account of the observation or proposed check. Keep the headings in the [finding index](../finding-index.json) in reading order. Add the citation inside the corresponding paper section. The renderer generates the section numbers. The layout check verifies all contents destinations, the full paper and issue bookmark hierarchy, and DOI links.

The [minor L2 guide](21_discordance.md) explains the charts. Edit [issue text](../minor-issues.json) and synchronize headings in the finding index. Rebuild the sections and graphics using the [analysis workflow](../explore.md). Each explicit page break starts another group of papers. The page checker verifies the figure count and bookmark targets separately for every group.

## Data and figures

The [release summary](../summary.json) holds the counts behind the abstract, the cross-tabulation and the rank chart. Run `uv run --no-sync python scripts/figures.py` to regenerate the graphical abstracts and four cohort graphics. Use `uv run --no-sync python scripts/abstracts.py` for the six-page PDF and its PNG cover alone. The title page includes the vector PDF directly. Preserve the page sequence and update the navigation targets if examples move. The [worked example](../worked-example.json) comes from the original control text and a separate two-sided calculation in `scripts/worked_example.py`. The [figure registry](figures/figure_registry.json) supplies labels and alternatives for all numbered figures. The cover uses the title-page settings in [manuscript metadata](config.yaml).

## Numbering and case figures

Use a stable label on each display, figure and table. See the [spread bound](13_cricket.md) for a proposition and a labelled equation, and the [guide](05_atlas.md) for a definition and reference table. The template assigns numbers in reading order. Refer to labels in the source so reordering updates the printed references.

Run the [atlas workflow](../atlas.md) when a case changes. The print build rejects stale case data, missing findings, duplicate labels and citation mismatches. Case graphics embed an additional digest of their individual inputs.

## Render and validate

Use a clean Git checkout of Science Audit and a dedicated, separate checkout of [the pinned Research Project Template source](https://github.com/docxology/template/tree/3eb31fe774097a36a3cef9d9e3ad386e1509669f). Install uv, Pandoc, XeLaTeX and BibTeX with the [template prerequisites](https://github.com/docxology/template/blob/3eb31fe774097a36a3cef9d9e3ad386e1509669f/docs/guides/startup-and-setup.md). From the Science Audit root run

```sh
uv sync --locked --python 3.12
git clone https://github.com/docxology/template.git ../audit-renderer
git -C ../audit-renderer checkout --detach 3eb31fe774097a36a3cef9d9e3ad386e1509669f
bash scripts/manuscript.sh ../audit-renderer
```

The script checks the snapshot, supplies computed facts to the evidence registry, installs the renderer's locked environment and temporarily registers this checkout under projects/working. It runs stages 03 and 04 with PDF enabled in [config.yaml](config.yaml). The renderer uses the physical directory name as the project name. For a checkout named science-audit inspect output/pdf/science-audit_combined.pdf, output/reports/validation_report.md and output/reports/rendered_provenance.json. Transient outputs stay outside Git. The [publication workflow](../publication/README.md) promotes validated PDFs, metadata and analysis exports into Git. Commit new manuscript sources before relying on provenance. Do not reuse a renderer checkout that is serving another run.

## Print edition checks

The [layout check](../../scripts/check_manuscript.py) reads the rendered PDF with PyMuPDF and verifies cover metadata, page order, every numbered body figure, text bounds and body density. The five study pages following the contents must each contain at least 300 body words and extend to the configured depth threshold in the checker. The bibliography follows the Discussion. The checker compares BibTeX entries and generated formal references with the source inventory. The script records the PDF hash and per-page measurements in `output/reports/page_checks.json`. Figures carry a digest of their summary or paper context. A changed input requires figure regeneration and visual review.
