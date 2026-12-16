# Science Audit publication archive

[Visual summary](../manuscript/assets/visual-abstracts.pdf) · [Current manuscript](Science-Audit.pdf) · [Complete paper register](paper-register.pdf) · [Issue index](issues.csv) · [Article metadata and attribution](articles.json)

The first six pages map every screening decision and illustrate selected checks. Use the linked contents on page 7 or select a citation line on pages 5 and 6 to reach Results. The manuscript reviews 378 entries representing 377 distinct papers. The register covers all 2,000 empirical entries and keeps repeated papers in their respective cohorts. The two PDFs answer different questions. Consult the [selection rules](../explore.md) before drawing comparisons.

## Tracked material

| Files | Contents |
|---|---|
| [Full selection](all/papers.csv) and [counts](all/analysis.json) | DOI, title, journal, year, cohort, original rank, citations, review stage, tier and numerical level. |
| [Discordant selections](level3-minor/papers.csv) and [counts](level3-minor/analysis.json) | Four level-three signals that ended at minor L2. |
| [Minor L2](minor/papers.csv), [counts](minor/analysis.json) and [chart data](minor/contexts.json) | Complete tier with stage, text source, record digest and year-specific comparison. |
| [Comparison selections](comparisons/papers.csv) and [counts](comparisons/analysis.json) | Historical sample of thirty minor L2 papers per cohort in citation order with a recorded headline. |
| [Issues](issues.csv) | A row for each issue with section number, page, DOI, tier and archived copy when available. All 434 rows link to assessments. Use PDF page for the issue heading and Assessment page for the evidence. For supplementary checks, Inspected source points to the additional file and Article source retains the base URL. Minor L2 rows include the screening prompt and source field. |
| [Referral checks](rechecks.json) and [registration](registration.json) | Tier counts, selected conditional tests, time integration, pixel alignment and [primary observations](../referrals.json). |
| [Source checks](minor/verification.json) and [ledger](../fulltext.json) | Coverage, issue outcomes and selected probability calculations. Read the [version and locator guide](../fulltext.md). |
| [Source articles](sources/) | Unmodified publisher files stored by cohort and rank. |
| [History](history/) | Superseded initial, illustrated, case atlas, Results, expanded, year-standardized and earlier minor L2, source review and visual editions. Refer to the current edition for qualifications and corrections. |
| [Build record](build.json) and [checksums](manifest.json) | Source revision, renderer revision, validation results, input hashes, page counts, PDF metadata and SHA-256 digests. The manifest excludes itself. |

## Rights and provenance

The [article catalogue](articles.json) records each reviewed paper’s authors, journal, year, DOI, publisher link and bibliographic source. A non-null PDF entry identifies the exact archived version, source URL, license link, page count and checksum. The archive contains 168 source PDFs with Creative Commons attribution or public domain dedication notices checked in the article files. Respect any separately credited material, individual license conditions and the original authors’ attribution. Article copies retain their original notices. No publisher files were altered.

An empty PDF field means that no copy was included. Reasons include unavailable publisher downloads and unclear or more restrictive reuse terms. It says nothing about the paper’s quality or whether a copy might be obtained elsewhere. The source inventory covers the papers in Results. The full register supplies bibliographic metadata for the remaining records. Its DOI links can resolve to subsequent versions.

## Verify a checkout

After installing the locked dependencies from the repository root, run

```sh
uv run --no-sync python -m scripts.publication
```

This checks the two registers, issue bookmarks, source PDF hashes, metadata coverage, generated analysis tables and publication manifest offline. The template validation recorded in the build file applies to the render that produced the checked PDF.

## Update the edition

Commit reviewed manuscript, analysis and input changes first. Use the [pinned renderer setup](../manuscript/README.md). Run these commands from the repository root with a dedicated renderer checkout.

```sh
uv run --no-sync python scripts/supplement.py
bash scripts/manuscript.sh ../audit-renderer
uv run --no-sync python -m scripts.publication --refresh
uv run --no-sync python -m scripts.publication
git status --short docs/publication
```

Review and commit the changed publication files together. Transient renderer output stays ignored. Add attributable source copies under sources with a matching catalogue record. Maintain one record per reviewed rank and preserve each source file byte for byte. A successful build does not independently verify an allegation.
