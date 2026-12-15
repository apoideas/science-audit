"""v2 Tier 1 Sliding-Window Semaphore Screener — Fast (25x concurrency), Inlined Tier 0 Summary, Per-Paper Atomic Checkpoints."""

import asyncio
import json
from pathlib import Path

WAVE = int((args or {}).get("wave", 1))
CONCURRENCY = int((args or {}).get("concurrency", 25))

TIER1_V2_SCHEMA = {
    "type": "object",
    "properties": {
        "opaque_id": {"type": "string"},
        "article_type": {
            "type": "string",
            "enum": ["original_empirical", "quantitative_meta_analysis", "review_or_other"],
        },
        "triage_tier": {
            "type": "string",
            "enum": ["clean", "minor_hygiene", "L2_minor", "L2_serious", "L3_misconduct"],
        },
        "overall_evidence_level": {"type": "integer", "minimum": 0, "maximum": 3},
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
        "key_findings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "domain": {"type": "string"},
                    "severity": {"type": "integer", "minimum": 1, "maximum": 3},
                    "is_conclusion_reversing_or_severe": {"type": "boolean"},
                    "issue_type": {"type": "string"},
                    "summary": {"type": "string"},
                    "verbatim_quote": {"type": "string"},
                    "location": {"type": "string"},
                },
                "required": ["domain", "severity", "is_conclusion_reversing_or_severe", "issue_type", "summary", "verbatim_quote", "location"],
            },
        },
        "summary_verdict": {"type": "string"},
    },
    "required": [
        "opaque_id",
        "article_type",
        "triage_tier",
        "overall_evidence_level",
        "domain_scores",
        "key_findings",
        "summary_verdict",
    ],
}

index_path = Path(f"data/v2/wave{WAVE}/tier1_inputs/index.json")
items = json.loads(index_path.read_text(encoding="utf-8"))

ckpt_dir = Path(f"reports/v2/wave{WAVE}/tier1_per_paper")
ckpt_dir.mkdir(parents=True, exist_ok=True)

phase(f"v2 Wave {WAVE} Tier 1 Sliding-Window Audit ({len(items)} Papers, {CONCURRENCY}x Concurrency)")


def compact_tier0_brief(pkt_path: str) -> str:
    pkt = json.loads(Path(pkt_path).read_text(encoding="utf-8"))
    brief = {
        "tier0_score": pkt.get("tier0_score", 0),
        "high_precision_trigger": pkt.get("high_precision_trigger", False),
        "tier0_flags": pkt.get("tier0_flags", []),
        "grim_and_pct": pkt.get("grim_and_pct", {}) if pkt.get("grim_and_pct", {}).get("total_grim_flags") else "clean",
        "table_forensics": {k: v for k, v in pkt.get("table_forensics", {}).items() if v},
        "excel_digit_splicing": pkt.get("excel_digit_splicing", [])[:5],
        "hardcoded_pct_sd_templates": pkt.get("hardcoded_pct_sd_templates", [])[:3],
        "zero_variance_pvalues": pkt.get("zero_variance_pvalues", [])[:4],
        "images": {k: v for k, v in pkt.get("images", {}).items() if k != "images_analyzed" and v},
        "tortured_phrases": pkt.get("tortured_phrases", [])[:5],
        "cited_retractions": pkt.get("cited_retractions", {}).get("items", [])[:5],
        "statcheck": {k: v for k, v in pkt.get("stats", {}).get("statcheck", {}).items() if k in {"decision_errors", "mismatches", "details"} and v},
        "supplements_count": pkt.get("supplements_count", 0),
    }
    return json.dumps(brief, indent=1, default=str)[:4500]


