"""Phase 1 Post-Tier-2 Unblinding, Calibration Metric Calculation, and Master Dataset Export.

ONLY run this script AFTER reports/phase1/tier2_adjudicated.json is complete so triple-blinding stays intact!
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from ento_audit.checks.text_and_bio_forensics import load_rw_map


def main() -> None:
    sealed_map = json.loads(Path("data/phase1/SEALED_KEY_MAP.json").read_text(encoding="utf-8"))
    t0_summary = json.loads(Path("reports/phase1/tier0_v2_summary.json").read_text(encoding="utf-8"))
    t1_list = json.loads(Path("reports/phase1/tier1_results.json").read_text(encoding="utf-8"))
    t2_queue_doc = json.loads(Path("reports/phase1/tier2_queue.json").read_text(encoding="utf-8"))
    t2_list = json.loads(Path("reports/phase1/tier2_adjudicated.json").read_text(encoding="utf-8"))
    net_path = Path("reports/phase1/network_checks.json")
    net_map = json.loads(net_path.read_text(encoding="utf-8")) if net_path.exists() else {}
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
        net = net_map.get(oid, {})

        final_level = t2["final_evidence_level"] if t2 else t1.get("overall_evidence_level", 0)
        final_class = t2["final_issue_class"] if t2 else t1.get("primary_issue_class", "clean")
        final_domains = t2["final_domain_scores"] if t2 else t1.get("domain_scores", {})
        confirmed = t2["confirmed_findings"] if t2 else []
        refuted = t2["refuted_false_positives"] if t2 else []
        exec_sum = t2["executive_summary"] if t2 else t1.get("summary_verdict", "")
        is_spotlight = bool(t2.get("is_top_spotlight")) if t2 else False

        real_doi = (rec.get("source_donor_doi") or rec["doi"]).lower().strip()
        rw_gt = rw_map.get(real_doi) if rec["cohort"] != "synthetic_control" else None
        oa_url = f"https://doi.org/{real_doi}" if not rec["doi"].startswith("SYNTH/") else f"https://doi.org/{real_doi} (synthetic perturbation: {rec.get('synthetic_kind')})"

        paper_row = {
            "opaque_id": oid,
            "cohort": rec["cohort"],
            "synthetic_kind": rec.get("synthetic_kind"),
            "doi": rec["doi"],
            "paper_url": oa_url,
            "openalex_id": rec.get("openalex_id"),
            "title": rec.get("title", ""),
            "journal": rec.get("journal", ""),
            "publication_year": rec.get("publication_year"),
            "cited_by_count": rec.get("cited_by_count"),
            "fwci": rec.get("fwci"),
            "domain_tag": rec.get("domain_tag"),
            "article_type_t1": t1.get("article_type"),
            "text_chars": t0.get("text_chars", 0),
            "coverage_pct": t0.get("coverage_pct", 100.0),
            "images_analyzed": t0.get("images_analyzed", 0),
            "supplements_count": t0.get("supplements_count", 0),
            "tier0_score": t0.get("tier0_score", 0),
            "tier0_flags": t0.get("tier0_flags", []),
            "tier1_level": t1.get("overall_evidence_level", 0),
            "tier2_audited": t2 is not None,
            "tier2_routing_group": q["routing_group"] if q else "not_routed_clean",
            "final_evidence_level": final_level,
            "final_issue_class": final_class,
            "final_domain_scores": final_domains,
            "confirmed_findings_count": len(confirmed),
            "refuted_fp_count": len(refuted),
            "is_top_spotlight": is_spotlight,
            "executive_summary": exec_sum,
            "confirmed_findings": confirmed,
            "refuted_false_positives": refuted,
            "cited_retractions_count": net.get("openalex_cited_retractions", {}).get("retracted_refs_count", 0),
            "ncbi_dead_accessions": len(net.get("ncbi_verification", {}).get("dead_accessions", [])),
            "ground_truth_rw": rw_gt,
            "local_dir": rec.get("local_dir"),
        }
        master_papers.append(paper_row)

        for f in confirmed:
            if f.get("severity", 0) >= 2:
                confirmed_findings_flat.append({
                    "opaque_id": oid,
                    "cohort": rec["cohort"],
                    "doi": rec["doi"],
                    "paper_url": oa_url,
                    "title": rec.get("title", ""),
                    "journal": rec.get("journal", ""),
                    "publication_year": rec.get("publication_year"),
                    "cited_by_count": rec.get("cited_by_count"),
                    "final_evidence_level": final_level,
                    **f,
                })

    # Compute rigorous Phase 1 calibration & epidemiology metrics
    top = [p for p in master_papers if p["cohort"] == "top_post2020"]
    ret_ctrl = [p for p in master_papers if p["cohort"] == "retracted_control"]
    synth_ctrl = [p for p in master_papers if p["cohort"] == "synthetic_control"]
    clean_sample = [p for p in master_papers if p["tier2_routing_group"] == "stratified_20pct_clean_audit"]

    top_levels = Counter(p["final_evidence_level"] for p in top)
    ret_flagged_l2plus = sum(1 for p in ret_ctrl if p["final_evidence_level"] >= 2)
    ret_flagged_l3 = sum(1 for p in ret_ctrl if p["final_evidence_level"] == 3)
    synth_flagged_l2plus = sum(1 for p in synth_ctrl if p["final_evidence_level"] >= 2)
    synth_flagged_l3 = sum(1 for p in synth_ctrl if p["final_evidence_level"] == 3)
    clean_fn_l2plus = sum(1 for p in clean_sample if p["final_evidence_level"] >= 2)
    clean_fn_l3 = sum(1 for p in clean_sample if p["final_evidence_level"] == 3)
    total_refuted = sum(p["refuted_fp_count"] for p in master_papers)
    downgraded_l3_to_l2 = sum(1 for p in master_papers if p["tier1_level"] == 3 and p["final_evidence_level"] <= 2)
    downgraded_l2_to_clean = sum(1 for p in master_papers if p["tier1_level"] >= 2 and p["final_evidence_level"] <= 1)

    by_year: dict[str, dict[str, int]] = {}
    for p in top:
        yr = str(p["publication_year"])
        d = by_year.setdefault(yr, {"total": 0, "L0": 0, "L1": 0, "L2": 0, "L3": 0})
        d["total"] += 1
        d[f"L{p['final_evidence_level']}"] += 1

    by_domain_flag = Counter()
    for f in confirmed_findings_flat:
        if f["cohort"] == "top_post2020":
            by_domain_flag[f["domain"]] += 1

    metrics = {
        "total_audited": len(master_papers),
        "top_cohort_n": len(top),
        "retracted_controls_n": len(ret_ctrl),
        "synthetic_controls_n": len(synth_ctrl),
        "biomed_in_top_n": sum(1 for p in top if p["domain_tag"] == "biomed_human_disease"),
        "avg_text_coverage_pct": round(sum(p["coverage_pct"] for p in master_papers) / max(1, len(master_papers)), 2),
        "top_level_distribution": {f"L{k}": top_levels.get(k, 0) for k in range(4)},
        "top_l3_rate_pct": round(100.0 * top_levels.get(3, 0) / max(1, len(top)), 2),
        "top_l2_rate_pct": round(100.0 * top_levels.get(2, 0) / max(1, len(top)), 2),
        "top_l2plus_rate_pct": round(100.0 * (top_levels.get(2, 0) + top_levels.get(3, 0)) / max(1, len(top)), 2),
        "calibration": {
            "retracted_recall_l2plus": f"{ret_flagged_l2plus}/{len(ret_ctrl)}",
            "retracted_recall_l3": f"{ret_flagged_l3}/{len(ret_ctrl)}",
            "synthetic_recall_l2plus": f"{synth_flagged_l2plus}/{len(synth_ctrl)}",
            "synthetic_recall_l3": f"{synth_flagged_l3}/{len(synth_ctrl)}",
            "clean_20pct_sample_n": len(clean_sample),
            "clean_sample_false_negatives_l2plus": clean_fn_l2plus,
            "clean_sample_false_negatives_l3": clean_fn_l3,
            "clean_sample_fn_rate_pct": round(100.0 * clean_fn_l2plus / max(1, len(clean_sample)), 2),
            "skeptic_refuted_fp_claims": total_refuted,
            "skeptic_downgraded_l3_to_l2_or_lower": downgraded_l3_to_l2,
            "skeptic_downgraded_l2plus_to_clean": downgraded_l2_to_clean,
        },
        "top_by_year": dict(sorted(by_year.items())),
        "top_confirmed_findings_by_domain": dict(by_domain_flag),
        "total_cited_retracted_papers": sum(1 for p in master_papers if p["cited_retractions_count"] > 0),
        "total_dead_ncbi_papers": sum(1 for p in master_papers if p["ncbi_dead_accessions"] > 0),
    }

    out_dir = Path("reports/phase1")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "phase1_master_audit.json").write_text(json.dumps(master_papers, indent=2, default=str), encoding="utf-8")
    (out_dir / "phase1_calibration_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    # Viewer-ready flat tables
    papers_table = [
        {
            "opaque_id": p["opaque_id"],
            "cohort": p["cohort"],
            "year": p["publication_year"],
            "journal": p["journal"],
            "title": p["title"],
            "doi": p["doi"],
            "paper_url": p["paper_url"],
            "citations": p["cited_by_count"],
            "fwci": p["fwci"],
            "domain_tag": p["domain_tag"],
            "tier0_score": p["tier0_score"],
            "tier1_level": p["tier1_level"],
            "tier2_audited": p["tier2_audited"],
            "final_level": p["final_evidence_level"],
            "issue_class": p["final_issue_class"],
            "confirmed_findings_count": p["confirmed_findings_count"],
            "refuted_fp_count": p["refuted_fp_count"],
            "executive_summary": p["executive_summary"],
        }
        for p in sorted(master_papers, key=lambda x: (-x["final_evidence_level"], x["cohort"], -(x["cited_by_count"] or 0)))
    ]
    (out_dir / "phase1_papers_table.json").write_text(json.dumps(papers_table, indent=2, default=str), encoding="utf-8")
    (out_dir / "phase1_findings.json").write_text(json.dumps(confirmed_findings_flat, indent=2, default=str), encoding="utf-8")

    print("\n================ PHASE 1 UNBLINDED CALIBRATION & RESULTS ================")
    print(json.dumps(metrics, indent=2))
    print("\n--- Retracted Controls ---")
    for p in ret_ctrl:
        print(f"  {p['opaque_id']} | L{p['final_evidence_level']} (T1=L{p['tier1_level']}) | {p['doi']} | {p['executive_summary'][:85]}")
    print("\n--- Synthetic Controls ---")
    for p in synth_ctrl:
        print(f"  {p['opaque_id']} | L{p['final_evidence_level']} (T1=L{p['tier1_level']}) | {p['synthetic_kind']:28s} | {p['executive_summary'][:70]}")
    print("\n--- Top Entomology L3 Papers ---")
    for p in [x for x in top if x["final_evidence_level"] == 3]:
        print(f"  {p['opaque_id']} | L3 | {p['publication_year']} | {p['journal'][:25]:25s} | cit={p['cited_by_count']} | {p['title'][:65]}")


if __name__ == "__main__":
    main()
