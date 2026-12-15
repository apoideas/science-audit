"""v2 Tier 2 Sliding-Window Frontier Multimodal & Adversarial Skeptic Pass (15x concurrency, per-paper atomic checkpoints, deep layman explainers)."""

import asyncio
import json
from pathlib import Path

WAVE = int((args or {}).get("wave", 1))
CONCURRENCY = int((args or {}).get("concurrency", 20))

TIER2_V2_SCHEMA = {
    "type": "object",
    "properties": {
        "opaque_id": {"type": "string"},
        "routing_group": {"type": "string"},
        "final_triage_tier": {
            "type": "string",
            "enum": ["clean", "minor_hygiene", "L2_minor", "L2_serious", "L3_misconduct"],
        },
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
                "required": [
                    "domain",
                    "severity",
                    "headline",
                    "plain_english_method_explainer",
                    "what_they_claimed",
                    "why_it_breaks",
                    "what_violation_implies",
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
        "final_triage_tier",
        "final_evidence_level",
        "confirmed_findings",
        "refuted_false_positives",
        "executive_summary",
        "is_top_spotlight",
    ],
}

rep_root = Path(f"reports/v2/wave{WAVE}")
queue_data = json.loads((rep_root / "tier2_queue.json").read_text(encoding="utf-8"))
queue = queue_data["queue"]
t1_map = {r["opaque_id"]: r for r in json.loads((rep_root / "tier1_results.json").read_text(encoding="utf-8"))}

ckpt_dir = rep_root / "tier2_per_paper"
ckpt_dir.mkdir(parents=True, exist_ok=True)

phase(f"v2 Wave {WAVE} Tier 2 Sliding-Window Skeptic ({len(queue)} Papers, {CONCURRENCY}x Concurrency)")
log(
    f"Adjudicating {len(queue)} focused papers "
    f"(L3={queue_data['routed_l3']}, L2_serious={queue_data['routed_l2_serious']}, T0_HP={queue_data['routed_t0_hp']}, 5%_clean={queue_data['sampled_5pct_clean']})..."
)


def compact_tier0_brief(pkt_path: str) -> str:
    pkt = json.loads(Path(pkt_path).read_text(encoding="utf-8"))
    brief = {
        "tier0_score": pkt.get("tier0_score", 0),
        "high_precision_trigger": pkt.get("high_precision_trigger", False),
        "tier0_flags": pkt.get("tier0_flags", []),
        "grim_and_pct": pkt.get("grim_and_pct", {}) if pkt.get("grim_and_pct", {}).get("total_grim_flags") else "clean",
        "table_forensics": {k: v for k, v in pkt.get("table_forensics", {}).items() if v},
        "excel_digit_splicing": pkt.get("excel_digit_splicing", [])[:6],
        "hardcoded_pct_sd_templates": pkt.get("hardcoded_pct_sd_templates", [])[:3],
        "zero_variance_pvalues": pkt.get("zero_variance_pvalues", [])[:4],
        "images": {k: v for k, v in pkt.get("images", {}).items() if k != "images_analyzed" and v},
        "tortured_phrases": pkt.get("tortured_phrases", [])[:5],
        "cited_retractions": pkt.get("cited_retractions", {}).get("items", [])[:5],
        "statcheck": {k: v for k, v in pkt.get("stats", {}).get("statcheck", {}).items() if k in {"decision_errors", "mismatches", "details"} and v},
    }
    return json.dumps(brief, indent=1, default=str)[:4500]


def build_prompt(q: dict) -> str:
    oid = q["opaque_id"]
    rg = q["routing_group"]
    t1 = t1_map.get(oid, {})
    overlays = q.get("evidence_overlays") or []
    figs = q.get("staged_figures") or []
    t0_brief = compact_tier0_brief(q["packet_path"])

    visual_instr = ""
    if overlays:
        visual_instr += f"\n- **MANDATORY VISUAL CHECK (Tier 0 Overlays):** Inspect these SIFT/pHash match overlays with `read_file` to verify whether matches are genuine duplicated tissue/gels/photos OR benign logos/axes/labels:\n  {overlays}"
    if figs and (overlays or t1.get("domain_scores", {}).get("image_visual", 0) >= 2):
        visual_instr += f"\n- **Staged Opaque Figure Panels:** {figs[:8]}"

    if rg == "calibration_5pct_clean_audit":
        mission = (
            f"Paper **{oid}** was drawn into our mandatory **5% False-Negative Calibration Check**. "
            "Independently audit the full blinded text (Methods, Tables, Results) to check whether Tier 1 missed any genuine `L3_misconduct` indicator or `L2_serious` conclusion-reversing error. "
            "Do NOT manufacture flaws — if it holds up cleanly or only has minor limitations, confirm `clean`, `minor_hygiene`, or `L2_minor` honestly."
        )
    else:
        mission = (
            f"Your job on paper **{oid}** is to **adversarially challenge every tentative Tier 0/1 flag**, verify every number, statistical test, biological claim, and image directly against the primary text/figures, REFUTE any false positives or over-reach, and confirm ONLY airtight, objective findings."
        )

    return f"""You are the Lead Adversarial Skeptic & Forensic Adjudicator for a rigorous entomology scientific integrity audit.

{mission}

**STRICT BLINDING RULE:** Do NOT search the web for this paper's title, authors, journal, or retraction status!

Files to inspect with `read_file` (work efficiently: focus directly on the flagged claims, Methods, Results tables, and visual overlays rather than reading unflagged bibliography lines):
- Blinded manuscript text ({q['text_chars']:,} chars): `{q['text_path']}`{visual_instr}

Pre-computed Tier 0 v3 deterministic forensics (already loaded):
```json
{t0_brief}
```

Tier 1 tentative triage:
```json
{json.dumps(t1, indent=2)}
```

Adjudication Rubric (STRICT, CONSERVATIVE — Error ≠ Fraud!):
- **`clean` (L0)** / **`minor_hygiene` (L1)**: No material flaws survive review.
- **`L2_minor` (L2)**: Moderate limitation that does NOT objectively break/reverse core findings.
- **`L2_serious` (L2)**: **Objective, verifiable, conclusion-reversing or order-of-magnitude analytical, coding, unit, instrument, or statistical error**. **Clearly distinguish honest error from fraud!**
- **`L3_misconduct` (L3)**: Assign ONLY when unmistakable, objective misconduct/fabrication evidence survives Skeptic scrutiny (digit-spliced raw decimals, hardcoded integer-% SD templates, finite P-values on identically zero groups, identical shuffled Mean±SE rows, non-PSD / Cauchy-Schwarz-violating synthetic figures, pixel-identical photo/blot/micrograph reuse across distinct experiments/timepoints, severe automated text-spinning or template leaks, biologically impossible controls, or extreme citation stuffing/surname hallucinations).

**MANDATORY LAYMAN'S EXPLANATION STANDARD FOR EVERY CONFIRMED FINDING:**
Do NOT assume the reader knows what ANY statistical test, mathematical theorem, formula, or laboratory method means! For EVERY confirmed finding, write:
- `plain_english_method_explainer`: 3–5 plain-English sentences explaining to a smart non-scientist **what the statistical test, formula, or lab assay actually is** (using a concrete everyday analogy!), **how it works**, and **why the rule cannot be broken by real data**.
- `what_they_claimed`: 1–2 plain-English sentences on the authors' claim.
- `why_it_breaks`: 2–3 clear sentences with exact verifiable numbers/observations proving the break.
- `what_violation_implies`: 1–2 clear sentences explaining the **real-world consequence** (whether the main headline flips, collapses to random noise, or proves manual editing).
- `honest_error_vs_misconduct`: 1 explicit sentence classifying honest error vs. misconduct indicator and why.
- `verbatim_quote`, `location`, `verification_method`.

Record every rejected/downgraded Tier 0/1 flag in `refuted_false_positives`. Set `routing_group` to `"{rg}"` verbatim.

Call `finish` with the adjudicated JSON."""


sem = asyncio.Semaphore(CONCURRENCY)
done_count = 0


async def run_one(q):
    global done_count
    oid = q["opaque_id"]
    ck = ckpt_dir / f"{oid}.json"
    if ck.exists():
        done_count += 1
        return json.loads(ck.read_text(encoding="utf-8"))

    async with sem:
        last_err = None
        for attempt in range(2):
            try:
                res = await agent(
                    build_prompt(q),
                    schema=TIER2_V2_SCHEMA,
                    role=f"v2 T2 {oid}",
                    type_name="research",
                    model="inherit",
                )
                ck.write_text(json.dumps(res, indent=2), encoding="utf-8")
                done_count += 1
                if done_count % 10 == 0 or done_count == len(queue):
                    log(f"Progress: {done_count}/{len(queue)} Tier 2 papers adjudicated (last={oid}: {res['final_triage_tier']}, refuted={len(res['refuted_false_positives'])})")
                return res
            except Exception as e:
                last_err = e
                await asyncio.sleep(3)
        raise last_err


all_results = await parallel(queue, run_one)
out_path = rep_root / "tier2_adjudicated.json"
out_path.write_text(json.dumps(all_results, indent=2), encoding="utf-8")
tot_l3 = sum(1 for r in all_results if r["final_triage_tier"] == "L3_misconduct")
tot_l2s = sum(1 for r in all_results if r["final_triage_tier"] == "L2_serious")
tot_ref = sum(len(r["refuted_false_positives"]) for r in all_results)
log(f"v2 WAVE {WAVE} TIER 2 COMPLETE ({len(all_results)} papers): FINAL L3={tot_l3}, L2_serious={tot_l2s}, downgraded/clean={len(all_results)-tot_l3-tot_l2s}, total_refuted_FPs={tot_ref}")
