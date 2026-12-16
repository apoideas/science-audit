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

## Recompute the extended analysis

The summary has one object per cohort and a pooled object. Within a cohort, `by_level` and `by_stage` are sparse cross-tabulations keyed by the numerical evidence field and last recorded review stage, respectively. An absent cell means zero. `rank_blocks` preserves the published order, with `split_tie` true when the next entry shares the cutoff's citation count.

The synthetic identifier has the form `SYNTH/kind/donor-doi`. Split only twice because DOIs contain slashes. The [analysis module](../src/ento_audit/analysis.py) compares each kind with the intended level from the original [injection function](https://github.com/apoideas/science-audit/blob/aff9f9d5899d762e793c4ad3a94af0bce1fc9370/src/ento_audit/phase1_gate_and_lock.py#L115-L172). The summary counts agreement by final decision and by evidence level separately. Use `uv run --no-sync python scripts/worked_example.py` to recalculate the example directly from the injected passage.
