#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd -P)
renderer=$(cd "${1:?Supply a dedicated template checkout}" && pwd -P)
revision=3eb31fe774097a36a3cef9d9e3ad386e1509669f
[[ $(git -C "$renderer" rev-parse HEAD) == "$revision" ]] || { echo "Expected template $revision" >&2; exit 1; }
cd "$root"
mkdir -p output/reports
uv run --no-sync --python 3.12 python -c 'from scripts.publication import render_start; render_start()'
uv run --no-sync --python 3.12 python scripts/abstracts.py --check
uv run --no-sync --python 3.12 python scripts/minor_sections.py --check
uv run --no-sync --python 3.12 python -m ento_audit.minor > output/reports/minor.json
uv run --no-sync --python 3.12 python -m ento_audit.fulltext > output/reports/fulltext.json
uv run --no-sync --python 3.12 python -m ento_audit.rechecks > output/reports/rechecks.json
uv run --no-sync --python 3.12 python scripts/register.py docs/publication/sources/E946.pdf > output/reports/registration.json
summary=output/reports/registry_summary.json
uv run --no-sync --python 3.12 python -m ento_audit.release > "$summary"
cmp docs/summary.json "$summary"
uv run --no-sync --python 3.12 python scripts/worked_example.py > output/reports/worked_example.json
cmp docs/worked-example.json output/reports/worked_example.json
uv run --no-sync --python 3.12 python scripts/atlas.py > output/reports/atlas.json
uv run --no-sync --python 3.12 python scripts/case_figures.py --check > output/reports/case-data.json
cp docs/finding-index.json output/reports/
uv run --no-sync --python 3.12 python -m ento_audit.standardize configs/all.toml > output/reports/standardized.json
cmp docs/standardized.json output/reports/standardized.json
mkdir -p output/figures
cp docs/manuscript/figures/*.png docs/manuscript/figures/figure_registry.json output/figures/
cd "$renderer"
uv sync --locked
mkdir -p projects/working
project="working/${root##*/}"
link="projects/$project"
if [[ -e "$link" || -L "$link" ]]; then
    echo "Occupied renderer registration $link" >&2
    exit 1
fi
ln -s "$root" "$link"
trap 'if [[ $(readlink "$link") == "$root" ]]; then unlink "$link"; fi' EXIT
uv run --no-sync python scripts/pipeline/stage_03_render.py --project "$project"
(
    cd "$root"
    uv run --no-sync --python 3.12 python scripts/check_manuscript.py \
        "output/pdf/${root##*/}_combined.pdf" > output/reports/page_checks.json
    uv run --no-sync --python 3.12 python -c 'from scripts.publication import render_complete; render_complete()'
)
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project "$project"
(
    cd "$root"
    uv run --no-sync --python 3.12 python scripts/check_manuscript.py --verify-manifest
)
