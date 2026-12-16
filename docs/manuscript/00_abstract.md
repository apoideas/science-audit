# Study scope and reproducibility

**Abstract.** Science Audit uses L2 for analytical concerns and L3 for indicators that warrant case review. Neither category establishes intent. We asked whether a numerical score could recover the case list for two cohorts of highly cited research, one in entomology and one drawn from *Nature* and *Science*. Of 37 empirical entries assigned numerical evidence level three, ten received final L3 triage. The other 27 received L2 decisions. A query on the numerical field alone would therefore return a substantially different case series.

We reconciled the public exports, reconstructed the decision counts and compared synthetic controls with their intended outcomes. The 2,000 empirical entries represent 1,996 distinct digital object identifiers (DOIs). All 15 synthetic entries matched their intended broad triage level, across five repeated challenges. Our illustrated review of ten dossiers identifies a unit objection that disappears on inspection of the printed page. Detection accuracy for naturally occurring errors remains unknown.

## The unit of analysis

We studied the two Science Audit releases at revision `aff9f9d` [@release]. An entry is a paper as screened within one cohort. The same paper can appear in both cohorts with different ranks, citation counts or decisions. We retained those entries for cohort comparisons and used normalized DOIs to investigate overlap. No paper was assigned a new verdict.

| Public material | Reproducible observation | Remaining question |
|:---|:---|:---|
| Registry exports | Identical fields across CSV and JSON | Were all eligible papers retrieved? |
| Review metadata | Last recorded stage and final tier | What did earlier reviewers decide? |
| Case index | Link from final L3 decision to dossier | Does the source support the claim? |
| Synthetic controls | Agreement with a coded target | Would a natural defect be detected? |
: Scope of verification. Each row identifies a different claim a reader might try to reproduce. {#tbl:scope}

## Reconciliation before interpretation

For [@tbl:scope], the checker compared all 2,033 records in order, reading a blank CSV cell as an empty string when the corresponding JSON value was null. It separated 33 controls by cohort label, checked rank continuity and required unique DOIs within each empirical cohort. It also verified the ten case digests and matched each dossier to a DOI and rank.

A match between files establishes that the same information survived export. It cannot detect an error shared by both versions. For example, a transcription mistake made before export could survive every comparison. A digest similarly detects a change relative to a trusted record, but cannot authenticate the original publisher material.

This is a computational reproducibility study in the sense described by the National Academies [@nas]. It uses the same records and a new analysis of them. Independently replicating an underlying experiment would require new observations. Even a narrower review of a published discrepancy would require the relevant article, table or workbook.
