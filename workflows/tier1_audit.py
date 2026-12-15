"""Antigravity dynamic workflow: Tier 1 parallel blinded scientific integrity screening across all 20 Phase 0 papers."""

import json
from pathlib import Path

TIER1_SCHEMA = {
    "type": "object",
    "properties": {
        "paper_id": {"type": "string"},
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
        "paper_id",
        "article_type",
        "domain_scores",
        "overall_evidence_level",
        "primary_issue_class",
        "needs_tier2_deep_audit",
        "key_findings",
        "summary_verdict",
    ],
}

index_path = Path("data/tier1_inputs/index.json")
items = json.loads(index_path.read_text(encoding="utf-8"))

phase("Tier 1 Parallel Blinded Audit (20 Papers)")
log(f"Launching {len(items)} parallel blinded Tier 1 screening agents...")

def build_prompt(item):
    pid = item["paper_id"]
    pkt = item["packet_path"]
    txt = item["text_path"]
    return f"""You are a rigorous, fair scientific integrity auditor specializing in entomology, ecology, molecular biology, and biostatistics.

Audit paper **{pid}** STRICTLY based on the scientific content and deterministic evidence in these two files (do NOT search the web for whether this paper was retracted — remain strictly blinded to external retraction status):
1. Tier 0 deterministic forensics packet: `{pkt}`
2. Blinded extracted manuscript text: `{txt}`

Read both files carefully using `read_file` (read the manuscript text in full chunks covering Abstract, Methods, Results, Tables, Figures, and Data Availability — do not rely only on grep).

Evaluate all 6 domains on a 0–3 severity scale:
- **0 (Clean):** No material issue found.
- **1 (Minor Inaccuracy / Hygiene):** Small typos, non-decision-changing reporting omissions, minor clarity gaps, or "data upon request" without mandatory open-data violation.
- **2 (Major Methodological / Analytical Error):** Clear pseudoreplication (e.g., insects in the same Petri dish/cage treated as independent replicates), missing Abbott's correction / >20% control mortality in LC50 bioassays, severe statistical-model mismatch, arithmetic/table-vs-text contradictions, sample-size mismatches, unjustified conclusions overstating data, citing retracted works for core premises, or missing critical controls (e.g., RNAi/dsRNA controls, cryptic-species ID).
- **3 (High-Confidence Integrity / Misconduct Indicator):** Tortured/synonym-spun phrases (paper-mill signature), impossible numbers/stats (GRIM or extreme math contradictions), probable image duplication/manipulation corroborated by Tier 0 visual matches, fabricated/nonsensical methods or unacknowledged LLM boilerplate, impossible biogeography/biology, or major data anomalies.

Be **strictly evidence-based and conservative**:
- Never invent issues to fill findings. If a landmark paper is methodologically solid, score it Level 0 or 1 honestly!
- Every finding in `key_findings` MUST cite an exact `verbatim_quote` (copied directly from the text or Tier 0 packet) and exact `location` (e.g., Page 4, Methods / Table 2).
- Set `needs_tier2_deep_audit: true` if overall_evidence_level >= 2, OR if Tier 0 flagged photographic image matches / rawdata anomalies / cited retractions / tortured phrases that warrant multimodal visual or code verification.

Call `finish` with the structured JSON result."""

# Run in 2 batches of 10 to stay well under burst limits
results = []
for batch_idx in range(0, len(items), 10):
    batch = items[batch_idx : batch_idx + 10]
    log(f"Running batch {batch_idx // 10 + 1} ({len(batch)} papers)...")
    batch_res = await parallel(
        batch,
        lambda it: agent(
            build_prompt(it),
            schema=TIER1_SCHEMA,
            role=f"Tier 1 Audit {it['paper_id']}",
            type_name="research",
            model="flash",
        ),
    )
    results.extend(batch_res)

out_path = Path("reports/tier1_results.json")
out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
log(f"Saved {len(results)} Tier 1 audit results to {out_path}")
for r in results:
    log(f"  {r['paper_id']} | L{r['overall_evidence_level']} | {r['primary_issue_class']:25s} | tier2={r['needs_tier2_deep_audit']} | {r['summary_verdict'][:90]}")
