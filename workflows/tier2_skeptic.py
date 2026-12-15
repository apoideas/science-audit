"""Antigravity dynamic workflow: Tier 2 Frontier Multimodal & Adversarial Skeptic Verification across 13 papers."""

import json
from pathlib import Path

TIER2_SCHEMA = {
    "type": "object",
    "properties": {
        "paper_id": {"type": "string"},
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
                    "explanation": {"type": "string"},
                    "verbatim_quote": {"type": "string"},
                    "location": {"type": "string"},
                    "verification_method": {"type": "string"},
                },
                "required": ["domain", "severity", "headline", "explanation", "verbatim_quote", "location", "verification_method"],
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
        "paper_id",
        "final_evidence_level",
        "final_issue_class",
        "final_domain_scores",
        "confirmed_findings",
        "refuted_false_positives",
        "executive_summary",
        "is_top_spotlight",
    ],
}

tier1_list = json.loads(Path("reports/tier1_results.json").read_text(encoding="utf-8"))
tier1_map = {r["paper_id"]: r for r in tier1_list}
proofs = json.loads(Path("reports/tier2_math_proofs.json").read_text(encoding="utf-8"))

TARGETS = ["E03", "E05", "E06R", "E07", "E09", "E12", "E14", "E15", "C01", "C02", "C03", "C04", "C05"]

phase("Tier 2 Adversarial Skeptic & Deep Verification (13 Papers)")
log(f"Running frontier Skeptic adjudication across {len(TARGETS)} papers...")

def build_prompt(pid: str) -> str:
    t1 = tier1_map.get(pid)
    proof = proofs.get(pid, {})
    txt_path = str((Path("data/tier1_inputs") / f"{pid}_blinded.txt").resolve())
    pkt_path = str((Path("data/tier1_inputs") / f"{pid}_tier0_packet.json").resolve())
    t1_json = json.dumps(t1, indent=2) if t1 else "NEW REPLACEMENT PAPER (E06R — run full blinded audit + skeptic verification directly)."
    proof_json = json.dumps(proof, indent=2) if proof else "None pre-computed."
    extra_note = ""
    if pid == "C02":
        extra_note = "\nSPECIAL MULTIMODAL CHECK: Also inspect C02's processed figure images under `data/papers/10.1038_s41598-021-03765-z/processed/main_img*.png` using `read_file` to verify whether any chart/photo panels show visual duplication or impossible values."
    elif pid == "E15":
        extra_note = "\nSPECIAL SKEPTIC CHECK: Check Methods in E15_blinded.txt carefully for observation frequency (daily 24h vs sub-daily 12h/6h checks) before deciding whether 2.70 at n=21 is a true GRIM failure or benign sub-daily mean; also verify Kruskal-Wallis N=139, H=138.00 and the 30°C vs 32°C exact duplicate row."
    elif pid == "E14":
        extra_note = "\nSPECIAL SKEPTIC CHECK: Review the pre-computed Source Data recalculation and visual SIFT refutation carefully! You MUST refute the false-positive L3 image-duplication claim on Fig. 2d Water droplets, while verifying the real L2/L1 findings (circular choice-arena pseudoreplication, Fig. 3f 120min 100x p-value exponent error 5.15e-1 vs 5.15e-3, and Fig. 3g 409.9nm/387.9nm scale bars on whole aphids)."
    return f"""You are the Lead Adversarial Skeptic & Forensic Adjudicator for an entomology scientific integrity audit.

Your job on paper **{pid}** is to **adversarially challenge every tentative Tier 0/1 flag**, verify the exact facts directly against the source text/figures, REFUTE any false positives or over-reach, and confirm ONLY rock-solid, objective, verifiable findings.
Remain strictly blinded to external retraction status (do NOT search the web for retraction notices).

Files to inspect with `read_file`:
- Blinded manuscript text: `{txt_path}`
- Tier 0 deterministic packet: `{pkt_path}`{extra_note}

Tier 1 tentative audit findings:
```json
{t1_json}
```

Pre-computed Tier 2 mathematical & visual verification proofs:
```json
{proof_json}
```

Adjudication Rubric (BE STRICT, FAIR, AND CONSERVATIVE):
- **Level 0 (Clean):** No material flaws survive Skeptic review.
- **Level 1 (Minor Inaccuracy / Hygiene):** Minor typos, rounding/scaling quirks, or small reporting gaps that do NOT invalidate primary conclusions.
- **Level 2 (Major Methodological / Analytical Error):** Verifiable, substantive analytical/statistical/methodological errors (e.g., invalid Chi-square on continuous means, part-whole tautology, GRIM-impossible reported percentages contradicting Methods, pseudoreplication inflating *n*, major text-vs-table contradictions, 100× exponent/1000× scale-bar figure errors). Error ≠ fraud!
- **Level 3 (High-Confidence Integrity / Misconduct Indicator):** ONLY assign Level 3 when unmistakable, multi-vector objective evidence survives Skeptic scrutiny (e.g., pixel-exact histology duplication across treatments, identical permuted numerical tables, synthetic arithmetic step-tables, systematically fabricated/irrelevant citation blocks, unmistakable paper-mill tortured phrases, or biologically impossible control outcomes like distilled-water gravid mosquitoes / reproducing immature nymphs).

For every finding that survives, write a crisp `headline`, plain-English `explanation` (understandable in 20 seconds by a reader), exact `verbatim_quote`, exact `location`, and `verification_method`.
For every Tier 0/1 flag you reject or downgrade, record it cleanly in `refuted_false_positives`!
Set `is_top_spotlight: true` if this paper has one of the clearest, most instructive verified findings (whether L3 misconduct indicator or major L2 methodological error in a highly cited paper).

Call `finish` with the adjudicated JSON."""

results = []
for b_idx in range(0, len(TARGETS), 7):
    batch = TARGETS[b_idx : b_idx + 7]
    log(f"Adjudicating Tier 2 batch {b_idx // 7 + 1} ({batch})...")
    batch_res = await parallel(
        batch,
        lambda pid: agent(
            build_prompt(pid),
            schema=TIER2_SCHEMA,
            role=f"Tier 2 Skeptic {pid}",
            type_name="research",
            model="inherit",
        ),
    )
    results.extend(batch_res)

out_path = Path("reports/tier2_adjudicated.json")
out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
log(f"Saved {len(results)} Tier 2 Skeptic-adjudicated dossiers to {out_path}")
for r in results:
    log(f"  {r['paper_id']:4s} | FINAL L{r['final_evidence_level']} | {r['final_issue_class']:25s} | confirmed={len(r['confirmed_findings'])} refuted={len(r['refuted_false_positives'])} | spotlight={r['is_top_spotlight']}")
