# Software and verification workflow

The release checker verifies the original exports. A separate configurable analysis reads the cohort paths and filters from a TOML file. It preserves the original ranks and reports both eligible and selected counts. A reader can therefore trace a selected paper back to the complete registry.

## A reproducible path through the package

| Task | Entry point | What to inspect |
|:---|:---|:---|
| Rebuild the counts | `ento_audit.release` | Counts, ranks, paired fields and donor overlap |
| Trace a decision | `registry.json` | DOI, cohort, final tier and last review stage |
| Locate the source claim | `l3_cases/INDEX.json` | Case folder and evidence file |
| Filter the records | `ento_audit.explore` | Selected rows, denominators and input hashes |
| Rebuild the paper | `scripts/manuscript.sh` | Evidence checks and provenance receipt |
: The release checker runs without a model or a network connection. The renderer uses the separately versioned Research Project Template [@template]. {#tbl:package}

As [@tbl:package] indicates, six dossiers include calculation scripts. Their scope varies. One compares the spread expected under a binomial model with possible sample spreads. Three identical counts give a sample standard deviation of zero even when the population variance is positive. A model expectation is therefore insufficient to establish a lower bound on the spread of an observed sample.

## What changed in the software

The revised pipeline checks that each sealed identifier has a screen, that queued reviews have decisions and that escalations reach the final stage. It reconstructs the seeded calibration sample before unblinding. It also binds cached responses to the prompt, files, schema and model selector. These checks protect subsequent runs. They cannot recover the original review sessions.

Masking deserves a separate test. The original code could try to remove a synthetic identifier from a donor article that contained only the donor DOI. The revision masks the donor DOI before insertion. Authors, affiliations, filenames and distinctive passages can still reveal identity. The public exports cannot establish what a reviewer recognized. A masking test should inspect the exact text, images and paths visible to the model before each run.

## How to measure performance in a future release

A study that verifies only flagged records risks selective verification bias [@begg]. A stronger design would draw a documented probability sample from every final tier, including clean records. Reviewers unaware of the original label would inspect primary files under a common rubric and record unresolved cases separately.

Before collecting results, specify the target discrepancy, sampling probabilities, adjudication procedure and handling of missing supplements. Publish the flow of eligible, examined and unresolved papers by tier. These proposals borrow reporting principles from diagnostic accuracy research [@stard]. They would help distinguish a missed discrepancy from a paper for which the evidence was unavailable.
