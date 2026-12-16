# Screening signals and final decisions

The registry stores a numerical evidence level and a categorical decision. The latter distinguishes minor from serious analytical concerns at L2. Only final L3 decisions enter the public case index. These fields describe different aspects of a review, and the software produces them differently depending on where review stops.

## Where the fields diverge

![Numerical evidence level by final triage for empirical entries. Teal marks corresponding levels, including both L2 categories. Orange marks level-three entries that received a lower final tier. Counts come from the released pairs of fields.](figures/levels.png){#fig:levels width=98% fig-alt="Level three includes 4 minor L2, 23 serious L2 and 10 L3 decisions."}

In the bottom row of [@fig:levels], 23 entries received serious L2 and four received minor L2. The remaining ten account for every L3 dossier. Reading down the serious L2 column answers a different question. Of the 55 entries in that category, 32 carried numerical level two and 23 carried level three. An analysis restricted to numerical level two would omit the latter group.

## The review path shapes the measured agreement

The initial screen uses shortened text and automated checks. A second stage, 2A, examines selected concerns and a sample of other entries. Stage 2B handles direct referrals and escalations. When a record ends at the initial screen, the unblinding code derives its numerical level from the tier. For later stages it reads the two fields separately [@release].

| Last stage | Entomology | Nature and Science | Combined | Final L3 |
|:---|---:|---:|---:|---:|
| Initial screen | 584 | 470 | 1,054 | 0 |
| Stage 2A | 348 | 485 | 833 | 0 |
| Stage 2B | 68 | 45 | 113 | 10 |
: Last recorded adjudicator. An entry escalated from 2A to 2B appears only in the last row. {#tbl:stage}

In [@tbl:stage], all 27 entries with numerical level three and an L2 decision ended at 2A. All ten L3 decisions ended at 2B. These are associations in the final export. Neither the sequence of provisional decisions nor a reason for any change can be read from this table. Agreement measured across the entire collection would partly reflect the software rule at the initial screen.

**Implication for reuse.** Choose the query before inspecting the cases. To reproduce the public referral list, select the final L3 category. To examine unresolved differences between fields, retain all level-three signals, stratify by the last stage and examine the underlying reasons for the L2 decisions.
