"""v2 Tier 0 Deterministic Forensics + Zero-Truncation Blinding + O(N) pHash-Bucketed Cross-Paper Photo Scan + Offline RW Bibliography Check."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any
import pandas as pd

from ento_audit.checks.rawdata_forensics import analyze_supplementary_tables
from ento_audit.checks.stats_forensics import analyze_paper_stats
from ento_audit.checks.text_and_bio_forensics import (
    check_cited_retractions,
    extract_dois_from_text,
    load_rw_map,
    load_tortured_phrases,
    scan_bio_and_reproducibility,
    scan_tortured_phrases,
)
from ento_audit.checks.tier0_v2 import (
    compare_photo_signatures,
    compute_photo_signature,
    detect_excel_digit_splicing,
    detect_integer_pct_sd_templates,
    detect_text_masked_copymove,
    detect_zero_variance_pvalues,
    run_table_and_stat_forensics,
    run_wired_grim_and_pct_check,
)
from ento_audit.phase1_gate_and_lock import (
    build_zero_truncation_blinded_text,
    inject_synthetic_perturbation,
)
from ento_audit.phase1_run_tier0 import (
    _sanitize_raw_res,
    collect_paper_images,
    collect_supplements,
    load_paper_text,
)


def _build_rw_title_prefix_index() -> dict[str, list[tuple[str, dict[str, Any]]]]:
    rw_df = pd.read_csv("data/retraction_watch/retraction_watch.csv", low_memory=False)
    rw_df["doi_clean"] = rw_df["OriginalPaperDOI"].astype(str).str.lower().str.strip()
    prefix_idx: dict[str, list[tuple[str, dict[str, Any]]]] = {}
    for _, row in rw_df.iterrows():
        t = str(row.get("Title") or "").strip()
        if len(t) < 45:
            continue
        nt = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", t.lower())).strip()
        toks = nt.split()
        if len(toks) >= 6:
            prefix_idx.setdefault(" ".join(toks[:5]), []).append((
                nt,
                {
                    "cited_doi": str(row.get("doi_clean", "")),
                    "title": t[:140],
                    "rw_nature": str(row.get("RetractionNature", "")),
                    "rw_date": str(row.get("RetractionDate", "")),
                    "rw_reason": str(row.get("Reason", ""))[:200],
                },
            ))
    return prefix_idx


def _scan_rw_titles(blinded_text: str, own_doi: str, own_title: str, existing_dois: set[str], prefix_idx: dict[str, list[tuple[str, dict[str, Any]]]]) -> list[dict[str, Any]]:
    own_t_norm = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", (own_title or "").lower())).strip()
    ref_tail = blinded_text[int(len(blinded_text) * 0.50) :]
    ref_norm = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", ref_tail.lower())).strip()
    words = ref_norm.split()
    hits = []
    seen_titles = set()
    for i in range(max(0, len(words) - 5)):
        key = " ".join(words[i : i + 5])
        if key in prefix_idx:
            win = " ".join(words[i : i + 30])
            for nt, info in prefix_idx[key]:
                if nt == own_t_norm or info["cited_doi"] == own_doi:
                    continue
                if nt in win and info["cited_doi"] not in existing_dois and info["title"].lower() not in seen_titles:
                    existing_dois.add(info["cited_doi"])
                    seen_titles.add(info["title"].lower())
                    hits.append({"match_method": "title_in_refs", **info})
    return hits


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wave", type=int, default=1)
    args = parser.parse_args()

    wave_root = Path(f"data/v2/wave{args.wave}")
    rep_root = Path(f"reports/v2/wave{args.wave}")
    rep_root.mkdir(parents=True, exist_ok=True)
    tier1_dir = wave_root / "tier1_inputs"
    tier1_dir.mkdir(parents=True, exist_ok=True)
    evidence_dir = rep_root / "evidence_images"
    evidence_dir.mkdir(parents=True, exist_ok=True)

    sealed_map = json.loads((wave_root / "SEALED_KEY_MAP.json").read_text(encoding="utf-8"))
    rw_map = load_rw_map()
    prefix_idx = _build_rw_title_prefix_index()
    tortured = load_tortured_phrases()

    summary_rows: list[dict[str, Any]] = []
    all_sigs: list[dict[str, Any]] = []
    watermark_leaks = 0

    for idx, rec in enumerate(sealed_map, 1):
        oid = rec["opaque_id"]
        paper_dir = Path(rec["local_dir"])
        real_doi = (rec.get("source_donor_doi") or rec["doi"]).lower().strip()
        is_synth = rec["cohort"] == "synthetic_control"

        raw_text = load_paper_text(paper_dir)
        blinded_text = build_zero_truncation_blinded_text(raw_text, rec.get("title", ""), real_doi)
        if is_synth:
            blinded_text, _ = inject_synthetic_perturbation(blinded_text, rec["synthetic_kind"])

        if re.search(r"\bRETRACTED\s+ARTICLE\b|this article has been retracted", blinded_text, re.IGNORECASE):
            watermark_leaks += 1
            blinded_text = re.sub(r"\bRETRACTED\s+ARTICLE\b|this article has been retracted", "", blinded_text, flags=re.IGNORECASE)

        txt_path = tier1_dir / f"{oid}_blinded.txt"
        txt_path.write_text(blinded_text, encoding="utf-8")

        images = collect_paper_images(paper_dir)
        supps = collect_supplements(paper_dir)

        stat_res = analyze_paper_stats(blinded_text)
        grim_res = run_wired_grim_and_pct_check(blinded_text)
        tbl_res = run_table_and_stat_forensics(blinded_text)
        raw_res = _sanitize_raw_res(analyze_supplementary_tables(supps), oid)
        digit_splice_hits = detect_excel_digit_splicing(supps)
        int_pct_sd_hits = detect_integer_pct_sd_templates(blinded_text)
        zero_var_p_hits = detect_zero_variance_pvalues(blinded_text)
        tort_hits = scan_tortured_phrases(blinded_text, tortured)
        cited_ret_txt = check_cited_retractions(blinded_text, real_doi, rw_map)
        title_rw_hits = _scan_rw_titles(
            blinded_text,
            real_doi,
            rec.get("title", ""),
            {h["cited_doi"] for h in cited_ret_txt["cited_retracted"]},
            prefix_idx,
        )
        all_cited_ret = cited_ret_txt["cited_retracted"] + title_rw_hits
        bio_res = scan_bio_and_reproducibility(blinded_text)

        cm_hits = []
        sigs = []
        for im in images:
            hit = detect_text_masked_copymove(im, evidence_dir, oid)
            if hit:
                cm_hits.append(hit)
            s = compute_photo_signature(im)
            if s is not None:
                s["opaque_id"] = oid
                s["source_dir"] = str(paper_dir.resolve())
                sigs.append(s)

        intra_dups = []
        for i in range(len(sigs)):
            for j in range(i + 1, len(sigs)):
                res = compare_photo_signatures(
                    sigs[i], sigs[j], evidence_dir, f"{oid}_dup_{Path(sigs[i]['path']).stem}_vs_{Path(sigs[j]['path']).stem}"
                )
                if res:
                    intra_dups.append(res)

        if not is_synth:
            all_sigs.extend(sigs)

        img_res = {
            "images_analyzed": len(sigs),
            "text_masked_copymove_hits": cm_hits,
            "intra_paper_duplicate_pairs": intra_dups,
        }

        # High-precision deterministic trigger classification for v2 focused triage!
        pts = 0
        flags: list[str] = []
        high_precision_trigger = False
        if stat_res["statcheck"]["decision_errors"] > 0:
            pts += 3; flags.append(f"statcheck_decision_errors:{stat_res['statcheck']['decision_errors']}"); high_precision_trigger = True
        elif stat_res["statcheck"]["mismatches"] > 0:
            pts += 1; flags.append(f"statcheck_mismatches:{stat_res['statcheck']['mismatches']}")
        if grim_res["total_grim_flags"] > 0:
            pts += 3; flags.append(f"grim_or_pct_fails:{grim_res['total_grim_flags']}"); high_precision_trigger = True
        if tbl_res["dup_shuffled_table_rows"]:
            pts += 4; flags.append(f"dup_shuffled_rows:{len(tbl_res['dup_shuffled_table_rows'])}"); high_precision_trigger = True
        if tbl_res["impossible_posthoc_separations"]:
            pts += 3; flags.append(f"impossible_posthoc:{len(tbl_res['impossible_posthoc_separations'])}"); high_precision_trigger = True
        if tbl_res["synthetic_step_tables"]:
            pts += 4; flags.append(f"synthetic_step_tables:{len(tbl_res['synthetic_step_tables'])}"); high_precision_trigger = True
        if tbl_res["yates_chi2_on_percentages_cue"]:
            pts += 2; flags.append("yates_chi2_on_pct"); high_precision_trigger = True
        if digit_splice_hits:
            pts += 5; flags.append(f"excel_digit_splicing:{len(digit_splice_hits)}"); high_precision_trigger = True
        if int_pct_sd_hits:
            pts += 5; flags.append(f"hardcoded_pct_sd_template:{len(int_pct_sd_hits)}"); high_precision_trigger = True
        if zero_var_p_hits:
            pts += 4; flags.append(f"zero_variance_pvalue:{len(zero_var_p_hits)}"); high_precision_trigger = True
        if cm_hits:
            pts += 4; flags.append(f"masked_copymove:{len(cm_hits)}"); high_precision_trigger = True
        if intra_dups:
            pts += 4; flags.append(f"intra_paper_img_dup:{len(intra_dups)}"); high_precision_trigger = True
        if tort_hits:
            pts += 3; flags.append(f"tortured_phrases:{len(tort_hits)}"); high_precision_trigger = True
        if all_cited_ret:
            pts += 2; flags.append(f"cites_retracted:{len(all_cited_ret)}")
        if raw_res["anomalies_count"] > 0:
            pts += 2; flags.append(f"rawdata_anomalies:{raw_res['anomalies_count']}")
        if stat_res["p_clustering"]["suspicious_caliper"]:
            pts += 2; flags.append("p_value_caliper_clustering")
        if stat_res["entomology_design"]["lc50_missing_abbott_flag"]:
            pts += 1; flags.append("lc50_missing_abbott")
        if bio_res["impossible_gps_coords"]:
            pts += 2; flags.append("impossible_gps")

        packet = {
            "opaque_id": oid,
            "text_chars": len(blinded_text),
            "raw_text_chars": len(raw_text),
            "coverage_pct": round(100.0 * len(blinded_text) / max(1, len(raw_text)), 1),
            "supplements_count": len(supps),
            "tier0_score": pts,
            "high_precision_trigger": high_precision_trigger,
            "tier0_flags": flags,
            "stats": stat_res,
            "grim_and_pct": grim_res,
            "table_forensics": tbl_res,
            "images": img_res,
            "rawdata": raw_res,
            "excel_digit_splicing": digit_splice_hits,
            "hardcoded_pct_sd_templates": int_pct_sd_hits,
            "zero_variance_pvalues": zero_var_p_hits,
            "tortured_phrases": tort_hits,
            "cited_retractions": {"count": len(all_cited_ret), "items": all_cited_ret},
            "bio_repro": bio_res,
        }
        pkt_path = tier1_dir / f"{oid}_tier0_packet.json"
        pkt_path.write_text(json.dumps(packet, indent=2, default=str), encoding="utf-8")

        summary_rows.append({
            "opaque_id": oid,
            "packet_path": str(pkt_path.resolve()),
            "text_path": str(txt_path.resolve()),
            "text_chars": len(blinded_text),
            "coverage_pct": packet["coverage_pct"],
            "images_analyzed": len(sigs),
            "supplements_count": len(supps),
            "tier0_score": pts,
            "high_precision_trigger": high_precision_trigger,
            "tier0_flags": flags,
        })
        if idx % 25 == 0 or idx == len(sealed_map):
            print(f"  [{idx:03d}/{len(sealed_map)}] Tier 0 v2 complete (last={oid}, score={pts}, trigger={high_precision_trigger}, flags={flags})", flush=True)

    # O(N) Multi-Band pHash-Bucketed Cross-Paper Photo Scan (excludes publisher logos appearing in >=4 papers!)
    print(f"\nRunning pHash-bucketed cross-paper photo scan across {len(all_sigs)} photographic figures...", flush=True)
    ph_counts: dict[str, set[str]] = {}
    for s in all_sigs:
        ph_counts.setdefault(s["phash_hex"], set()).add(s["opaque_id"])
    boilerplate_hashes = {h for h, oids in ph_counts.items() if len(oids) >= 4}
    filtered = [s for s in all_sigs if s["phash_hex"] not in boilerplate_hashes]

    # 4-band LSH over 16-hex-char (64-bit) pHash (any pair within Hamming <= 10 shares at least one 4-hex band most of the time; also exact scan if <= 600 photos)
    cross_dups = []
    checked_pairs: set[tuple[int, int]] = set()
    if len(filtered) <= 650:
        cand_pairs = [(i, j) for i in range(len(filtered)) for j in range(i + 1, len(filtered))]
    else:
        buckets: dict[tuple[int, str], list[int]] = {}
        for idx_s, s in enumerate(filtered):
            for hv in s["phash_variants"]:
                hx = str(hv)
                for b in range(4):
                    buckets.setdefault((b, hx[b * 4 : (b + 1) * 4]), []).append(idx_s)
        cand_pairs = []
        for idxs in buckets.values():
            if len(idxs) > 25:
                continue
            for a in range(len(idxs)):
                for b in range(a + 1, len(idxs)):
                    pair = (min(idxs[a], idxs[b]), max(idxs[a], idxs[b]))
                    if pair not in checked_pairs:
                        checked_pairs.add(pair)
                        cand_pairs.append(pair)

    for i, j in cand_pairs:
        if filtered[i]["opaque_id"] == filtered[j]["opaque_id"] or filtered[i]["source_dir"] == filtered[j]["source_dir"]:
            continue
        min_h = min(filtered[i]["phash"] - hv for hv in filtered[j]["phash_variants"])
        if min_h <= 9:
            res = compare_photo_signatures(
                filtered[i], filtered[j], evidence_dir, f"CROSS_{filtered[i]['opaque_id']}_vs_{filtered[j]['opaque_id']}"
            )
            if res:
                res["paper_a"] = filtered[i]["opaque_id"]
                res["paper_b"] = filtered[j]["opaque_id"]
                cross_dups.append(res)

    (tier1_dir / "index.json").write_text(json.dumps(summary_rows, indent=2), encoding="utf-8")
    out_summary = rep_root / "tier0_v2_summary.json"
    out_summary.write_text(
        json.dumps(
            {
                "wave": args.wave,
                "papers_count": len(summary_rows),
                "watermark_leaks_sanitized": watermark_leaks,
                "cross_paper_image_dups": cross_dups,
                "papers": summary_rows,
            },
            indent=2,
            default=str,
        ),
        encoding="utf-8",
    )
    hp_n = sum(1 for r in summary_rows if r["high_precision_trigger"])
    print(f"\nWave {args.wave} Tier 0 v2 DONE: {len(summary_rows)} papers | high-precision triggers={hp_n} | cross-paper photo matches={len(cross_dups)} | avg coverage={sum(r['coverage_pct'] for r in summary_rows)/len(summary_rows):.1f}%")


if __name__ == "__main__":
    main()
