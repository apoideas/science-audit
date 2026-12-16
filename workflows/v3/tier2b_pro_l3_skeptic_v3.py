"""v3 Tier 2B Pro/Neon L3-Only Deep Multimodal Skeptic (~80-85% Less Pro Quota!).

Runs ONLY on:
1. Tier 1 L3_misconduct candidates
2. Papers escalated to L3 by Tier 2A Flash Skeptic
3. High-precision v4 image/matrix/digit-splicing alerts
Uses selective vision (ONLY flagged figures) and produces crisp, zero-jargon plain-English explainers.
"""

import asyncio
import json
from pathlib import Path
from ento_audit.v3.integrity import checked_result, checkpoint_path

OUT_DIR = Path((args or {}).get("out_dir", "reports/v3/gordon_lab"))
CONCURRENCY = int((args or {}).get("concurrency", 10))

TIER2B_SCHEMA = {
    "type": "object",
    "properties": {
        "opaque_id": {"type": "string"},
        "routing_group": {"type": "string"},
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
    "required": ["opaque_id", "routing_group", "final_triage_tier", "final_evidence_level", "confirmed_findings", "refuted_false_positives", "executive_summary", "is_top_spotlight"],
}

q_doc = json.loads((OUT_DIR / "tier2_queue.json").read_text(encoding="utf-8"))
t1_map = {r["opaque_id"]: r for r in json.loads((OUT_DIR / "tier1_results.json").read_text(encoding="utf-8"))}
t2a_path = OUT_DIR / "tier2a_adjudicated.json"
t2a_list = json.loads(t2a_path.read_text(encoding="utf-8")) if t2a_path.exists() else []
t2a_map = {r["opaque_id"]: r for r in t2a_list}

# Combine initial Pro L3 queue + any papers escalated by Tier 2A Flash!
queue_2b_map = {q["opaque_id"]: q for q in q_doc["queue_2b_pro"]}
q2a_lookup = {q["opaque_id"]: q for q in q_doc["queue_2a_flash"]}
for r in t2a_list:
    if (r.get("escalate_to_pro_l3") or r.get("final_triage_tier") == "L3_misconduct") and r["opaque_id"] not in queue_2b_map:
        if r["opaque_id"] in q2a_lookup:
            item = dict(q2a_lookup[r["opaque_id"]])
            item["routing_group"] = "escalated_from_tier2a_flash"
            queue_2b_map[r["opaque_id"]] = item

queue_2b = sorted(queue_2b_map.values(), key=lambda x: x["opaque_id"])
ckpt_dir = OUT_DIR / "tier2b_per_paper"
ckpt_dir.mkdir(parents=True, exist_ok=True)

phase(f"v3 Tier 2B Pro L3-Only Deep Skeptic ({len(queue_2b)} Focused Papers, {CONCURRENCY}x Concurrency)")


def build_prompt(q: dict) -> str:
    oid = q["opaque_id"]
    t1 = t1_map.get(oid, {})
    t2a = t2a_map.get(oid)
    t0_pkt = json.loads(Path(q["packet_path"]).read_text(encoding="utf-8"))
    t0_brief = json.dumps({
        "tier0_flags": t0_pkt.get("tier0_flags", []),
        "v4_flags": t0_pkt.get("v4_flags", []),
        "flat_cv_sd_templates": t0_pkt.get("flat_cv_sd_templates", [])[:4],
        "non_psd_excel_matrices": t0_pkt.get("non_psd_excel_matrices", [])[:4],
        "excel_digit_splicing": t0_pkt.get("excel_digit_splicing", [])[:4],
        "subpanel_photo_duplicates": t0_pkt.get("subpanel_photo_duplicates", [])[:4],
        "self_citation_stuffing": t0_pkt.get("self_citation_stuffing", [])[:2],
        "llm_template_leaks": t0_pkt.get("llm_template_leaks", [])[:2],
    }, indent=1, default=str)[:3500]
    sel_figs = q.get("selective_figures", [])
    fig_block = f"### Selective Flagged Figures (inspect via `read_file` ONLY for visual claims):\n{json.dumps(sel_figs, indent=1)}" if sel_figs else "No figures flagged for visual inspection."
    t2a_block = f"### Tier 2A Flash Escalation Notes:\n```json\n{json.dumps(t2a, indent=1)[:2500]}\n```" if t2a else ""
    return f"""You are the Senior Adversarial Forensic Skeptic (Pro/Frontier Tier 2B) adjudicating anonymized paper **{oid}** (`{q['routing_group']}`).
**STRICT BLINDING:** Do NOT search the web for this paper's title, authors, or lab.

1. Read the relevant sections of the full blinded manuscript (`{q['text_path']}`) and inspect ONLY the flagged figures below if relevant.
2. Actively try to **DISPROVE** every tentative L3/L2 claim! Distinguish **Level 3 Misconduct Indicators** sharply from **Level 2 Serious Honest Errors (Error ≠ Fraud)** and refute false alarms in `refuted_false_positives`.
3. For every confirmed Level 3 or Level 2 Serious finding, write a **crisp, deep layman's explanation** (`plain_english_method_explainer`) assuming ZERO prior knowledge of statistics, abbreviations (spell out ANOVA, SD, SE, CI, R², p-value, etc.), or lab assays.

### Tier 0 v4 Forensics:
```json
{t0_brief}
```

### Tier 1 Summary:
```json
{json.dumps(t1, indent=1)[:3000]}
```
{t2a_block}
{fig_block}

Call `finish` with the structured JSON."""


sem = asyncio.Semaphore(CONCURRENCY)
done = 0


async def run_one(q):
    global done
    oid = q["opaque_id"]
    prompt = build_prompt(q)
    ck = checkpoint_path(ckpt_dir, q, prompt, TIER2B_SCHEMA, "inherit")
    if ck.exists():
        done += 1
        return checked_result(json.loads(ck.read_text(encoding="utf-8")), oid)
    async with sem:
        last_err = None
        for _ in range(2):
            try:
                res = await agent(
                    prompt,
                    schema=TIER2B_SCHEMA,
                    role=f"v3 T2B Pro {oid}",
                    type_name="research",
                    model="inherit",
                )
                checked_result(res, oid)
                ck.write_text(json.dumps(res, indent=2), encoding="utf-8")
                done += 1
                log(f"Progress: {done}/{len(queue_2b)} Tier 2B Pro done (last={oid}: {res['final_triage_tier']})")
                return res
            except Exception as e:
                last_err = e
                await asyncio.sleep(2)
        raise last_err


all_res = await parallel(queue_2b, run_one) if queue_2b else []
(OUT_DIR / "tier2b_adjudicated.json").write_text(json.dumps(all_res, indent=2), encoding="utf-8")
l3 = sum(1 for r in all_res if r.get("final_triage_tier") == "L3_misconduct")
l2s = sum(1 for r in all_res if r.get("final_triage_tier") == "L2_serious")
log(f"v3 TIER 2B PRO COMPLETE ({len(all_res)} papers): FINAL L3={l3}, L2_serious={l2s}, downgraded={len(all_res)-l3-l2s}")
