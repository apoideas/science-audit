"""Phase 1 Tier 2 Checkpointed Frontier Multimodal & Adversarial Skeptic Verification Workflow."""

import json
from pathlib import Path

TIER2_SCHEMA = {
    "type": "object",
    "properties": {
        "opaque_id": {"type": "string"},
        "routing_group": {"type": "string"},
        "final_evidence_level": {"type": "integer", "minimum": 0, "maximum": 3},
        "final_issue_class": {
            "type": "string",
            "enum": ["clean", "minor_hygiene", "methodological_inaccuracy", "misconduct_indicator"],
        },
        "final_domain_scores": {
            "type": "object",
            "properties": {
                "stats_numerical": {"type": "integer", "minimum": 0, "maximum": 3},
                "image_visual": {"type": "integer", "minimum": 0, "maximum": 3},
                "entomology_bio": {"type": "integer", "minimum": 0, "maximum": 3},
                "text_papermill": {"type": "integer", "minimum": 0, "maximum": 3},
                "citation_attribution": {"type": "integer", "minimum": 0, "maximum": 3},
                "metadata_reproducibility": {"type": "integer", "minimum": 0, "maximum": 3},
            },
            "required": [
                "stats_numerical",
                "image_visual",
                "entomology_bio",
                "text_papermill",
                "citation_attribution",
                "metadata_reproducibility",
            ],
        },
        "confirmed_findings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "domain": {"type": "string"},
                    "severity": {"type": "integer", "minimum": 1, "maximum": 3},
                    "headline": {"type": "string"},
                    "what_they_claimed": {"type": "string"},
                    "why_it_breaks": {"type": "string"},
                    "honest_error_vs_misconduct": {"type": "string"},
                    "verbatim_quote": {"type": "string"},
                    "location": {"type": "string"},
                    "verification_method": {"type": "string"},
                },
                "required": [
                    "domain",
                    "severity",
                    "headline",
                    "what_they_claimed",
                    "why_it_breaks",
                    "honest_error_vs_misconduct",
                    "verbatim_quote",
                    "location",
                    "verification_method",
                ],
            },
        },
        "refuted_false_positives": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "original_claim": {"type": "string"},
                    "refutation_reason": {"type": "string"},
                },
                "required": ["original_claim", "refutation_reason"],
            },
        },
        "executive_summary": {"type": "string"},
        "is_top_spotlight": {"type": "boolean"},
    },
    "required": [
        "opaque_id",
        "routing_group",
        "final_evidence_level",
        "final_issue_class",
        "final_domain_scores",
        "confirmed_findings",
        "refuted_false_positives",
        "executive_summary",
        "is_top_spotlight",
    ],
}

queue_data = json.loads(Path("reports/phase1/tier2_queue.json").read_text(encoding="utf-8"))
queue = queue_data["queue"]
t1_map = {r["opaque_id"]: r for r in json.loads(Path("reports/phase1/tier1_results.json").read_text(encoding="utf-8"))}

ckpt_dir = Path("reports/phase1/tier2_checkpoints")
ckpt_dir.mkdir(parents=True, exist_ok=True)

phase(f"Phase 1 Tier 2 Frontier Multimodal & Adversarial Skeptic Pass ({len(queue)} Papers)")
log(f"Adjudicating {len(queue)} papers (flagged={queue_data['flagged_count']}, 20% clean sample={queue_data['sampled_clean_count']}) in batches of 8...")


