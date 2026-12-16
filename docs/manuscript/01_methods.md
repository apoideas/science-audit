# Study design

The Lean v3 pipeline combines automated checks, a first reading of shortened text and selective review of flagged papers. The published registries preserve decisions from these stages alongside bibliographic information. Our question concerns the final records available to a reader who has no access to the original model sessions [@release].

## Units and eligibility

We used the two registries at revision `aff9f9d`, retaining their 2006–2026 selection frame. We separated empirical entries from synthetic and retracted controls by cohort label before computing any rates. Within each empirical cohort we required a unique DOI after trimming whitespace and folding case, one occurrence of each rank from 1 through 1,000 and nonincreasing citation counts. Ties kept their released order. We joined the cohorts by DOI to measure overlap while preserving both decisions for each shared paper.

## Outcomes and reconciliation

We counted each entry once by final triage. Serious L2 denotes an analytical concern classified as serious by the pipeline. L3 denotes an indicator referred for scrutiny. The numerical evidence field provides a separate sensitivity analysis. For synthetic controls we evaluated two thresholds, L3 alone and either serious L2 or L3. Neither threshold determines whether the reviewer identified the particular injected defect.

We compared each CSV field with its JSON counterpart in row order, treating JSON null as an empty CSV field. We then linked L3 entries to the case indices, checked case identifiers, DOI and rank, and recalculated the stored SHA-256 digest of each evidence record after removing the digest field. The original writer uses two-space indentation, UTF-8 and insertion order. This tests internal consistency. Anyone who changes a record could also recompute its digest.
