# Supplementary paper register

[Open the register](publication/paper-register.pdf) · [Methods and results](manuscript/README.md)

The register preserves all 2,000 empirical entries in the two archived citation lists, including the four DOIs that appear once in each cohort. It excludes synthetic and retracted controls. The opening page links to both complete lists and the two minor L2 indexes. Each full entry gives its cohort rank, published title as recorded, journal, year, linked DOI, final tier and numerical evidence level.

| Section | First page | Entries |
|---|---:|---:|
| Entomology | 2 | 1,000 |
| Nature and Science | 86 | 1,000 |
| Entomology minor L2 index | 170 | 201 |
| Nature and Science minor L2 index | 179 | 112 |

Click a shortened title in either index to jump to its complete record. The indexes repeat selected entries for navigation only. The historical categories describe screening decisions. No new evaluations or inferences about intent are made here. The DOI links point to external records and may resolve to later versions.

## Build and verify

From the repository root, install the locked Python environment and run the commands below. The renderer uses PyMuPDF with DejaVu Sans from Matplotlib and reads the two local registry JSON files. It needs no network connection after installation.

```sh
uv sync --locked --python 3.12
uv run --no-sync python scripts/supplement.py
uv run --no-sync python scripts/supplement.py --check
```

The first Python command rewrites and verifies the tracked PDF. The second checks it in place. Both check full titles, publisher links, bounds and minor L2 page destinations. These checks establish consistency with the archived metadata. They cannot confirm publisher content or resolve a potential discrepancy. Review changes to the register and refresh the release metadata before committing.
