"""Compile unified v2 1,000-Paper Master Audit Dataset (Waves 1-4: 1,000 empirical/meta + 40 sealed controls)
plus cross-wave calibration, journal/year/domain breakdowns, and primary-verification inventory.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


def main() -> None:
    out_dir = Path("reports/v2/master_1000")
    out_dir.mkdir(parents=True, exist_ok=True)

    all_papers: list[dict[str, Any]] = []
    all_findings: list[dict[str, Any]] = []
    wave_summaries: list[dict[str, Any]] = []

    for w in (1, 2, 3, 4):
        rep = Path(f"reports/v2/wave{w}")
        sk_map = {x["opaque_id"]: x for x in json.loads(Path(f"data/v2/wave{w}/SEALED_KEY_MAP.json").read_text(encoding="utf-8"))}
        papers = json.loads((rep / f"wave{w}_master_audit.json").read_text(encoding="utf-8"))
        findings = json.loads((rep / f"wave{w}_findings.json").read_text(encoding="utf-8"))
        cal = json.loads((rep / f"wave{w}_calibration_metrics.json").read_text(encoding="utf-8"))

        # Attach rw_reason from sealed key map if ground_truth_rw was null (e.g., case differences)
        for p in papers:
            oid = p["opaque_id"]
            if not p.get("ground_truth_rw") and sk_map.get(oid, {}).get("rw_reason"):
                p["rw_reason_fallback"] = sk_map[oid]["rw_reason"]
            elif p.get("ground_truth_rw"):
                p["rw_reason_fallback"] = p["ground_truth_rw"].get("Reason") or p["ground_truth_rw"].get("reason", "")
            else:
                p["rw_reason_fallback"] = ""

        all_papers.extend(papers)
        all_findings.extend(findings)
        wave_summaries.append(cal)

    top = [p for p in all_papers if p["cohort"] == "top_empirical_v2"]
    ret_ctrl = [p for p in all_papers if p["cohort"] == "retracted_control"]
    synth_ctrl = [p for p in all_papers if p["cohort"] == "synthetic_control"]
    clean_cal = [p for p in all_papers if p["tier2_routing_group"] == "calibration_5pct_clean_audit"]

    # Strict uniqueness assertion across all 1,000 top empirical papers
    top_dois = [p["doi"].lower().strip() for p in top]
    unique_top_dois = set(top_dois)
    assert len(top) == 1000, f"Expected 1000 top empirical papers, got {len(top)}"
    assert len(unique_top_dois) == 1000, f"Duplicate DOIs found: {1000 - len(unique_top_dois)}"

    # Distinguish content-flawed vs administrative/ethics-only retractions among the 20 retracted controls
    admin_or_ethics_ret = []
    content_ret = []
    for p in ret_ctrl:
        rsn = (p.get("rw_reason_fallback") or "").lower()
        is_admin = (
            ("error by journal/publisher" in rsn and "data" not in rsn and "image" not in rsn and "plagiar" not in rsn)
            or ("lack of irb/iacuc" in rsn and "data" not in rsn and "result" not in rsn)
            or ("informed/patient consent" in rsn and "data" not in rsn and "result" not in rsn)
            or ("compromised peer review" in rsn and "data" not in rsn and "result" not in rsn and "image" not in rsn and "referencing" not in rsn)
        )
        if is_admin:
            admin_or_ethics_ret.append(p)
        else:
            content_ret.append(p)

    # Breakdowns
    tier_dist = Counter(p["final_triage_tier"] for p in top)
    type_dist = Counter(p["article_type_t1"] for p in top)
    yr_totals = Counter(p["publication_year"] for p in top)
    yr_l3 = Counter(p["publication_year"] for p in top if p["final_triage_tier"] == "L3_misconduct")
    yr_l2s = Counter(p["publication_year"] for p in top if p["final_triage_tier"] == "L2_serious")

    domain_counts = Counter()
    for p in top:
        if p["final_triage_tier"] in {"L3_misconduct", "L2_serious"}:
            for f in p.get("confirmed_findings", []):
                if f.get("severity", 0) >= 2:
                    domain_counts[f.get("domain", "other")] += 1

    # Journal prevalence (for journals with >= 10 audited empirical papers)
    j_tot = Counter(p["journal"] for p in top)
    j_l3 = Counter(p["journal"] for p in top if p["final_triage_tier"] == "L3_misconduct")
    j_l2s = Counter(p["journal"] for p in top if p["final_triage_tier"] == "L2_serious")
    journal_table = []
    for j, n in j_tot.most_common():
        if n >= 10:
            journal_table.append({
                "journal": j,
                "n": n,
                "l3": j_l3[j],
                "l3_pct": round(100.0 * j_l3[j] / n, 1),
                "l2_serious": j_l2s[j],
                "l2_serious_pct": round(100.0 * j_l2s[j] / n, 1),
                "combined_pct": round(100.0 * (j_l3[j] + j_l2s[j]) / n, 1),
            })

    # Citation stats
    top_l3 = sorted([p for p in top if p["final_triage_tier"] == "L3_misconduct"], key=lambda x: -x["cited_by_count"])
    top_l2s = sorted([p for p in top if p["final_triage_tier"] == "L2_serious"], key=lambda x: -x["cited_by_count"])
    total_l3_citations = sum(p["cited_by_count"] for p in top_l3)
    total_l2s_citations = sum(p["cited_by_count"] for p in top_l2s)
    total_top_citations = sum(p["cited_by_count"] for p in top)
    avg_cov = round(sum(p.get("coverage_pct", 100.0) for p in all_papers) / len(all_papers), 2)
    biomed_n = sum(1 for p in top if p.get("domain_tag") == "biomed_human_disease")
    t2_audited_n = sum(1 for p in all_papers if p.get("tier2_audited"))
    total_refuted = sum(p.get("refuted_fp_count", 0) for p in all_papers)

    # Also compute strict empirical-only subset (excluding the 43 review_or_other that slipped past regex gate)
    strict_emp = [p for p in top if p["article_type_t1"] in {"original_empirical", "quantitative_meta_analysis"}]
    strict_l3 = sum(1 for p in strict_emp if p["final_triage_tier"] == "L3_misconduct")
    strict_l2s = sum(1 for p in strict_emp if p["final_triage_tier"] == "L2_serious")

    # Include Phase 1 context numbers (from Phase 1 master audit)
    p1_path = Path("reports/phase1/phase1_master_audit.json")
    p1_stats = {}
    if p1_path.exists():
        p1 = json.loads(p1_path.read_text(encoding="utf-8"))
        p1_top = [x for x in p1 if x.get("cohort") == "top_post2020"]
        p1_l3 = sum(1 for x in p1_top if x.get("final_evidence_level") == 3)
        p1_l2 = sum(1 for x in p1_top if x.get("final_evidence_level") == 2)
        p1_stats = {
            "phase1_total": len(p1),
            "phase1_top_n": len(p1_top),
            "phase1_l3": p1_l3,
            "phase1_l2": p1_l2,
            "grand_total_audited_all_phases": len(all_papers) + len(p1),
            "grand_top_n": len(top) + len(p1_top),
            "grand_l3": tier_dist["L3_misconduct"] + p1_l3,
        }

    summary = {
        "v2_total_audited": len(all_papers),
        "v2_top_empirical_n": len(top),
        "unique_top_dois": len(unique_top_dois),
        "strict_empirical_or_meta_n": len(strict_emp),
        "strict_empirical_purity_pct": round(100.0 * len(strict_emp) / len(top), 1),
        "article_type_distribution": dict(type_dist),
        "biomed_human_disease_n": biomed_n,
        "biomed_human_disease_pct": round(100.0 * biomed_n / len(top), 1),
        "avg_fulltext_coverage_pct": avg_cov,
        "tier2_skeptic_audited_n": t2_audited_n,
        "total_refuted_false_positives": total_refuted,
        "triage_distribution": dict(tier_dist),
        "l3_count": tier_dist["L3_misconduct"],
        "l3_rate_pct": round(100.0 * tier_dist["L3_misconduct"] / len(top), 2),
        "l2_serious_count": tier_dist["L2_serious"],
        "l2_serious_rate_pct": round(100.0 * tier_dist["L2_serious"] / len(top), 2),
        "strict_subset_l3_pct": round(100.0 * strict_l3 / max(1, len(strict_emp)), 2),
        "strict_subset_l2_serious_pct": round(100.0 * strict_l2s / max(1, len(strict_emp)), 2),
        "citations": {
            "total_top_1000": total_top_citations,
            "total_l3_42_papers": total_l3_citations,
            "total_l2_serious_312_papers": total_l2s_citations,
        },
        "by_wave": [
            {
                "wave": ws["wave"],
                "top_n": ws["top_cohort_n"],
                "l3": ws["top_triage_distribution"].get("L3_misconduct", 0),
                "l3_pct": ws["top_l3_misconduct_rate_pct"],
                "l2_serious": ws["top_triage_distribution"].get("L2_serious", 0),
                "l2_serious_pct": ws["top_l2_serious_rate_pct"],
                "purity_pct": round(100.0 * (ws["article_types_in_top"].get("original_empirical", 0) + ws["article_types_in_top"].get("quantitative_meta_analysis", 0)) / ws["top_cohort_n"], 1),
                "refuted_fps": ws["calibration"]["skeptic_refuted_fp_claims"],
            }
            for ws in wave_summaries
        ],
        "by_year": {
            str(yr): {
                "total": yr_totals[yr],
                "l3": yr_l3[yr],
                "l3_pct": round(100.0 * yr_l3[yr] / max(1, yr_totals[yr]), 1),
                "l2_serious": yr_l2s[yr],
                "l2_serious_pct": round(100.0 * yr_l2s[yr] / max(1, yr_totals[yr]), 1),
            }
            for yr in sorted(yr_totals.keys())
        },
        "confirmed_findings_by_domain": dict(domain_counts.most_common()),
        "journals_n10_plus": journal_table,
        "calibration": {
            "synthetic_caught": f"{sum(1 for p in synth_ctrl if p['final_triage_tier'] in {'L3_misconduct', 'L2_serious'})}/{len(synth_ctrl)}",
            "synthetic_caught_n": sum(1 for p in synth_ctrl if p["final_triage_tier"] in {"L3_misconduct", "L2_serious"}),
            "synthetic_total_n": len(synth_ctrl),
            "retracted_all_flagged": f"{sum(1 for p in ret_ctrl if p['final_triage_tier'] in {'L3_misconduct', 'L2_serious'})}/{len(ret_ctrl)}",
            "retracted_content_flawed_caught": f"{sum(1 for p in content_ret if p['final_triage_tier'] in {'L3_misconduct', 'L2_serious'})}/{len(content_ret)}",
            "retracted_content_n": len(content_ret),
            "retracted_content_caught_n": sum(1 for p in content_ret if p["final_triage_tier"] in {"L3_misconduct", "L2_serious"}),
            "retracted_admin_ethics_cleared": f"{sum(1 for p in admin_or_ethics_ret if p['final_triage_tier'] not in {'L3_misconduct', 'L2_serious'})}/{len(admin_or_ethics_ret)}",
            "retracted_admin_ethics_n": len(admin_or_ethics_ret),
            "clean_5pct_sample_n": len(clean_cal),
            "clean_5pct_missed_l3": sum(1 for p in clean_cal if p["final_triage_tier"] == "L3_misconduct"),
            "clean_5pct_missed_l2_serious": sum(1 for p in clean_cal if p["final_triage_tier"] == "L2_serious"),
        },
        "phase1_context": p1_stats,
    }

    (out_dir / "master_1000_audit.json").write_text(json.dumps(all_papers, indent=2, default=str), encoding="utf-8")
    (out_dir / "master_1000_findings.json").write_text(json.dumps(all_findings, indent=2, default=str), encoding="utf-8")
    (out_dir / "master_1000_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