def build_prompt(q: dict) -> str:
    oid = q["opaque_id"]
    rg = q["routing_group"]
    t1 = t1_map.get(oid, {})
    t1_json = json.dumps(t1, indent=2)
    overlays = q.get("evidence_overlays") or []
    figs = q.get("staged_figures") or []

    visual_instr = ""
    if overlays:
        visual_instr += f"\n- **MANDATORY VISUAL CHECK (Tier 0 Image Overlays):** Inspect these SIFT/pHash match overlays with `read_file` to verify whether matches are genuine duplicated tissue/gels/photos OR benign text labels/identical background droplets/vector icons:\n  {overlays}"
    if figs and (overlays or t1.get("domain_scores", {}).get("image_visual", 0) >= 2):
        visual_instr += f"\n- **Staged Figure Panels (opaque filenames):** {figs[:8]}"

    if rg == "stratified_20pct_clean_audit":
        mission = (
            f"Paper **{oid}** passed initial Tier 1 screening as Level 0/1 and was randomly drawn into our mandatory **20% False-Negative Quality Audit**. "
            "Read the full blinded manuscript (especially Methods, Statistical Analysis, Tables, and Results) independently with a fresh expert eye to check whether Tier 1 MISSED any substantive Level 2 methodological/analytical error or Level 3 misconduct indicator. "
            "Do NOT manufacture flaws — if the paper truly holds up cleanly, confirm Level 0 or 1 honestly!"
        )
    else:
        mission = (
            f"Your job on paper **{oid}** is to **adversarially challenge every tentative Tier 0/1 flag**, verify every number, statistical test, biological claim, and image flag directly against the source text/figures, REFUTE any false positives or over-reach, and confirm ONLY rock-solid, objective, verifiable findings."
        )

    return f"""You are the Lead Adversarial Skeptic & Forensic Adjudicator for a rigorous entomology scientific integrity audit.

{mission}

**STRICT BLINDING RULE:** Do NOT search the web for this paper's title, authors, journal, or retraction status! Judge purely on objective internal evidence.

Files to inspect with `read_file`:
- Blinded manuscript text ({q['text_chars']:,} chars): `{q['text_path']}`
- Tier 0 v2 deterministic forensics packet: `{q['packet_path']}`{visual_instr}

Tier 1 tentative findings (for you to challenge or independently verify):
```json
{t1_json}
```

Adjudication Rubric (BE STRICT, FAIR, AND CONSERVATIVE — Error ≠ Fraud!):
- **Level 0 (Clean):** No material flaws survive Skeptic review.
- **Level 1 (Minor Inaccuracy / Hygiene):** Minor typos, small rounding quirks, or standard reporting omissions that do NOT affect core claims.
- **Level 2 (Major Methodological / Analytical Error):** Verifiable, substantive analytical/statistical/methodological errors (e.g., invalid Chi-square on continuous means, part-whole tautology, GRIM-impossible reported percentages contradicting integer counts, pseudoreplication inflating *n*, major text-vs-table contradictions, 100× p-value or 1000× scale-bar figure errors, missing Abbott's correction in LC50 bioassays). **Always clearly distinguish honest analytical error from misconduct!**
- **Level 3 (High-Confidence Integrity / Misconduct Indicator):** Assign ONLY when unmistakable, objective evidence survives Skeptic scrutiny: identical permuted Mean±SE tables across unrelated assays, synthetic arithmetic step-progression tables, impossible post-hoc letters on identical/near-identical means, visually confirmed pixel-exact photo/histology/gel duplication across treatments, unmistakable paper-mill tortured phrases, dead/fabricated NCBI accessions, biologically impossible controls (e.g., reproducing immature larvae, distilled-water gravid mosquitoes), or systematically fabricated/irrelevant citations.

For EVERY confirmed finding, write clear plain-English fields ready for a visual case-file report:
- `headline`: concise title (5–10 words)
- `what_they_claimed`: 1–2 plain-English sentences explaining what the authors claimed
- `why_it_breaks`: 2–3 plain-English sentences showing the exact mathematical, statistical, biological, or visual proof
- `honest_error_vs_misconduct`: 1 explicit sentence classifying honest error vs. misconduct indicator and why
- `verbatim_quote`, `location`, `verification_method`

Record every rejected or downgraded Tier 0/1 flag cleanly in `refuted_false_positives`!
Set `routing_group` to `"{rg}"` verbatim.
Set `is_top_spotlight: true` ONLY for the clearest, highest-impact, visually explainable discoveries.

Call `finish` with the adjudicated JSON."""


BATCH_SIZE = 10
all_results = []
total_batches = (len(queue) + BATCH_SIZE - 1) // BATCH_SIZE

for b_idx in range(total_batches):
    ckpt_file = ckpt_dir / f"batch_{b_idx + 1:02d}.json"
    if ckpt_file.exists():
        batch_res = json.loads(ckpt_file.read_text(encoding="utf-8"))
        log(f"Loaded cached Tier 2 checkpoint {ckpt_file.name} ({len(batch_res)} papers)")
        all_results.extend(batch_res)
        continue

    batch = queue[b_idx * BATCH_SIZE : (b_idx + 1) * BATCH_SIZE]
    log(f"Running Tier 2 Skeptic batch {b_idx + 1}/{total_batches} ({[x['opaque_id'] for x in batch]})...")
    batch_res = await parallel(
        batch,
        lambda q: agent(
            build_prompt(q),
            schema=TIER2_SCHEMA,
            role=f"Tier 2 Skeptic {q['opaque_id']}",
            type_name="research",
            model="inherit",
        ),
    )
    ckpt_file.write_text(json.dumps(batch_res, indent=2), encoding="utf-8")
    all_results.extend(batch_res)
    l3 = sum(1 for r in batch_res if r["final_evidence_level"] == 3)
    l2 = sum(1 for r in batch_res if r["final_evidence_level"] == 2)
    ref = sum(len(r["refuted_false_positives"]) for r in batch_res)
    log(f"Saved {ckpt_file.name}: FINAL L3={l3}, L2={l2}, L0-1={len(batch_res) - l3 - l2}, refuted_FPs={ref}")

out_path = Path("reports/phase1/tier2_adjudicated.json")
out_path.write_text(json.dumps(all_results, indent=2), encoding="utf-8")
tot_l3 = sum(1 for r in all_results if r["final_evidence_level"] == 3)
tot_l2 = sum(1 for r in all_results if r["final_evidence_level"] == 2)
tot_ref = sum(len(r["refuted_false_positives"]) for r in all_results)
log(f"ALL TIER 2 COMPLETE ({len(all_results)} papers): FINAL L3={tot_l3}, L2={tot_l2}, L0-1={len(all_results) - tot_l3 - tot_l2}, total_refuted_FPs={tot_ref}")
