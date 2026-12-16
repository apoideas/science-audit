# Reading the Science Audit registries

**Tucker Chambers and Daniel Ari Friedman** · Unreleased methods manuscript

[Abstract](00_abstract.md) · [Study design](01_methods.md) · [Results](02_results.md) · [Interpretation and reuse](03_discussion.md) · [References](references.bib)

## Render and validate

Use a clean Git checkout of Science Audit and a dedicated, separate checkout of [docxology/template](https://github.com/docxology/template/tree/3eb31fe774097a36a3cef9d9e3ad386e1509669f). Install uv, Pandoc, XeLaTeX and BibTeX with the [template prerequisites](https://github.com/docxology/template/blob/3eb31fe774097a36a3cef9d9e3ad386e1509669f/docs/guides/startup-and-setup.md). From the Science Audit root run

```sh
uv sync --locked --python 3.12
git clone https://github.com/docxology/template.git ../audit-renderer
git -C ../audit-renderer checkout --detach 3eb31fe774097a36a3cef9d9e3ad386e1509669f
bash scripts/manuscript.sh ../audit-renderer
```

The script checks the snapshot, supplies computed facts to the evidence registry, installs the renderer's locked environment and temporarily registers this checkout under projects/working. It runs stages 03 and 04 with PDF enabled in [config.yaml](config.yaml). The renderer uses the physical directory name as the project name. For a checkout named science-audit inspect output/pdf/science-audit_combined.pdf, output/reports/validation_report.md and output/reports/rendered_provenance.json. Generated outputs stay outside Git. Commit new manuscript sources before relying on provenance. Do not reuse a renderer checkout that is serving another run.
