"""Prepare Phase 1 Tier 2 Deep Verification & Adversarial Skeptic Queue (STRICTLY BLINDED).

Routes:
1. ALL papers with Tier 1 level >= 2 OR needs_tier2_deep_audit OR high-signal Tier 0 v2 score >= 3.
2. Mandatory stratified 20% random sample of Tier-1-Clean (L0/L1) papers (stratified by length >=60k vs <60k chars)
   to empirically measure our false-negative rate on long high-impact papers!

Also stages opaque figure PNGs under data/phase1/tier2_figures/{opaque_id}/ so NO DOI/journal leaks into Tier 2 prompts.
"""

from __future__ import annotations

import json
import math
import random
import shutil
from pathlib import Path
from typing import Any


def main() -> None:
    t1_list = json.loads(Path("reports/phase1/tier1_results.json").read_text(encoding="utf-8"))
    t0_summary = json.loads(Path("reports/phase1/tier0_v2_summary.json").read_text(encoding="utf-8"))
    blind_manifest = {x["opaque_id"]: x for x in json.loads(Path("data/phase1/blind_manifest.json").read_text(encoding="utf-8"))}

    t0_map = {p["opaque_id"]: p for p in t0_summary["papers"]}
    cross_dups = t0_summary.get("cross_paper_image_dups", [])
    cross_oids = set()
    for cd in cross_dups:
        cross_oids.add(cd.get("paper_a"))
        cross_oids.add(cd.get("paper_b"))

    flagged: list[dict[str, Any]] = []
    clean_pool: list[dict[str, Any]] = []

    for r in t1_list:
        oid = r["opaque_id"]
        t0 = t0_map.get(oid, {})
        is_flagged = (
            r["overall_evidence_level"] >= 2
            or r.get("needs_tier2_deep_audit", False)
            or t0.get("tier0_score", 0) >= 3
            or oid in cross_oids
        )
        entry = {
            "opaque_id": oid,
            "tier1_level": r["overall_evidence_level"],
            "tier1_class": r["primary_issue_class"],
            "tier0_score": t0.get("tier0_score", 0),
            "tier0_flags": t0.get("tier0_flags", []),
            "text_chars": t0.get("text_chars", 0),
            "supplements_count": t0.get("supplements_count", 0),
            "packet_path": t0.get("packet_path"),
            "text_path": t0.get("text_path"),
        }
        if is_flagged:
            entry["routing_group"] = "flagged_tier0_or_tier1"
            flagged.append(entry)
        else:
            clean_pool.append(entry)

    # Mandatory Stratified 20% Random Sample of Tier-1-Clean papers (long >=60k vs standard <60k)
    rng = random.Random(20261214)
    long_clean = [x for x in clean_pool if x["text_chars"] >= 60_000]
    std_clean = [x for x in clean_pool if x["text_chars"] < 60_000]
    rng.shuffle(long_clean)
    rng.shuffle(std_clean)

    n_long = min(len(long_clean), max(1, math.ceil(0.20 * len(long_clean)))) if long_clean else 0
    n_std = min(len(std_clean), max(1, math.ceil(0.20 * len(std_clean)))) if std_clean else 0
    sampled_clean = []
    for x in long_clean[:n_long] + std_clean[:n_std]:
        x["routing_group"] = "stratified_20pct_clean_audit"
        sampled_clean.append(x)

    queue = sorted(flagged + sampled_clean, key=lambda x: x["opaque_id"])

    # Stage opaque figure PNGs + evidence overlays for multimodal inspection (ZERO DOI leak!)
    fig_root = Path("data/phase1/tier2_figures")
    fig_root.mkdir(parents=True, exist_ok=True)
    ev_dir = Path("reports/phase1/evidence_images_v2")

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
            if not dst.exists():
                shutil.copy2(src, dst)
            staged_figs.append(str(dst.resolve()))

        overlays = sorted(str(p.resolve()) for p in ev_dir.glob(f"*{oid}*.png")) if ev_dir.is_dir() else []
        q["staged_figures"] = staged_figs
        q["evidence_overlays"] = overlays

    out_path = Path("reports/phase1/tier2_queue.json")
    out_path.write_text(
        json.dumps(
            {
                "total_tier1_papers": len(t1_list),
                "flagged_count": len(flagged),
                "clean_pool_count": len(clean_pool),
                "sampled_clean_count": len(sampled_clean),
                "sampled_clean_long_count": n_long,
                "sampled_clean_std_count": n_std,
                "total_tier2_queue": len(queue),
                "queue": queue,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Prepared Phase 1 Tier 2 queue: total={len(queue)} (flagged={len(flagged)} + 20% random clean={len(sampled_clean)} [long={n_long}, std={n_std}] out of {len(clean_pool)} clean)")


if __name__ == "__main__":
    main()
