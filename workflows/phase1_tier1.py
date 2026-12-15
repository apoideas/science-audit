"""Phase 1 Tier 1 Checkpointed Parallel Triple-Blind Full-Text Scientific Integrity Screening (115 Papers)."""

import json
from pathlib import Path

TIER1_SCHEMA = {
    "type": "object",
    "properties": {
        "opaque_id": {"type": "string"},
        "article_type": {
            "type": "string",
            "enum": ["original_empirical", "quantitative_meta_analysis", "review_or_other"],
        },
        "domain_scores": {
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
        "overall_evidence_level": {"type": "integer", "minimum": 0, "maximum": 3},
        "primary_issue_class": {
            "type": "string",
            "enum": ["clean", "minor_hygiene", "methodological_inaccuracy", "misconduct_indicator"],
        },
        "needs_tier2_deep_audit": {"type": "boolean"},
        "key_findings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "domain": {"type": "string"},
                    "severity": {"type": "integer", "minimum": 1, "maximum": 3},
                    "issue_type": {"type": "string"},
                    "summary": {"type": "string"},
                    "verbatim_quote": {"type": "string"},
                    "location": {"type": "string"},
                    "verification_needed": {"type": "string"},
                },
                "required": ["domain", "severity", "issue_type", "summary", "verbatim_quote", "location"],
            },
        },
        "summary_verdict": {"type": "string"},
    },
    "required": [
        "opaque_id",
        "article_type",
        "domain_scores",
        "overall_evidence_level",
        "primary_issue_class",
        "needs_tier2_deep_audit",
        "key_findings",
        "summary_verdict",
    ],
}

index_path = Path("data/phase1/tier1_inputs/index.json")
items = json.loads(index_path.read_text(encoding="utf-8"))

ckpt_dir = Path("reports/phase1/tier1_checkpoints")
ckpt_dir.mkdir(parents=True, exist_ok=True)

phase(f"Phase 1 Tier 1 Triple-Blind Full-Text Audit ({len(items)} Papers)")
log(f"Loaded {len(items)} triple-blind papers (P-001..P-{len(items):03d}); running resumable batches of 15...")


def build_prompt(item):
    oid = item["opaque_id"]
    pkt = item["packet_path"]
    txt = item["text_path"]
    chars = item["text_chars"]
    return f"""You are a rigorous, fair scientific integrity auditor specializing in entomology, ecology, molecular biology, and biostatistics.

Audit paper **{oid}** STRICTLY from its scientific content and deterministic forensics packet below.
**STRICT BLINDING RULE:** Do NOT search the web for this paper's title, authors, or retraction status! Judge purely on objective internal evidence.

Files to inspect with `read_file`:
1. Tier 0 v2 deterministic forensics packet: `{pkt}`
2. Zero-truncation blinded manuscript text ({chars:,} chars): `{txt}`

**Reading Instructions:**
- First read the entire Tier 0 v2 packet (`{pkt}`). Pay special attention to any GRIM/percentage-granularity failures, duplicate shuffled table rows, impossible post-hoc letters, synthetic constant-step tables, statcheck errors, Yates χ² on percentage cues, text-masked image copy-move or duplicate hits, raw Source Data anomalies, tortured phrases, dead NCBI accessions, or cited retractions.
- Then read the blinded manuscript text (`{txt}`) thoroughly using `read_file` across Abstract, Results, Tables, AND Methods / STAR Methods / Data Availability (for long papers, read multiple `StartLine`/`EndLine` ranges so Methods and Tables at the back of the paper are NOT missed!).

Evaluate all 6 domains on the 0–3 severity scale:
- **0 (Clean):** No material issue found.
- **1 (Minor Inaccuracy / Hygiene):** Small typos, minor reporting omissions, or standard "data upon request" that do not affect core results.
- **2 (Major Methodological / Analytical Error):** Clear pseudoreplication (e.g., insects in the same arena/cage/Petri dish treated as independent replicates), invalid statistical tests (e.g., Chi-square on continuous percentage means, part-whole tautologies), GRIM-impossible reported percentages/means, missing Abbott's correction or >20% control mortality in LC50 bioassays, severe arithmetic/table-vs-text contradictions, sample-size discrepancies, citing retracted works for core premises, or missing essential biological controls (e.g., dsRNA/RNAi controls, cryptic species confirmation).
- **3 (High-Confidence Integrity / Misconduct Indicator):** Multiple objective red flags or unmistakable fabrication signals: identical permuted numerical rows across unrelated assays, synthetic arithmetic step-progression tables, impossible post-hoc letters on nearly identical means, paper-mill tortured phrases ("quality articulation", "overlay change", etc.), unmistakable image duplication corroborated by Tier 0, impossible insect biology (e.g., reproducing immature larvae/nymphs, gravid mosquitoes on distilled water), dead/mismatched NCBI accessions, or systematically irrelevant citation blocks.

Be **strictly evidence-based and conservative**:
- Never invent issues to fill findings. If a paper is methodologically solid, score it Level 0 or 1 honestly!
- Every finding in `key_findings` MUST cite an exact `verbatim_quote` (copied directly from `{txt}` or `{pkt}`) and exact `location` (e.g., Page 4, Methods / Table 2).
- Set `needs_tier2_deep_audit: true` if `overall_evidence_level >= 2`, OR if Tier 0 flagged image copy-move/dups, GRIM/table/step-ramp anomalies, dead NCBI accessions, cited retractions, rawdata anomalies, or tortured phrases.

Call `finish` with the structured JSON result."""


BATCH_SIZE = 15
all_results = []
total_batches = (len(items) + BATCH_SIZE - 1) // BATCH_SIZE

for b_idx in range(total_batches):
    ckpt_file = ckpt_dir / f"batch_{b_idx + 1:02d}.json"
    if ckpt_file.exists():
        batch_res = json.loads(ckpt_file.read_text(encoding="utf-8"))
        log(f"Loaded cached checkpoint {ckpt_file.name} ({len(batch_res)} papers)")
        all_results.extend(batch_res)
        continue

    batch = items[b_idx * BATCH_SIZE : (b_idx + 1) * BATCH_SIZE]
    log(f"Running Tier 1 batch {b_idx + 1}/{total_batches} ({batch[0]['opaque_id']}..{batch[-1]['opaque_id']}, n={len(batch)})...")
    batch_res = await parallel(
        batch,
        lambda it: agent(
            build_prompt(it),
            schema=TIER1_SCHEMA,
            role=f"Tier 1 Blind {it['opaque_id']}",
            type_name="research",
            model="flash",
        ),
    )
    ckpt_file.write_text(json.dumps(batch_res, indent=2), encoding="utf-8")
    all_results.extend(batch_res)
    l3 = sum(1 for r in batch_res if r["overall_evidence_level"] == 3)
    l2 = sum(1 for r in batch_res if r["overall_evidence_level"] == 2)
    log(f"Saved {ckpt_file.name}: L3={l3}, L2={l2}, L0-1={len(batch_res) - l3 - l2}")

out_path = Path("reports/phase1/tier1_results.json")
out_path.write_text(json.dumps(all_results, indent=2), encoding="utf-8")
tot_l3 = sum(1 for r in all_results if r["overall_evidence_level"] == 3)
tot_l2 = sum(1 for r in all_results if r["overall_evidence_level"] == 2)
tot_t2 = sum(1 for r in all_results if r["needs_tier2_deep_audit"])
log(f"ALL TIER 1 COMPLETE ({len(all_results)} papers): L3={tot_l3}, L2={tot_l2}, L0-1={len(all_results) - tot_l3 - tot_l2}, routed_to_tier2={tot_t2}")
