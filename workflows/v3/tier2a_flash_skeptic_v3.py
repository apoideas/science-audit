"""v3 Tier 2A Cheap Flash Skeptic (Adjudicates L2_serious + Routine Tier 0 Alerts + 5% Clean Calibration).

Saves ~80% of Pro/Neon weekly quota by verifying/pruning L2_serious papers on Flash first,
and escalating (`escalate_to_pro_l3: true`) ANY paper where deeper inspection reveals an L3 misconduct indicator!
"""

import asyncio
import json
from pathlib import Path
from ento_audit.v3.integrity import checked_result, checkpoint_path

OUT_DIR = Path((args or {}).get("out_dir", "reports/v3/gordon_lab"))
CONCURRENCY = int((args or {}).get("concurrency", 20))

TIER2A_SCHEMA = {
    "type": "object",
    "properties": {
        "opaque_id": {"type": "string"},
        "routing_group": {"type": "string"},
        "escalate_to_pro_l3": {"type": "boolean"},
        "escalation_reason": {"type": "string"},
        "final_triage_tier": {"type": "string", "enum": ["clean", "minor_hygiene", "L2_minor", "L2_serious", "L3_misconduct"]},
        "final_evidence_level": {"type": "integer", "minimum": 0, "maximum": 3},
        "confirmed_findings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "domain": {"type": "string"},
                    "severity": {"type": "integer", "minimum": 1, "maximum": 3},
                    "headline": {"type": "string"},
                    "plain_english_method_explainer": {"type": "string"},
                    "what_they_claimed": {"type": "string"},
                    "why_it_breaks": {"type": "string"},
                    "what_violation_implies": {"type": "string"},
                    "honest_error_vs_misconduct": {"type": "string"},
                    "verbatim_quote": {"type": "string"},
                    "location": {"type": "string"},
                    "verification_method": {"type": "string"},
                },
                "required": ["domain", "severity", "headline", "plain_english_method_explainer", "what_they_claimed", "why_it_breaks", "what_violation_implies", "honest_error_vs_misconduct", "verbatim_quote", "location", "verification_method"],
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
    "required": ["opaque_id", "routing_group", "escalate_to_pro_l3", "escalation_reason", "final_triage_tier", "final_evidence_level", "confirmed_findings", "refuted_false_positives", "executive_summary", "is_top_spotlight"],
}

q_doc = json.loads((OUT_DIR / "tier2_queue.json").read_text(encoding="utf-8"))
queue_2a = q_doc["queue_2a_flash"]
t1_map = {r["opaque_id"]: r for r in json.loads((OUT_DIR / "tier1_results.json").read_text(encoding="utf-8"))}

ckpt_dir = OUT_DIR / "tier2a_per_paper"
ckpt_dir.mkdir(parents=True, exist_ok=True)

phase(f"v3 Tier 2A Flash Skeptic ({len(queue_2a)} L2/Tier0/Clean Papers, {CONCURRENCY}x Concurrency)")


def build_prompt(q: dict) -> str:
    oid = q["opaque_id"]
    t1 = t1_map.get(oid, {})
    t0_pkt = json.loads(Path(q["packet_path"]).read_text(encoding="utf-8"))
    t0_brief = json.dumps({
        "tier0_flags": t0_pkt.get("tier0_flags", []),
        "v4_flags": t0_pkt.get("v4_flags", []),
        "flat_cv_sd_templates": t0_pkt.get("flat_cv_sd_templates", [])[:3],
        "non_psd_excel_matrices": t0_pkt.get("non_psd_excel_matrices", [])[:3],
        "subpanel_photo_duplicates": t0_pkt.get("subpanel_photo_duplicates", [])[:3],
        "self_citation_stuffing": t0_pkt.get("self_citation_stuffing", [])[:2],
        "tortured_phrases": t0_pkt.get("tortured_phrases", [])[:4],
    }, indent=1, default=str)[:3000]
    figs_note = f"Flagged figures available (read ONLY if needed): {q['selective_figures']}" if q.get("selective_figures") else "No figures flagged."
    return f"""You are an Adversarial Forensic Skeptic auditing anonymized paper **{oid}** (routing: `{q['routing_group']}`).
**STRICT BLINDING:** Do NOT search the web for this paper.
Your job: actively try to **DISPROVE** tentative Tier 1 / Tier 0 flags by checking the exact manuscript text (`{q['text_path']}`) and arithmetic!
- Refute any false alarm honestly in `refuted_false_positives`.
- If a confirmed issue is an honest conclusion-reversing or 10×–1,000× analytical/unit/coding error, classify as `L2_serious` (Error ≠ Fraud) and write crisp, jargon-free plain-English explanations (spell out every abbreviation like ANOVA, SD, SE, p-value, R²).
- If you discover ANY unmistakable **Level 3 misconduct indicator** (synthetic SD template, digit-splicing, photo duplication, fabricated table, impossible matrix, extreme citation stuffing, AI leak), set `escalate_to_pro_l3 = true` and `final_triage_tier = "L3_misconduct"` so our Pro Tier 2B Skeptic performs final deep verification!
- If the paper is clean or only `L2_minor`, keep `confirmed_findings` concise (do not waste tokens writing long prose for minor/refuted items).

### Tier 0 v4 Summary:
```json
{t0_brief}
```

### Tier 1 Tentative Findings:
```json
{json.dumps(t1, indent=1)[:3500]}
```

{figs_note}
Call `finish` with the structured JSON."""


sem = asyncio.Semaphore(CONCURRENCY)
done = 0


async def run_one(q):
    global done
    oid = q["opaque_id"]
    prompt = build_prompt(q)
    ck = checkpoint_path(ckpt_dir, q, prompt, TIER2A_SCHEMA, "flash")
    if ck.exists():
        done += 1
        return checked_result(json.loads(ck.read_text(encoding="utf-8")), oid)
    async with sem:
        last_err = None
        for _ in range(2):
            try:
                res = await agent(
                    prompt,
                    schema=TIER2A_SCHEMA,
                    role=f"v3 T2A {oid}",
                    type_name="research",
                    model="flash",
                )
                checked_result(res, oid)
                ck.write_text(json.dumps(res, indent=2), encoding="utf-8")
                done += 1
                if done % 10 == 0 or done == len(queue_2a):
                    log(f"Progress: {done}/{len(queue_2a)} Tier 2A Flash done (last={oid}: {res['final_triage_tier']}, escalate={res['escalate_to_pro_l3']})")
                return res
            except Exception as e:
                last_err = e
                await asyncio.sleep(2)
        raise last_err


all_res = await parallel(queue_2a, run_one) if queue_2a else []
(OUT_DIR / "tier2a_adjudicated.json").write_text(json.dumps(all_res, indent=2), encoding="utf-8")
esc = sum(1 for r in all_res if r.get("escalate_to_pro_l3") or r.get("final_triage_tier") == "L3_misconduct")
l2s = sum(1 for r in all_res if r.get("final_triage_tier") == "L2_serious")
log(f"v3 TIER 2A COMPLETE ({len(all_res)} papers on Flash): escalated_to_Pro_L3={esc}, L2_serious={l2s}, downgraded={len(all_res)-esc-l2s}")
