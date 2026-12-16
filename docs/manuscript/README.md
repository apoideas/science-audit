# From screening signals to case review

**Tucker Chambers and Daniel Ari Friedman** · Unreleased methods manuscript

[Study scope](00_abstract.md) · [Decision fields](01_decisions.md) · [Cohorts and rank](02_cohorts.md) · [Controls](03_controls.md) · [Independent review](04_reuse.md) · [References](references.bib)

![Graphical abstract showing how 37 level-three signals split into 10 L3, 23 serious L2 and 4 minor L2 entries](assets/graphical-abstract.png)

## Data and figures

The [release summary](../summary.json) holds the counts behind the abstract, the cross-tabulation and the rank chart. Run `uv run --no-sync python scripts/figures.py` to regenerate the three images. The [worked example](../worked-example.json) comes from the original control text and a separate two-sided calculation in `scripts/worked_example.py`. The [figure registry](figures/figure_registry.json) supplies labels and alternatives for the two numbered figures. The cover uses the title-page settings in [manuscript metadata](config.yaml).

## Render and validate

Use a clean Git checkout of Science Audit and a dedicated, separate checkout of [the pinned Research Project Template source](https://github.com/docxology/template/tree/3eb31fe774097a36a3cef9d9e3ad386e1509669f). Install uv, Pandoc, XeLaTeX and BibTeX with the [template prerequisites](https://github.com/docxology/template/blob/3eb31fe774097a36a3cef9d9e3ad386e1509669f/docs/guides/startup-and-setup.md). From the Science Audit root run

```sh
uv sync --locked --python 3.12
git clone https://github.com/docxology/template.git ../audit-renderer
git -C ../audit-renderer checkout --detach 3eb31fe774097a36a3cef9d9e3ad386e1509669f
bash scripts/manuscript.sh ../audit-renderer
```

The script checks the snapshot, supplies computed facts to the evidence registry, installs the renderer's locked environment and temporarily registers this checkout under projects/working. It runs stages 03 and 04 with PDF enabled in [config.yaml](config.yaml). The renderer uses the physical directory name as the project name. For a checkout named science-audit inspect output/pdf/science-audit_combined.pdf, output/reports/validation_report.md and output/reports/rendered_provenance.json. Generated outputs stay outside Git. Commit new manuscript sources before relying on provenance. Do not reuse a renderer checkout that is serving another run.

## Print edition checks

The [layout check](../../scripts/check_manuscript.py) reads the rendered PDF with PyMuPDF and verifies cover metadata, page order, the two body figures, text bounds and body density. Pages 2–6 must each contain at least 300 body words and extend to 82% of the physical page height. The final page carries annotated sources. The script records the PDF hash and per-page measurements in `output/reports/page_checks.json`. Figure files record the SHA-256 of the input summary. A changed input requires figure regeneration and visual review.
