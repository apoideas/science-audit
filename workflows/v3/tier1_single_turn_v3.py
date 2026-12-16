"""v3 Token-Optimized Single-Turn Tier 1 Screener (Flash, Zero Multi-Turn read_file Replay, ~70% Fewer Tokens).

Reads pre-trimmed manuscript text (Abstract + Methods + Results + Tables + Discussion; boilerplate & refs stripped)
directly into a single prompt alongside the compact Tier 0 v4 deterministic summary.
Outputs compact triage + explicit `figures_to_inspect` list for selective Tier 2 vision.
"""

import asyncio
import json
from pathlib import Path
from ento_audit.v3.integrity import checked_result, checkpoint_path

COHORT_DIR = Path((args or {}).get("cohort_dir", "data/v3/gordon_lab"))
OUT_DIR = Path((args or {}).get("out_dir", "reports/v3/gordon_lab"))
CONCURRENCY = int((args or {}).get("concurrency", 25))

TIER1_V3_SCHEMA = {
    "type": "object",
    "properties": {
        "opaque_id": {"type": "string"},
        "article_type": {"type": "string", "enum": ["original_empirical", "quantitative_meta_analysis", "review_or_other"]},
        "triage_tier": {"type": "string", "enum": ["clean", "minor_hygiene", "L2_minor", "L2_serious", "L3_misconduct"]},
        "overall_evidence_level": {"type": "integer", "minimum": 0, "maximum": 3},
        "figures_to_inspect": {
            "type": "array",
            "items": {"type": "string"},
            "description": "List figure numbers (e.g. 'Fig. 4', 'Fig. 6') ONLY if a visual/image/chart anomaly is suspected; empty list otherwise.",
        },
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
                },
                "required": ["domain", "severity", "issue_type", "summary", "verbatim_quote", "location"],
            },
        },
        "summary_verdict": {"type": "string"},
    },
    "required": ["opaque_id", "article_type", "triage_tier", "overall_evidence_level", "figures_to_inspect", "key_findings", "summary_verdict"],
}

items = json.loads((COHORT_DIR / "tier1_inputs/index.json").read_text(encoding="utf-8"))
ckpt_dir = OUT_DIR / "tier1_per_paper"
ckpt_dir.mkdir(parents=True, exist_ok=True)

phase(f"v3 Single-Turn Tier 1 Audit ({len(items)} Papers, Flash, {CONCURRENCY}x Concurrency)")


def compact_t0(pkt_path: str) -> str:
    pkt = json.loads(Path(pkt_path).read_text(encoding="utf-8"))
    brief = {
        "tier0_score": pkt.get("tier0_score", 0),
        "tier0_flags": pkt.get("tier0_flags", []),
        "v4_flags": pkt.get("v4_flags", []),
        "high_precision_trigger": pkt.get("high_precision_trigger", False),
        "flat_cv_sd_templates": pkt.get("flat_cv_sd_templates", [])[:3],
        "non_psd_excel_matrices": pkt.get("non_psd_excel_matrices", [])[:3],
        "excel_digit_splicing": pkt.get("excel_digit_splicing", [])[:3],
        "excel_formula_overrides": pkt.get("excel_formula_overrides", [])[:3],
        "subpanel_photo_duplicates": pkt.get("subpanel_photo_duplicates", [])[:3],
        "self_citation_stuffing": pkt.get("self_citation_stuffing", [])[:2],
        "llm_template_leaks": pkt.get("llm_template_leaks", [])[:2],
        "tortured_phrases": pkt.get("tortured_phrases", [])[:4],
        "cited_retractions": pkt.get("cited_retractions", {}).get("items", [])[:3],
        "statcheck": {k: v for k, v in pkt.get("stats", {}).get("statcheck", {}).items() if k in {"decision_errors", "mismatches"} and v},
    }
    return json.dumps(brief, indent=1, default=str)[:3200]


def build_prompt(item: dict) -> str:
    oid = item["opaque_id"]
    trimmed = Path(item["trimmed_text_path"]).read_text(encoding="utf-8")
    t0_brief = compact_t0(item["packet_path"])
    return f"""You are a rigorous, fair scientific integrity screener. Audit anonymized paper **{oid}** strictly from the pre-computed Tier 0 v4 forensics and trimmed manuscript text below.
**DO NOT call any file-reading or web-search tools — everything you need is already provided below. Return your structured JSON directly via `finish` in ONE turn.**

### Tier 0 v4 Deterministic Forensics:
```json
{t0_brief}
```

### Trimmed Manuscript Text ({len(trimmed):,} chars — Abstract, Methods, Results, Tables, Discussion):
```
{trimmed}
```

### Strict v3 Triage Rubric (Error ≠ Fraud):
- `clean` (0) / `minor_hygiene` (1): Solid research or minor clerical slips.
- `L2_minor` (2): Routine moderate limitations that do NOT contradict numbers or flip main conclusions.
- `L2_serious` (2): Objective, verifiable, conclusion-reversing or order-of-magnitude (10×–1,000×) math, unit, formula, pseudoreplication, or statistical errors WITHOUT evidence of fabrication.
- `L3_misconduct` (3): High-confidence fabrication/misconduct indicators (synthetic constant-CV/integer-% SD templates, Excel digit-splicing/non-PSD matrices, 2× cohort cloning, identical shuffled Mean±SE rows, impossible R²>100% / manipulated p-values, unmistakable photo/blot/panel duplication, verbatim AI prompt leaks, tortured phrases, or extreme citation stuffing).

Populate `figures_to_inspect` ONLY if a specific figure looks suspect visually; otherwise return `[]`. Call `finish` immediately."""


sem = asyncio.Semaphore(CONCURRENCY)
done = 0


async def run_one(item):
    global done
    oid = item["opaque_id"]
    prompt = build_prompt(item)
    ck = checkpoint_path(ckpt_dir, item, prompt, TIER1_V3_SCHEMA, "flash")
    if ck.exists():
        done += 1
        return checked_result(json.loads(ck.read_text(encoding="utf-8")), oid)
    async with sem:
        last_err = None
        for _ in range(2):
            try:
                res = await agent(
                    prompt,
                    schema=TIER1_V3_SCHEMA,
                    role=f"v3 T1 {oid}",
                    type_name="research",
                    model="flash",
                )
                checked_result(res, oid)
                ck.write_text(json.dumps(res, indent=2), encoding="utf-8")
                done += 1
                if done % 20 == 0 or done == len(items):
                    log(f"Progress: {done}/{len(items)} single-turn Tier 1 done (last={oid}: {res['triage_tier']})")
                return res
            except Exception as e:
                last_err = e
                await asyncio.sleep(2)
        raise last_err


all_res = await parallel(items, run_one)
(OUT_DIR / "tier1_results.json").write_text(json.dumps(all_res, indent=2), encoding="utf-8")
l3 = sum(1 for r in all_res if r["triage_tier"] == "L3_misconduct")
l2s = sum(1 for r in all_res if r["triage_tier"] == "L2_serious")
log(f"v3 TIER 1 COMPLETE ({len(all_res)} papers): L3={l3}, L2_serious={l2s}, L2_minor/clean={len(all_res)-l3-l2s}")
