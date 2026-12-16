# Configurable registry analysis

Use the offline explorer to ask which screened entries satisfy a documented selection rule. Use the [release checks](verification.md) separately to reconcile the original exports and case digests. The explorer does not retrieve papers, invoke models or reassess historical classifications.

## Reproduce the four selection profiles

From the repository root with the locked Python environment installed, run

```sh
uv run --no-sync python -m ento_audit.explore configs/all.toml --output output/analysis/all
uv run --no-sync python -m ento_audit.explore configs/level3-minor.toml --output output/analysis/level3-minor
uv run --no-sync python -m ento_audit.explore configs/minor.toml --output output/analysis/minor
uv run --no-sync python -m ento_audit.explore configs/comparisons.toml --output output/analysis/comparisons
```

The [full profile](../configs/all.toml) retains 2,000 empirical entries representing 1,996 distinct normalized DOIs. Four DOIs occur in both cohorts. The [minor L2 profile](../configs/level3-minor.toml) selects the four empirical entries at numerical level three with final minor L2 triage. E246, E632 and E876 come from entomology and M955 from the multidisciplinary cohort. The selected fraction is 4/2,000 across both cohorts and 4/37 within numerical level three. These are proportions of screening decisions. They cannot estimate an underlying prevalence of error.

The [comparison profile](../configs/comparisons.toml) selects minor L2 entries at numerical levels zero through two. Setting `require_headline = true` under `[filters]` requires text in `top_finding_headline` after trimming whitespace. The top-level `limit_per_cohort = 30` keeps up to thirty qualifying entries per cohort in ascending citation rank, after all filters. Omit the limit for all matches. Both settings leave the empirical denominator unchanged. These 60 entries plus the four level-three entries reproduce the earlier 64-entry selection. Availability of a headline and citation rank shape this descriptive comparison.

Each output directory contains two files. Running again replaces the same two names, so give each saved profile a separate directory.

| File | Interpretation |
|---|---|
| `analysis.json` | Effective plan, raw config and input SHA-256 digests, control exclusions, denominators, selected counts, normalized DOI overlap and the checksum of the CSV |
| `papers.csv` | Selected bibliographic records in configured cohort order, sorted by original rank within a cohort. The cohort alias and original label are separate fields. An empty selection yields a header alone. |

## Create a profile

Save this example beside the supplied TOML files. Registry paths resolve against the TOML file’s parent directory. Output paths resolve against the working directory.

```toml
block_width = 50
group_by = ["journal", "rank_block", "adjudicated_by"]

[cohorts]
E = "../audits/entomology_top1000_2006/registry.json"

[filters]
rank_min = 1
rank_max = 500
year_min = 2010
year_max = 2020
tiers = ["L2_serious", "L3_misconduct"]
levels = [2, 3]
```

Omit any unwanted filter. A list accepts any one of its values. Distinct filters apply jointly, including both endpoints for years and ranks. Allowed tiers are `clean`, `minor_hygiene`, `L2_minor`, `L2_serious` and `L3_misconduct`. Evidence levels are integers from zero through three.

Each grouping dimension produces a separate breakdown across all inputs. The available dimensions are `cohort`, `final_triage_tier`, `final_evidence_level`, `adjudicated_by`, `publication_year`, `rank_block` and `journal`. The default dimensions are cohort and final tier. Rank blocks start at one and use the original ranks. With a block width of 50, the value 51 covers ranks 51 through 100. The default width is 100. The explorer neither reranks papers after filtering nor resolves citation ties.

**Denominators.** Each group reports the original empirical row count, the count satisfying every filter and their ratio. Categories with no selected entries remain visible. To condition a denominator on another attribute, provide a restricted input registry or aggregate the exported rows independently. DOI overlap uses selected entries only. Duplicates across cohorts count separately in every row-level summary.

## Input contract and verification

