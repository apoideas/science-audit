#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd -P)
renderer=$(cd "${1:?Supply a dedicated template checkout}" && pwd -P)
revision=3eb31fe774097a36a3cef9d9e3ad386e1509669f
[[ $(git -C "$renderer" rev-parse HEAD) == "$revision" ]] || { echo "Expected template $revision" >&2; exit 1; }
cd "$root"
mkdir -p output/reports
summary=output/reports/registry_summary.json
uv run --no-sync python -m ento_audit.release > "$summary"
cmp docs/summary.json "$summary"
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
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project "$project"
