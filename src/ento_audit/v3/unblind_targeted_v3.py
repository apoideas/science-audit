"""Unblind a v3 Targeted Lab/Author Audit (combining Tier 1 + Tier 2A Flash + Tier 2B Pro L3-Only results)
and compute group comparisons (Target PI vs. Trainees vs. Matched Peer Controls vs. Synthetic Traps) + Quota Savings.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cohort-dir", default="data/v3/gordon_lab")
    ap.add_argument("--out-dir", default="reports/v3/gordon_lab")
    args = ap.parse_args()

    cohort_dir = Path(args.cohort_dir)
    out_dir = Path(args.out_dir)

    sealed = json.loads((cohort_dir / "SEALED_KEY_MAP.json").read_text(encoding="utf-8"))
    t0_map = {p["opaque_id"]: p for p in json.loads((out_dir / "tier0_v4_summary.json").read_text(encoding="utf-8"))["papers"]}
    t1_map = {r["opaque_id"]: r for r in json.loads((out_dir / "tier1_results.json").read_text(encoding="utf-8"))}
    t2a_path = out_dir / "tier2a_adjudicated.json"
    t2b_path = out_dir / "tier2b_adjudicated.json"
    t2a_map = {r["opaque_id"]: r for r in (json.loads(t2a_path.read_text(encoding="utf-8")) if t2a_path.exists() else [])}
    t2b_map = {r["opaque_id"]: r for r in (json.loads(t2b_path.read_text(encoding="utf-8")) if t2b_path.exists() else [])}

    master = []
    for rec in sealed:
        oid = rec["opaque_id"]
        t0 = t0_map.get(oid, {})
        t1 = t1_map.get(oid, {})
        t2b = t2b_map.get(oid)
        t2a = t2a_map.get(oid)
        final = t2b or t2a

        final_tier = final["final_triage_tier"] if final else t1.get("triage_tier", "clean")
        tier_to_lvl = {"clean": 0, "minor_hygiene": 1, "L2_minor": 2, "L2_serious": 2, "L3_misconduct": 3}
        final_lvl = final["final_evidence_level"] if final else tier_to_lvl.get(final_tier, 0)
        real_doi = (rec.get("source_donor_doi") or rec["doi"]).lower().strip()

        master.append({
            "opaque_id": oid,
            "cohort": rec["cohort"],
            "student_focus": rec.get("student_focus", ""),
            "synthetic_kind": rec.get("synthetic_kind"),
            "paper_title": rec.get("title", ""),
            "journal": rec.get("journal", ""),
            "publication_year": rec.get("publication_year"),
            "cited_by_count": rec.get("cited_by_count") or 0,
            "authors": rec.get("authors", []),
            "doi": rec["doi"],
            "paper_url": f"https://doi.org/{real_doi}",
            "text_chars": t0.get("text_chars", 0),
            "trimmed_chars": t0.get("trimmed_chars", 0),
            "tier0_flags": t0.get("tier0_flags", []),
            "tier1_triage": t1.get("triage_tier", "clean"),
            "adjudicated_by": "Tier2B_Pro" if t2b else ("Tier2A_Flash" if t2a else "Tier1_SingleTurn_Flash"),
            "final_triage_tier": final_tier,
            "final_evidence_level": final_lvl,
            "confirmed_findings": final["confirmed_findings"] if final else [],
            "refuted_false_positives": final["refuted_false_positives"] if final else [],
            "executive_summary": final["executive_summary"] if final else t1.get("summary_verdict", ""),
        })

    by_cohort: dict[str, dict[str, Any]] = {}
    for c in sorted({x["cohort"] for x in master}):
        sub = [x for x in master if x["cohort"] == c]
        td = Counter(x["final_triage_tier"] for x in sub)
        by_cohort[c] = {
            "n": len(sub),
            "L3_misconduct": td.get("L3_misconduct", 0),
            "L2_serious": td.get("L2_serious", 0),
            "L2_minor": td.get("L2_minor", 0),
            "clean_or_hygiene": td.get("clean", 0) + td.get("minor_hygiene", 0),
        }

    summary = {
        "total_audited": len(master),
        "by_cohort": by_cohort,
        "token_efficiency": {
            "total_papers": len(master),
            "tier1_single_turn_flash": len(t1_map),
            "tier2a_flash_skeptic": len(t2a_map),
            "tier2b_pro_l3_only": len(t2b_map),
            "pro_share_pct": round(100.0 * len(t2b_map) / max(1, len(master)), 1),
            "avg_trim_reduction_pct": round(100.0 * (1.0 - sum(x["trimmed_chars"] for x in master) / max(1, sum(x["text_chars"] for x in master))), 1),
            "total_refuted_fps": sum(len(x["refuted_false_positives"]) for x in master),
        },
    }

    (out_dir / "targeted_master_audit.json").write_text(json.dumps(master, indent=2, default=str), encoding="utf-8")
    (out_dir / "targeted_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\n================ v3 TARGETED AUDIT UNBLINDED RESULTS ================")
    print(json.dumps(summary, indent=2))
    print("\n--- All L3 or L2_serious Findings (Excluding Synthetic Traps) ---")
    for x in sorted([m for m in master if m["cohort"] != "synthetic_control" and m["final_triage_tier"] in {"L3_misconduct", "L2_serious"}], key=lambda a: (0 if a["final_triage_tier"] == "L3_misconduct" else 1, -a["cited_by_count"])):
        hls = [f["headline"] for f in x["confirmed_findings"] if f.get("severity", 0) >= 2]
        print(f"  [{x['final_triage_tier']}] [{x['cohort']}] \"{x['paper_title']}\" ({x['journal']}, {x['publication_year']}, cit={x['cited_by_count']}, {x['doi']}) -> {hls[:2]}")


if __name__ == "__main__":
    main()
