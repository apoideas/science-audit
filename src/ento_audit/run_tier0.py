"""Run Tier 0 deterministic forensics across the locked Phase 0 20-paper cohort."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
import fitz  # PyMuPDF

from ento_audit.checks.image_forensics import analyze_paper_images, compare_two_images
from ento_audit.checks.rawdata_forensics import analyze_supplementary_tables
from ento_audit.checks.stats_forensics import analyze_paper_stats
from ento_audit.checks.text_and_bio_forensics import (
    check_cited_retractions,
    load_rw_map,
    load_tortured_phrases,
    scan_bio_and_reproducibility,
    scan_tortured_phrases,
)


def extract_embedded_pdf_images(pdf_path: Path, out_dir: Path) -> list[Path]:
    """Extract lossless embedded raster images directly from PDF XObjects."""
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []
    seen_xrefs: set[int] = set()
    try:
        doc = fitz.open(str(pdf_path))
        for page_idx in range(len(doc)):
            for img_info in doc.get_page_images(page_idx):
                xref = img_info[0]
                if xref in seen_xrefs:
                    continue
                seen_xrefs.add(xref)
                base = doc.extract_image(xref)
                w, h = base.get("width", 0), base.get("height", 0)
                if w < 100 or h < 100:
                    continue
                ext = base.get("ext", "png")
                out = out_dir / f"p{page_idx+1}_xref{xref}.{ext}"
                out.write_bytes(base["image"])
                saved.append(out)
        doc.close()
    except Exception:
        pass
    return saved


def load_paper_text(paper_dir: Path) -> str:
    """Load extracted text from paper-processing outputs, falling back to JATS XML / PyMuPDF."""
    proc_dir = paper_dir / "processed"
    texts: list[str] = []
    if proc_dir.is_dir():
        for txt in sorted(proc_dir.glob("*.txt")):
            if txt.name.endswith(".parsed.txt"):
                continue
            texts.append(txt.read_text(encoding="utf-8", errors="ignore"))
    if texts:
        return "\n\n".join(texts)

    # Fallback: XML or PDF directly
    for xmlf in sorted(paper_dir.glob("*.xml")) + sorted(paper_dir.glob("*.nxml")):
        texts.append(xmlf.read_text(encoding="utf-8", errors="ignore"))
    if texts:
        return "\n\n".join(texts)

    for pdf in sorted(paper_dir.glob("*.pdf")):
        try:
            doc = fitz.open(str(pdf))
            texts.append("\n".join(page.get_text("text") for page in doc))
            doc.close()
        except Exception:
            pass
    return "\n\n".join(texts)


def collect_paper_images(paper_dir: Path) -> list[Path]:
    """Use 300 PPI cropped figures from paper-processing (no self-comparison against raw PDF XObjects)."""
    proc_dir = paper_dir / "processed"
    imgs: list[Path] = []
    if proc_dir.is_dir():
        # Main paper figures only (avoid duplicating cropped figures with embedded XObjects)
        imgs = sorted(p for p in proc_dir.glob("main_img*.png") if p.is_file())
        if not imgs:
            imgs = sorted(p for p in proc_dir.glob("*_img*.png") if p.is_file())
    if not imgs:
        emb_dir = paper_dir / "embedded_imgs"
        for pdf in sorted(paper_dir.glob("main.pdf")):
            if pdf.stat().st_size > 5000:
                imgs.extend(extract_embedded_pdf_images(pdf, emb_dir))
    return imgs


def collect_supplements(paper_dir: Path) -> list[Path]:
    exts = {".csv", ".tsv", ".xlsx", ".xls"}
    found: list[Path] = []
    for p in paper_dir.rglob("*"):
        if p.is_file() and p.suffix.lower() in exts:
            found.append(p)
    return sorted(found)


def main() -> None:
    cohort_path = Path("data/sourcing/phase0_locked_20.json")
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))

    rw_map = load_rw_map()
    tortured = load_tortured_phrases()
    evidence_dir = Path("reports/evidence/images_cal")

    results: list[dict[str, Any]] = []
    all_sigs: list[dict[str, Any]] = []

    for idx, p in enumerate(cohort, 1):
        doi = p["doi"]
        paper_id = p["paper_id"]
        paper_dir = Path(p["local_dir"])
        print(f"[{idx:02d}/{len(cohort)}] Tier 0 forensics: {paper_id} ({doi})")

        text = load_paper_text(paper_dir)
        images = collect_paper_images(paper_dir)
        supps = collect_supplements(paper_dir)

        stat_res = analyze_paper_stats(text)
        img_res, sigs = analyze_paper_images(images, paper_id, evidence_dir)
        all_sigs.extend(sigs)
        raw_res = analyze_supplementary_tables(supps)
        tort_hits = scan_tortured_phrases(text, tortured)
        cited_ret = check_cited_retractions(text, doi, rw_map)
        bio_res = scan_bio_and_reproducibility(text)

        # Compute deterministic suspicion points (STRICTLY BLINDED to ground-truth retraction!)
        pts = 0
        flags: list[str] = []
        if stat_res["statcheck"]["decision_errors"] > 0:
            pts += 3
            flags.append(f"statcheck_decision_errors:{stat_res['statcheck']['decision_errors']}")
        elif stat_res["statcheck"]["mismatches"] > 0:
            pts += 1
            flags.append(f"statcheck_mismatches:{stat_res['statcheck']['mismatches']}")
        if stat_res["p_clustering"]["suspicious_caliper"]:
            pts += 2
            flags.append("p_value_caliper_clustering")
        if stat_res["entomology_design"]["lc50_missing_abbott_flag"]:
            pts += 1
            flags.append("lc50_missing_abbott")
        if img_res["intra_image_copymove_hits"]:
            pts += 4
            flags.append(f"intra_image_copymove:{len(img_res['intra_image_copymove_hits'])}")
        if img_res["intra_paper_duplicate_pairs"]:
            pts += 4
            flags.append(f"intra_paper_img_dup:{len(img_res['intra_paper_duplicate_pairs'])}")
        if raw_res["anomalies_count"] > 0:
            pts += 2
            flags.append(f"rawdata_anomalies:{raw_res['anomalies_count']}")
        if tort_hits:
            pts += 3
            flags.append(f"tortured_phrases:{len(tort_hits)}")
        if cited_ret["cited_retracted_count"] > 0:
            pts += 2
            flags.append(f"cites_retracted:{cited_ret['cited_retracted_count']}")
        if bio_res["impossible_gps_coords"]:
            pts += 2
            flags.append("impossible_gps")
        if bio_res["data_upon_request_only"]:
            pts += 1
            flags.append("data_upon_request_only")

        results.append(
            {
                "paper_id": paper_id,
                "doi": doi,
                "cohort": p["cohort"],
                "domain_tag": p["domain_tag"],
                "publication_year": p["publication_year"],
                "journal": p["journal"],
                "title": p["title"],
                "cited_by_count": p.get("cited_by_count"),
                "text_chars": len(text),
                "tier0_score": pts,
                "tier0_flags": flags,
                "stats": stat_res,
                "images": img_res,
                "rawdata": raw_res,
                "tortured_phrases": tort_hits,
                "cited_retractions": cited_ret,
                "bio_repro": bio_res,
                # Ground-truth kept separate for post-audit calibration only
                "_ground_truth_rw": rw_map.get(doi.lower().strip()),
            }
        )

    # Cross-paper image duplication check across all 20 papers!
    cross_dups = []
    for i in range(len(all_sigs)):
        for j in range(i + 1, len(all_sigs)):
            if all_sigs[i]["paper_id"] == all_sigs[j]["paper_id"]:
                continue
            # Fast pHash pre-filter before SIFT to stay instant
            min_h = min(all_sigs[i]["phash"] - hv for hv in all_sigs[j]["phash_variants"])
            if min_h <= 12:
                res = compare_two_images(
                    all_sigs[i],
                    all_sigs[j],
                    evidence_dir,
                    f"CROSS_{all_sigs[i]['paper_id']}_vs_{all_sigs[j]['paper_id']}",
                )
                if res:
                    res["paper_a"] = all_sigs[i]["paper_id"]
                    res["paper_b"] = all_sigs[j]["paper_id"]
                    cross_dups.append(res)

    out_path = Path("reports/tier0_summary.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps({"papers": results, "cross_paper_image_dups": cross_dups}, indent=2, default=str),
        encoding="utf-8",
    )
    print(f"\nSaved Tier 0 summary to {out_path} ({len(results)} papers, {len(cross_dups)} cross-paper image matches)")
    for r in results:
        print(
            f"  {r['paper_id']:6s} | {r['cohort']:16s} | score={r['tier0_score']:2d} | chars={r['text_chars']:6d} | imgs={r['images']['images_analyzed']:2d} | flags={r['tier0_flags']}"
        )


if __name__ == "__main__":
    main()