Each cohort alias points to a JSON array containing one empirical cohort and optional controls. Use short alphanumeric aliases, with underscores and hyphens allowed after the first character. Entries marked `synthetic_control` or `retracted_control` must be unranked and are counted separately before any selection. All empirical rows must supply the fields below.

- Nonempty text in `cohort`, `title`, `journal`, `doi` and `adjudicated_by`.
- Positive integers in `citation_rank` and `publication_year`, plus a nonnegative integer in `cited_by_count`.
- A recognized `final_triage_tier` and integer `final_evidence_level`.

Additional registry fields are ignored. Ranks may be sparse. Ranks and normalized DOIs must each be unique within one registry. DOI normalization trims surrounding whitespace, lowercases text and removes a leading DOI label or DOI resolver URL. An identifier passing this syntax check may still refer to the wrong paper. The explorer rejects identical input files supplied twice, unknown configuration keys, reversed ranges, invalid types and malformed empirical records even when a filter would exclude them.

For reproducibility, preserve the TOML, source registries, software revision and both output files. The hashes bind exact file bytes. Before consuming an output pair, compare the digest of `papers.csv` with `papers_csv_sha256` in the report. Python callers can import `analyze(Path(...))` from `ento_audit.explore` to obtain a report and selected rows in memory, or call `write_analysis(config_path, output_path)` for the file pair.

## Compare cohorts after standardization

The [year analysis](standardized.json) groups by the original registry field `publication_year`. A bibliographic record can carry a different publication date. For example, E937 is dated 2017 in the registry and 2018 in the article catalogue. The calculation uses a common distribution of publication years. Each cohort contributes its empirical counts to the same pool. Only years represented in both cohorts receive weight. The percentage-point difference uses the order of the two aliases in the TOML file, with the second cohort subtracted from the first. Each year’s weight is proportional to the combined number of selected entries in that year.

```sh
uv run --no-sync python -m ento_audit.standardize configs/all.toml
uv run --no-sync python -m ento_audit.standardize configs/all.toml --by rank_block --tiers L2_serious
```

The default outcome combines serious L2 and L3. The command also accepts journal as a grouping field. Review the excluded counts before interpreting the comparison. If no group occurs in both cohorts the command stops. With one common group it omits the sensitivity range. Removing one group at a time and recalculating pooled weights measures sensitivity to those groups. This procedure cannot compensate for differential access to supporting data or establish a causal effect.

## Reproduce the minor L2 figures and questions

The [complete tier](../configs/minor.toml) selects by final decision alone. The 201 entomology and 112 multidisciplinary screenings contribute 347 questions. The 93 records available only through an executive summary all ended at the initial screen. The other 220 have a headline. Some summaries are truncated. Each editorial prompt is paired with a [source assessment](fulltext.md) that records the evidence and limitations.

Run from the repository root after setting up the manuscript dependencies.

```sh
mkdir -p output
uv run --no-sync python -m ento_audit.minor > output/minor.json
uv run --no-sync python -m ento_audit.fulltext > output/fulltext.json
uv run --no-sync python scripts/minor_figures.py
uv run --no-sync python scripts/minor_sections.py
uv run --no-sync python scripts/minor_sections.py --check
uv run --no-sync python scripts/atlas.py > output/atlas.json
```

Use `census(Path("configs/minor.toml"))` from `ento_audit.minor` with another profile for a separate analysis. Each median includes every ranked paper in the same registry cohort and year. The highlighted stage-by-level cell counts only selected entries. The record hash is over sorted JSON fields encoded as UTF-8. The [review copy](minor-issues.json) supplies ordered heading and prompt pairs. The [finding index](finding-index.json) binds these to ranks, citations, source fields and figures. The published sections require matching keys in both files. For a new selection, curate the prompts and references before regenerating the paper.

The [comparison register](atlas.md) preserves Henry et al. at E2 and M386. The rank and issue fields describe separate screening events. Use the normalized DOI for a count of unique publications.
