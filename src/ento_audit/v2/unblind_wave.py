"""v2 Post-Tier-2 Unblinding, Calibration Scorecard, and Full-Title Master Export."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from ento_audit.checks.text_and_bio_forensics import load_rw_map


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wave", type=int, default=1)
    args = parser.parse_args()

    wave_root = Path(f"data/v2/wave{args.wave}")
    rep_root = Path(f"reports/v2/wave{args.wave}")

    sealed_map = json.loads((wave_root / "SEALED_KEY_MAP.json").read_text(encoding="utf-8"))
    t0_summary = json.loads((rep_root / "tier0_v2_summary.json").read_text(encoding="utf-8"))
    t1_list = json.loads((rep_root / "tier1_results.json").read_text(encoding="utf-8"))
    t2_queue_doc = json.loads((rep_root / "tier2_queue.json").read_text(encoding="utf-8"))
    t2_list = json.loads((rep_root / "tier2_adjudicated.json").read_text(encoding="utf-8"))
    rw_map = load_rw_map()

    t0_map = {p["opaque_id"]: p for p in t0_summary["papers"]}
    t1_map = {r["opaque_id"]: r for r in t1_list}
    t2_map = {r["opaque_id"]: r for r in t2_list}
    q_map = {q["opaque_id"]: q for q in t2_queue_doc["queue"]}

    master_papers: list[dict[str, Any]] = []
    confirmed_findings_flat: list[dict[str, Any]] = []

    for rec in sealed_map:
        oid = rec["opaque_id"]
        t0 = t0_map.get(oid, {})
        t1 = t1_map.get(oid, {})
        t2 = t2_map.get(oid)
        q = q_map.get(oid)

        final_tier = t2["final_triage_tier"] if t2 else t1.get("triage_tier", "clean")
        tier_to_lvl = {"clean": 0, "minor_hygiene": 1, "L2_minor": 2, "L2_serious": 2, "L3_misconduct": 3}
        final_level = t2["final_evidence_level"] if t2 else tier_to_lvl.get(final_tier, t1.get("overall_evidence_level", 0))
        confirmed = t2["confirmed_findings"] if t2 else []
        refuted = t2["refuted_false_positives"] if t2 else []
        exec_sum = t2["executive_summary"] if t2 else t1.get("summary_verdict", "")
        is_spotlight = bool(t2.get("is_top_spotlight")) if t2 else False

        real_doi = (rec.get("source_donor_doi") or rec["doi"]).lower().strip()
        paper_url = f"https://doi.org/{real_doi}"
        rw_gt = rw_map.get(real_doi) if rec["cohort"] != "synthetic_control" else None

        paper_row = {
            "wave": args.wave,
            "paper_title": rec.get("title", ""),
            "journal": rec.get("journal", ""),
            "publication_year": rec.get("publication_year"),
            "doi": rec["doi"],
            "paper_url": paper_url,
            "opaque_id": oid,
            "cohort": rec["cohort"],
            "synthetic_kind": rec.get("synthetic_kind"),
            "cited_by_count": rec.get("cited_by_count") or 0,
            "fwci": rec.get("fwci") or 0.0,
            "domain_tag": rec.get("domain_tag"),
            "article_type_t1": t1.get("article_type"),
            "text_chars": t0.get("text_chars", 0),
            "coverage_pct": t0.get("coverage_pct", 100.0),
            "tier0_score": t0.get("tier0_score", 0),
            "tier0_flags": t0.get("tier0_flags", []),
            "tier1_triage": t1.get("triage_tier", "clean"),
            "tier2_audited": t2 is not None,
            "tier2_routing_group": q["routing_group"] if q else "unrouted_minor_or_clean",
            "final_triage_tier": final_tier,
            "final_evidence_level": final_level,
            "confirmed_findings_count": len(confirmed),
            "refuted_fp_count": len(refuted),
            "is_top_spotlight": is_spotlight,
            "executive_summary": exec_sum,
            "confirmed_findings": confirmed,
            "refuted_false_positives": refuted,
            "ground_truth_rw": rw_gt,
            "local_dir": rec.get("local_dir"),
        }
        master_papers.append(paper_row)

        for f in confirmed:
            if f.get("severity", 0) >= 2:
                confirmed_findings_flat.append({
                    "wave": args.wave,
                    "paper_title": rec.get("title", ""),
                    "journal": rec.get("journal", ""),
                    "publication_year": rec.get("publication_year"),
                    "doi": rec["doi"],
                    "paper_url": paper_url,
                    "opaque_id": oid,
                    "cohort": rec["cohort"],
                    "cited_by_count": rec.get("cited_by_count") or 0,
                    "final_triage_tier": final_tier,
                    **f,
                })

    top = [p for p in master_papers if p["cohort"] == "top_empirical_v2"]
    ret_ctrl = [p for p in master_papers if p["cohort"] == "retracted_control"]
    synth_ctrl = [p for p in master_papers if p["cohort"] == "synthetic_control"]
    clean_cal = [p for p in master_papers if p["tier2_routing_group"] == "calibration_5pct_clean_audit"]

    tier_dist = Counter(p["final_triage_tier"] for p in top)
    type_dist = Counter(p["article_type_t1"] for p in top)
    metrics = {
        "wave": args.wave,
        "total_audited": len(master_papers),
        "top_cohort_n": len(top),
        "article_types_in_top": dict(type_dist),
        "top_triage_distribution": dict(tier_dist),
        "top_l3_misconduct_rate_pct": round(100.0 * tier_dist.get("L3_misconduct", 0) / max(1, len(top)), 2),
        "top_l2_serious_rate_pct": round(100.0 * tier_dist.get("L2_serious", 0) / max(1, len(top)), 2),
        "calibration": {
            "retracted_flagged_serious_or_l3": f"{sum(1 for p in ret_ctrl if p['final_triage_tier'] in {'L3_misconduct','L2_serious'})}/{len(ret_ctrl)}",
            "retracted_flagged_l3": f"{sum(1 for p in ret_ctrl if p['final_triage_tier'] == 'L3_misconduct')}/{len(ret_ctrl)}",
            "synthetic_flagged_serious_or_l3": f"{sum(1 for p in synth_ctrl if p['final_triage_tier'] in {'L3_misconduct','L2_serious'})}/{len(synth_ctrl)}",
            "clean_5pct_sample_n": len(clean_cal),
            "clean_5pct_missed_l3": sum(1 for p in clean_cal if p["final_triage_tier"] == "L3_misconduct"),
            "clean_5pct_missed_l2_serious": sum(1 for p in clean_cal if p["final_triage_tier"] == "L2_serious"),
            "skeptic_refuted_fp_claims": sum(p["refuted_fp_count"] for p in master_papers),
        },
    }

    (rep_root / f"wave{args.wave}_master_audit.json").write_text(json.dumps(master_papers, indent=2, default=str), encoding="utf-8")
    (rep_root / f"wave{args.wave}_calibration_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    (rep_root / f"wave{args.wave}_findings.json").write_text(json.dumps(confirmed_findings_flat, indent=2, default=str), encoding="utf-8")

    print(f"\n================ v2 WAVE {args.wave} UNBLINDED RESULTS ================")
    print(json.dumps(metrics, indent=2))
    print("\n--- Top Cohort L3 Misconduct Indicators (Full Titles) ---")
    for p in sorted([x for x in top if x["final_triage_tier"] == "L3_misconduct"], key=lambda a: -a["cited_by_count"]):
        print(f"  \"{p['paper_title']}\" ({p['journal']}, {p['publication_year']}, cit={p['cited_by_count']}, {p['doi']}) [ID: {p['opaque_id']}]")
    print("\n--- Top Cohort L2 Serious Errors (Top 15 by Citations, Full Titles) ---")
    for p in sorted([x for x in top if x["final_triage_tier"] == "L2_serious"], key=lambda a: -a["cited_by_count"])[:15]:
        print(f"  \"{p['paper_title']}\" ({p['journal']}, {p['publication_year']}, cit={p['cited_by_count']}, {p['doi']}) [ID: {p['opaque_id']}]")


if __name__ == "__main__":
    main()
