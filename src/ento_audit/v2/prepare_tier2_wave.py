"""v2 Focused Tier 2 Queue Builder (L3 Misconduct + L2 Serious Errors + High-Precision Tier 0 Triggers + 5% Clean Audit).

Uses symlinks for opaque Tier 2 figures (zero DOI leaks + zero extra disk bloat).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
from pathlib import Path
from typing import Any


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wave", type=int, default=1)
    args = parser.parse_args()

    wave_root = Path(f"data/v2/wave{args.wave}")
    rep_root = Path(f"reports/v2/wave{args.wave}")

    t1_list = json.loads((rep_root / "tier1_results.json").read_text(encoding="utf-8"))
    t0_summary = json.loads((rep_root / "tier0_v2_summary.json").read_text(encoding="utf-8"))
    blind_manifest = {x["opaque_id"]: x for x in json.loads((wave_root / "blind_manifest.json").read_text(encoding="utf-8"))}

    t0_map = {p["opaque_id"]: p for p in t0_summary["papers"]}
    cross_oids = set()
    for cd in t0_summary.get("cross_paper_image_dups", []):
        cross_oids.add(cd.get("paper_a"))
        cross_oids.add(cd.get("paper_b"))

    routed_l3: list[dict[str, Any]] = []
    routed_l2_serious: list[dict[str, Any]] = []
    routed_t0_hp: list[dict[str, Any]] = []
    unrouted_pool: list[dict[str, Any]] = []

    for r in t1_list:
        oid = r["opaque_id"]
        t0 = t0_map.get(oid, {})
        triage_cls = r.get("triage_tier", "clean")
        entry = {
            "opaque_id": oid,
            "tier1_triage": triage_cls,
            "tier1_level": r.get("overall_evidence_level", 0),
            "tier0_score": t0.get("tier0_score", 0),
            "tier0_flags": t0.get("tier0_flags", []),
            "text_chars": t0.get("text_chars", 0),
            "supplements_count": t0.get("supplements_count", 0),
            "packet_path": t0.get("packet_path"),
            "text_path": t0.get("text_path"),
        }
        if triage_cls == "L3_misconduct":
            entry["routing_group"] = "L3_misconduct_candidate"
            routed_l3.append(entry)
        elif triage_cls == "L2_serious":
            entry["routing_group"] = "L2_serious_error_candidate"
            routed_l2_serious.append(entry)
        elif t0.get("high_precision_trigger") or oid in cross_oids:
            entry["routing_group"] = "tier0_high_precision_trigger"
            routed_t0_hp.append(entry)
        else:
            unrouted_pool.append(entry)

    # Compact 5% stratified random calibration check of remaining L2_minor / L0-1 papers
    rng = random.Random(20261220 + args.wave * 17)
    rng.shuffle(unrouted_pool)
    n_cal = min(len(unrouted_pool), max(5, math.ceil(0.05 * len(unrouted_pool)))) if unrouted_pool else 0
    sampled_cal = []
    for x in unrouted_pool[:n_cal]:
        x["routing_group"] = "calibration_5pct_clean_audit"
        sampled_cal.append(x)

    queue = sorted(routed_l3 + routed_l2_serious + routed_t0_hp + sampled_cal, key=lambda x: x["opaque_id"])

    # Stage opaque figure SYMLINKS (saves disk space while hiding DOIs!)
    fig_root = wave_root / "tier2_figures"
    fig_root.mkdir(parents=True, exist_ok=True)
    ev_dir = rep_root / "evidence_images"

    for q in queue:
        oid = q["opaque_id"]
        pdir = Path(blind_manifest[oid]["local_dir"])
        proc_dir = pdir / "processed"
        out_fig_dir = fig_root / oid
        out_fig_dir.mkdir(parents=True, exist_ok=True)

        staged_figs: list[str] = []
        src_imgs = sorted(proc_dir.glob("main_img*.png")) if proc_dir.is_dir() else []
        for idx, src in enumerate(src_imgs[:12], 1):
            dst = out_fig_dir / f"fig_{idx:02d}.png"
            if not dst.exists() and not dst.is_symlink():
                os.symlink(src.resolve(), dst)
            staged_figs.append(str(dst.absolute()))

        overlays = sorted(str(p.resolve()) for p in ev_dir.glob(f"*{oid}*.png")) if ev_dir.is_dir() else []
        q["staged_figures"] = staged_figs
        q["evidence_overlays"] = overlays

    out_path = rep_root / "tier2_queue.json"
    out_path.write_text(
        json.dumps(
            {
                "wave": args.wave,
                "total_tier1_papers": len(t1_list),
                "routed_l3": len(routed_l3),
                "routed_l2_serious": len(routed_l2_serious),
                "routed_t0_hp": len(routed_t0_hp),
                "sampled_5pct_clean": len(sampled_cal),
                "unrouted_minor_or_clean": len(unrouted_pool) - len(sampled_cal),
                "total_tier2_queue": len(queue),
                "queue": queue,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(
        f"Prepared v2 Wave {args.wave} FOCUSED Tier 2 queue: total={len(queue)} / {len(t1_list)} "
        f"(L3={len(routed_l3)}, L2_serious={len(routed_l2_serious)}, Tier0_HP={len(routed_t0_hp)}, 5%_clean_cal={len(sampled_cal)}; "
        f"skipped {len(unrouted_pool) - len(sampled_cal)} L2_minor/L0-1 papers)"
    )


if __name__ == "__main__":
    main()
