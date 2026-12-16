"""Phase 1 Tier 0 v2 Deterministic Forensics + Zero-Truncation Triple-Blind Tier 1 Packager (115 Papers)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any
import pymupdf

from ento_audit.checks.rawdata_forensics import analyze_supplementary_tables
from ento_audit.checks.stats_forensics import analyze_paper_stats
from ento_audit.checks.text_and_bio_forensics import (
    check_cited_retractions,
    load_rw_map,
    load_tortured_phrases,
    scan_bio_and_reproducibility,
    scan_tortured_phrases,
)
from ento_audit.checks.tier0_v2 import (
    compare_photo_signatures,
    compute_photo_signature,
    detect_text_masked_copymove,
    run_table_and_stat_forensics,
    run_wired_grim_and_pct_check,
)
from ento_audit.phase1_gate_and_lock import (
    build_zero_truncation_blinded_text,
    inject_synthetic_perturbation,
)


def extract_embedded_pdf_images(pdf_path: Path, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []
    seen_xrefs: set[int] = set()
    try:
        doc = pymupdf.open(str(pdf_path))
        for page_idx in range(len(doc)):
            for img_info in doc.get_page_images(page_idx):
                xref = img_info[0]
                if xref in seen_xrefs:
                    continue
                seen_xrefs.add(xref)
                base = doc.extract_image(xref)
                w, h = base.get("width", 0), base.get("height", 0)
                if w < 120 or h < 120:
                    continue
                ext = base.get("ext", "png")
                out = out_dir / f"p{page_idx+1}_xref{xref}.{ext}"
                if not out.exists():
                    out.write_bytes(base["image"])
                saved.append(out)
        doc.close()
    except Exception:
        pass
    return saved


def load_paper_text(paper_dir: Path) -> str:
    proc_dir = paper_dir / "processed"
    texts: list[str] = []
    if proc_dir.is_dir():
        for txt in sorted(proc_dir.glob("*.txt")):
            if txt.name.endswith(".parsed.txt"):
                continue
            texts.append(txt.read_text(encoding="utf-8", errors="ignore"))
    if texts:
        return "\n\n".join(texts)

    for xmlf in sorted(paper_dir.glob("*.xml")) + sorted(paper_dir.glob("*.nxml")):
        texts.append(xmlf.read_text(encoding="utf-8", errors="ignore"))
    if texts:
        return "\n\n".join(texts)

    for pdf in sorted(paper_dir.glob("*.pdf")):
        try:
            doc = pymupdf.open(str(pdf))
            texts.append("\n".join(page.get_text("text") for page in doc))
            doc.close()
        except Exception:
            pass
    return "\n\n".join(texts)


def collect_paper_images(paper_dir: Path) -> list[Path]:
    proc_dir = paper_dir / "processed"
    imgs: list[Path] = []
    if proc_dir.is_dir():
        imgs = sorted(p for p in proc_dir.glob("main_img*.png") if p.is_file())
        if not imgs:
            imgs = sorted(p for p in proc_dir.glob("*_img*.png") if p.is_file())
        if not imgs:
            imgs = sorted(p for p in (proc_dir / "figures").glob("*_img*.png") if p.is_file())
    if not imgs:
        emb_dir = paper_dir / "embedded_imgs"
        for pdf in sorted(paper_dir.glob("main.pdf")):
            if pdf.stat().st_size > 12_000:
                imgs.extend(extract_embedded_pdf_images(pdf, emb_dir))
    return imgs


def collect_supplements(paper_dir: Path) -> list[Path]:
    exts = {".csv", ".tsv", ".xlsx", ".xls"}
    return sorted(p for p in paper_dir.rglob("*") if p.is_file() and p.suffix.lower() in exts)


def _sanitize_raw_res(raw_res: dict[str, Any], opaque_id: str) -> dict[str, Any]:
    """Strip directory paths/DOIs from supplement filenames inside blinded packets."""
    san = dict(raw_res)
    if "files" in san:
        san["files"] = [
            {**f, "file": f"{opaque_id}_supp_{i+1}{Path(f.get('file', '')).suffix}"}
            for i, f in enumerate(san["files"])
        ]
    return san


def main() -> None:
    sealed_map = json.loads(Path("data/phase1/SEALED_KEY_MAP.json").read_text(encoding="utf-8"))
    rw_map = load_rw_map()
    tortured = load_tortured_phrases()

    # Optional pre-computed network checks (if phase1_network_checks.py has already run)
    net_path = Path("reports/phase1/network_checks.json")
    net_map = json.loads(net_path.read_text(encoding="utf-8")) if net_path.exists() else {}

    tier1_dir = Path("data/phase1/tier1_inputs")
    tier1_dir.mkdir(parents=True, exist_ok=True)
    evidence_dir = Path("reports/phase1/evidence_images_v2")
    evidence_dir.mkdir(parents=True, exist_ok=True)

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

        # Strict blinding leak self-check!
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
        tort_hits = scan_tortured_phrases(blinded_text, tortured)
        cited_ret_txt = check_cited_retractions(blinded_text, real_doi, rw_map)
        bio_res = scan_bio_and_reproducibility(blinded_text)

        # Text-masked 300 PPI photo/microscopy copy-move + intra-paper photo duplication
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
                    sigs[i],
                    sigs[j],
                    evidence_dir,
                    f"{oid}_dup_{Path(sigs[i]['path']).stem}_vs_{Path(sigs[j]['path']).stem}",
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

        net_info = net_map.get(oid, {})
        oa_cited_ret = net_info.get("openalex_cited_retractions", {"ref_count_checked": 0, "retracted_refs_count": 0, "retracted_refs": []})
        ncbi_info = net_info.get("ncbi_verification", {"checked": 0, "dead_accessions": [], "verified": []})

        # Compute deterministic Tier 0 v2 suspicion score (strictly blinded!)
        pts = 0
        flags: list[str] = []
        if stat_res["statcheck"]["decision_errors"] > 0:
            pts += 3
            flags.append(f"statcheck_decision_errors:{stat_res['statcheck']['decision_errors']}")
        elif stat_res["statcheck"]["mismatches"] > 0:
            pts += 1
            flags.append(f"statcheck_mismatches:{stat_res['statcheck']['mismatches']}")
        if grim_res["total_grim_flags"] > 0:
            pts += 3
            flags.append(f"grim_or_pct_fails:{grim_res['total_grim_flags']}")
        if tbl_res["dup_shuffled_table_rows"]:
            pts += 4
            flags.append(f"dup_shuffled_rows:{len(tbl_res['dup_shuffled_table_rows'])}")
        if tbl_res["impossible_posthoc_separations"]:
            pts += 3
            flags.append(f"impossible_posthoc:{len(tbl_res['impossible_posthoc_separations'])}")
        if tbl_res["synthetic_step_tables"]:
            pts += 4
            flags.append(f"synthetic_step_tables:{len(tbl_res['synthetic_step_tables'])}")
        if tbl_res["yates_chi2_on_percentages_cue"]:
            pts += 2
            flags.append("yates_chi2_on_pct")
        if stat_res["p_clustering"]["suspicious_caliper"]:
            pts += 2
            flags.append("p_value_caliper_clustering")
        if stat_res["entomology_design"]["lc50_missing_abbott_flag"]:
            pts += 1
            flags.append("lc50_missing_abbott")
        if cm_hits:
            pts += 4
            flags.append(f"masked_copymove:{len(cm_hits)}")
        if intra_dups:
            pts += 4
            flags.append(f"intra_paper_img_dup:{len(intra_dups)}")
        if raw_res["anomalies_count"] > 0:
            pts += 2
            flags.append(f"rawdata_anomalies:{raw_res['anomalies_count']}")
        if tort_hits:
            pts += 3
            flags.append(f"tortured_phrases:{len(tort_hits)}")
        tot_cited_ret = max(cited_ret_txt["cited_retracted_count"], oa_cited_ret.get("retracted_refs_count", 0))
        if tot_cited_ret > 0:
            pts += 2
            flags.append(f"cites_retracted:{tot_cited_ret}")
        if ncbi_info.get("dead_accessions"):
            pts += 3
            flags.append(f"dead_ncbi_accessions:{len(ncbi_info['dead_accessions'])}")
        if bio_res["impossible_gps_coords"]:
            pts += 2
            flags.append("impossible_gps")
        if bio_res["data_upon_request_only"]:
            pts += 1
            flags.append("data_upon_request_only")

        packet = {
            "opaque_id": oid,
            "text_chars": len(blinded_text),
            "raw_text_chars": len(raw_text),
            "coverage_pct": round(100.0 * len(blinded_text) / max(1, len(raw_text)), 1),
            "supplements_count": len(supps),
            "tier0_score": pts,
            "tier0_flags": flags,
            "stats": stat_res,
            "grim_and_pct": grim_res,
            "table_forensics": tbl_res,
            "images": img_res,
            "rawdata": raw_res,
            "tortured_phrases": tort_hits,
            "cited_retractions_text": cited_ret_txt,
            "cited_retractions_openalex": oa_cited_ret,
            "bio_repro": bio_res,
            "ncbi_verification": ncbi_info,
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
            "tier0_flags": flags,
        })
        if idx % 15 == 0 or idx == len(sealed_map):
            print(f"  [{idx:03d}/{len(sealed_map)}] Tier 0 v2 complete (last={oid}, score={pts}, imgs={len(sigs)}, flags={flags})", flush=True)

    # Cross-paper photo/microscopy duplication check across all 110 unique real papers (auto-exclude publisher logos appearing in >=4 papers!)
    print(f"\nRunning cross-paper photo scan across {len(all_sigs)} photographic figures...", flush=True)
    ph_counts: dict[str, set[str]] = {}
    for s in all_sigs:
        ph_counts.setdefault(s["phash_hex"], set()).add(s["opaque_id"])
    boilerplate_hashes = {h for h, oids in ph_counts.items() if len(oids) >= 4}
    filtered_sigs = [s for s in all_sigs if s["phash_hex"] not in boilerplate_hashes]

    cross_dups = []
    for i in range(len(filtered_sigs)):
        for j in range(i + 1, len(filtered_sigs)):
            if filtered_sigs[i]["opaque_id"] == filtered_sigs[j]["opaque_id"]:
                continue
            if filtered_sigs[i]["source_dir"] == filtered_sigs[j]["source_dir"]:
                continue
            min_h = min(filtered_sigs[i]["phash"] - hv for hv in filtered_sigs[j]["phash_variants"])
            if min_h <= 10:
                res = compare_photo_signatures(
                    filtered_sigs[i],
                    filtered_sigs[j],
                    evidence_dir,
                    f"CROSS_{filtered_sigs[i]['opaque_id']}_vs_{filtered_sigs[j]['opaque_id']}",
                )
                if res:
                    res["paper_a"] = filtered_sigs[i]["opaque_id"]
                    res["paper_b"] = filtered_sigs[j]["opaque_id"]
                    cross_dups.append(res)

    (tier1_dir / "index.json").write_text(json.dumps(summary_rows, indent=2), encoding="utf-8")
    out_summary = Path("reports/phase1/tier0_v2_summary.json")
    out_summary.parent.mkdir(parents=True, exist_ok=True)
    out_summary.write_text(
        json.dumps(
            {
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
    high_sig = [r for r in summary_rows if r["tier0_score"] >= 3]
    print(f"\nTier 0 v2 DONE: {len(summary_rows)} papers packaged | high-signal (>=3 pts): {len(high_sig)} | cross-paper img dups: {len(cross_dups)} | avg coverage: {sum(r['coverage_pct'] for r in summary_rows)/len(summary_rows):.1f}%")


if __name__ == "__main__":
    main()