def build_prompt(item):
    oid = item["opaque_id"]
    txt = item["text_path"]
    chars = item["text_chars"]
    t0_brief = compact_tier0_brief(item["packet_path"])
    return f"""You are a rigorous, fair scientific integrity auditor specializing in entomology, ecology, molecular biology, and biostatistics.

Audit paper **{oid}** STRICTLY from its internal content and pre-computed Tier 0 v3 forensics below.
**STRICT BLINDING RULE:** Do NOT search the web for this paper's title, authors, or retraction status!

### Pre-Computed Tier 0 v3 Forensics Summary (already loaded — no need to read the packet file unless inspecting full details):
```json
{t0_brief}
```

### Manuscript Text to Read via `read_file` ({chars:,} chars):
`{txt}`
Read Abstract, Results, Tables, and Methods / STAR Methods efficiently (2–4 large `StartLine`/`EndLine` chunks; skip long Reference lists unless checking suspicious citations).

Classify `triage_tier` using our STRICT **v2 Focused Triage Rubric**:
- **`clean` (L0)** / **`minor_hygiene` (L1)**: Solid work or minor typos/omissions.
- **`L2_minor` (L2)**: Routine moderate limitations (e.g., mild cage/plot clustering without clear reversal, minor secondary omission) that do NOT objectively contradict numbers or flip main conclusions.
- **`L2_serious` (L2)**: **Objective, verifiable, conclusion-reversing or order-of-magnitude (10×–1,000×) analytical, coding, unit, instrument, or statistical errors** (e.g., invalid Yates χ² reversing significance, part-whole tautology, GRIM-impossible reported counts, swapped SEM CIs, broken ANOVA `df`, 100×–1,000× unit/exponent errors, 9× Cartesian-join data inflation, mass-spec artifacts driving the headline claim). Error ≠ fraud!
- **`L3_misconduct` (L3)**: **High-confidence misconduct or fabrication indicators:** Excel digit-splicing, hardcoded integer-% SD templates, finite P-values on identically zero vectors, identical shuffled Mean±SE rows across unrelated assays, synthetic arithmetic step-tables, mathematically impossible correlation matrices/plots, unmistakable image/blot/micrograph duplication, severe synonym-spinning / tortured phrases / template leaks, biologically impossible controls, or extreme citation stuffing / surname-matched hallucinated citations.

Every finding in `key_findings` MUST include an exact `verbatim_quote` and exact `location`. Be conservative and evidence-based.

Call `finish` with the structured JSON result."""


sem = asyncio.Semaphore(CONCURRENCY)
done_count = 0


async def run_one(item):
    global done_count
    oid = item["opaque_id"]
    ck = ckpt_dir / f"{oid}.json"
    if ck.exists():
        done_count += 1
        return json.loads(ck.read_text(encoding="utf-8"))

    async with sem:
        last_err = None
        for attempt in range(2):
            try:
                res = await agent(
                    build_prompt(item),
                    schema=TIER1_V2_SCHEMA,
                    role=f"v2 T1 {oid}",
                    type_name="research",
                    model="flash",
                )
                ck.write_text(json.dumps(res, indent=2), encoding="utf-8")
                done_count += 1
                if done_count % 25 == 0 or done_count == len(items):
                    log(f"Progress: {done_count}/{len(items)} Tier 1 papers checkpointed (last={oid}: {res['triage_tier']})")
                return res
            except Exception as e:
                last_err = e
                await asyncio.sleep(2)
        raise last_err


all_results = await parallel(items, run_one)
out_path = Path(f"reports/v2/wave{WAVE}/tier1_results.json")
out_path.write_text(json.dumps(all_results, indent=2), encoding="utf-8")
tot_l3 = sum(1 for r in all_results if r["triage_tier"] == "L3_misconduct")
tot_l2s = sum(1 for r in all_results if r["triage_tier"] == "L2_serious")
tot_l2m = sum(1 for r in all_results if r["triage_tier"] == "L2_minor")
log(f"v2 WAVE {WAVE} TIER 1 COMPLETE ({len(all_results)} papers): L3={tot_l3}, L2_serious={tot_l2s}, L2_minor={tot_l2m}, clean/L1={len(all_results)-tot_l3-tot_l2s-tot_l2m}")
