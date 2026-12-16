# Verification protocol

## Check the release

Run the [quick start](../README.md) at the repository root. To check a separate export, pass `--root /path/to/audits` to the release module. It expects the two named releases in this repository. It prints JSON on success and exits nonzero on invalid input. The test suite also compares the output against [the checked-in snapshot](summary.json). Investigate differences before refreshing that snapshot.

| Field | Interpretation |
|---|---|
| cohort | Empirical group, synthetic_control or retracted_control |
| citation_rank | Rank within an empirical group, null for controls |
| cited_by_count | Recorded count at collection time, potentially different across cohorts |
| final_triage_tier | One of clean, minor_hygiene, L2_minor, L2_serious or L3_misconduct. The last is a review flag |
| final_evidence_level | Separate numerical assessment. Selecting 3 returns 33 and 4 empirical rows versus 9 and 1 by triage |
| adjudicated_by | Last recorded review stage |
| grants_summary | Reported funding information, subject to source verification |

CSV fields are compared in record order, with JSON null represented by an empty cell. Registry SHA-256 covers original JSON bytes. Case hashes cover UTF-8 JSON with two-space indentation, preserved key order and the digest field removed. Digests can detect drift relative to a trusted copy. They cannot authenticate publisher material.

## Evaluate a case

1. Locate the DOI in the cohort's L3 index. Read the dossier and evidence side by side. Separate each numerical assertion from its proposed explanation.
2. Obtain the article version and supplements through authorized channels. Check corrections. Record retrieval date, DOI, file digest and precise page, sheet, cell or panel.
3. Transcribe values independently. Check denominators, units, rounding, missing observations, paired versus independent samples, and whether an error bar is SD or SE. Recalculate before comparing with the supplied script.
4. Run a selected script with `uv run --no-sync python path/to/verify.py`. The examples at entomology ranks 523 and 701 illustrate statistical assumptions. Rank 962 tests a conditional bound. None reads the original publisher files.
5. Report the finding, alternatives, contradictory evidence and uncertainty. Use an unresolved outcome where evidence is unavailable. Submit a reproducible note as described in [AGENTS.md](../AGENTS.md). Avoid attributing intent from a numerical discrepancy.
