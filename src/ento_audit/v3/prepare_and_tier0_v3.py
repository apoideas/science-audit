"""v3 Unified Local Pipeline for Targeted Audits:
1. Dual Gate (Title/DOI + Empirical/Meta) + Triple-Blind Locking (adds 5 un-watermarked synthetic traps)
2. 8-Worker Local PDF Decomposition
3. Full Tier 0 v3 + Tier 0 v4 Deterministic Forensics (flat-CV, non-PSD matrices, CLAHE-SIFT photo dups, self-citation, LLM leaks)
4. Smart Manuscript Trimmer (creates single-turn Tier 1 inputs, ~3x fewer tokens)
5. Split Tier 2A (Flash) / Tier 2B (Pro L3-Only) Queue Builder with Selective Vision!
"""

from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any
from ento_audit.analysis import EXPECTED_LEVEL, split_control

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
    detect_excel_digit_splicing,
    detect_integer_pct_sd_templates,
    detect_zero_variance_pvalues,
    run_table_and_stat_forensics,
    run_wired_grim_and_pct_check,
)
from ento_audit.phase1_gate_and_lock import (
    build_zero_truncation_blinded_text,
    inject_synthetic_perturbation,
    verify_pdf_title_or_doi,
)
from ento_audit.phase1_run_tier0 import (
    _sanitize_raw_res,
    collect_paper_images,
    collect_supplements,
    load_paper_text,
)
from ento_audit.v2.gate_and_lock import verify_empirical_or_meta_pdf
from ento_audit.v3.integrity import calibration, index, require_ids, route
from ento_audit.v3.tier0_v4 import build_trimmed_tier1_text, run_tier0_v4_checks

from ento_audit.paths import PROCESS_SCRIPT


def _find_dir(doi: str, papers_dir: Path) -> Path | None:
    slug = doi.replace("/", "_").lower()
    tail = doi.split("/")[-1].lower()
    roots = [
        papers_dir,
        Path("data/v3/ento_top1000_2006/papers"),
        Path("data/v3/nature_science_top1000_2006/papers"),
        Path("data/v3/top500_2006/papers"),
        Path("data/v3/tsutsui_lab/papers"),
        Path("data/v3/gordon_lab/papers"),
        Path("data/v2/wave4/papers"),
        Path("data/v2/wave3/papers"),
        Path("data/v2/wave2/papers"),
        Path("data/v2/wave1/papers"),
        Path("data/phase1/papers"),
        Path("data/papers"),
    ]
    seen_r: set[Path] = set()
    for root in roots:
        if root in seen_r or not root.is_dir():
            continue
        seen_r.add(root)
        exact = root / doi.replace("/", "_")
        if exact.is_dir():
            return exact
        for d in root.iterdir():
            if d.is_dir() and (d.name.lower() == slug or (len(tail) >= 8 and tail in d.name.lower())):
                return d
    return None


def verify_multidisciplinary_empirical_pdf(pdir: Path) -> tuple[bool, str]:
    """Empirical/Meta-Analysis Gate tailored for multidisciplinary Nature & Science papers (Articles, Letters, Reports)."""
    import re
    import pymupdf

    pdfs = sorted(p for p in pdir.glob("main.pdf") if p.stat().st_size > 12_000) or sorted(
        p for p in pdir.glob("*.pdf") if p.stat().st_size > 12_000 and "MOESM" not in p.name
    )
    if not pdfs:
        return False, "no_pdf"
    try:
        doc = pymupdf.open(str(pdfs[0]))
        n_pages = len(doc)
        if n_pages < 2:
            doc.close()
            return False, "too_short(<2p)"
        first_page = doc[0].get_text("text") if n_pages else ""
        sample_idxs = sorted(set(list(range(min(8, n_pages))) + list(range(max(0, n_pages - 5), n_pages))))
        full_sample = "\n".join(doc[i].get_text("text") for i in sample_idxs)
        doc.close()
    except Exception as e:
        return False, f"err:{e}"

    head_low = first_page[:1600].lower()
    low = full_sample.lower()

    explicit_non_emp = bool(
        re.search(
            r"^\s*(?:review|review\s+article|perspective|news\s*(?:&|and)\s*views|news\s+feature|"
            r"editorial|commentary|comment|policy\s+forum|book\s+review|corrigendum|erratum|"
            r"author\s+correction|publisher\s+correction|retraction\s+note|matters\s+arising|"
            r"technical\s+comment|insights|letters\s+to\s+the\s+editor)\s*$",
            head_low,
            re.MULTILINE,
        )
    )
    has_quant_meta = bool(
        re.search(r"\b(?:meta-analysis|meta-regression|effect\s+size|forest\s+plot|random-effects\s+model)\b", low)
    )
    if explicit_non_emp and not has_quant_meta:
        return False, "explicit_non_empirical_badge"

    hits = sum(
        1
        for pat in [
            r"\b(?:methods|materials\s+and\s+methods|extended\s+data|supplementary\s+(?:material|information|methods|table|fig))\b",
            r"\b(?:fig(?:ure)?\.?\s*1|table\s+1|extended\s+data\s+fig)\b",
            r"(?:\bn\s*=\s*\d+|p\s*[<≤=]\s*0\.\d+|error\s+bars|s\.?e\.?m\.?|s\.?d\.?|confidence\s+interval|standard\s+deviation|anova|t-test|mann[- ]whitney|wilcoxon|chi[- ]square|regression|correlation|bayesian|monte\s+carlo)",
            r"\b(?:measured|observed|experiment(?:s|al)?|samples?|patients?|mice|cells?|sequenc(?:ed|ing)|simulat(?:ed|ions?)|dataset|data\s+availability|code\s+availability)\b",
        ]
        if re.search(pat, low)
    )
    if hits >= 3 or (has_quant_meta and hits >= 2):
        return True, f"ok_multi(hits={hits},meta={has_quant_meta})"
    return False, f"non_empirical_multi(hits={hits})"


def gate_lock_decompose_tier0(
    cohort_dir: Path,
    out_dir: Path,
    prefix: str = "GLAB",
    buffer_json: str = "sourcing/gordon_candidate_buffer.json",
    target_n: int = 0,
    retracted_n: int = 0,
    workers: int = 8,
    skip_biomed_cap: bool = False,
    multidisciplinary_gate: bool = False,
    reuse_v3_audit: Path | None = None,
) -> None:
    papers_dir = cohort_dir / "papers"
    buffer = json.loads((cohort_dir / buffer_json).read_text(encoding="utf-8"))

    verified_main: list[dict[str, Any]] = []
    verified_ret: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    gate_fn = verify_multidisciplinary_empirical_pdf if multidisciplinary_gate else verify_empirical_or_meta_pdf
    for rec in buffer:
        pdir = _find_dir(rec["doi"], papers_dir)
        if not pdir:
            rejected.append({**rec, "gate_reason": "dir_not_found"})
            continue
        ok_t, sim, r_t = verify_pdf_title_or_doi(pdir, rec["doi"], rec["title"])
        if not ok_t:
            rejected.append({**rec, "local_dir": str(pdir), "gate_reason": r_t})
            continue
        if rec.get("cohort") == "retracted_control":
            verified_ret.append({**rec, "local_dir": str(pdir), "title_sim": sim, "gate_note": r_t})
            continue
        ok_e, r_e = gate_fn(pdir)
        if not ok_e:
            rejected.append({**rec, "local_dir": str(pdir), "gate_reason": r_e})
            continue
        verified_main.append({**rec, "local_dir": str(pdir), "title_sim": sim, "gate_note": f"{r_t};{r_e}"})

    # If target_n > 0, cap main cohort by highest citations (preserving <=15% biomed cap unless skipped)
    if target_n > 0 and len(verified_main) > target_n:
        verified_main.sort(key=lambda x: (-int(x.get("cited_by_count") or 0), -float(x.get("fwci") or 0.0)))
        biomed_cap = target_n if skip_biomed_cap else int(target_n * 0.15)
        kept, biomed_n = [], 0
        for rec in verified_main:
            if len(kept) >= target_n:
                break
            if not skip_biomed_cap and rec.get("domain_tag") == "biomed_human_disease":
                if biomed_n >= biomed_cap:
                    continue
                biomed_n += 1
            kept.append(rec)
        extras_for_synth = [x for x in verified_main if x not in kept]
        verified_main = kept
    else:
        verified_main.sort(key=lambda x: (-int(x.get("cited_by_count") or 0), -float(x.get("fwci") or 0.0)))
        extras_for_synth = []

    # Save complete locked full cohort (all target_n papers with exact citation rank 1..N!)
    for rk, rec in enumerate(verified_main, 1):
        rec["citation_rank"] = rk
    (cohort_dir / "LOCKED_FULL_COHORT.json").write_text(json.dumps(verified_main, indent=2), encoding="utf-8")

    # Optional: reuse already v3-audited empirical papers so we only run fresh AI tokens on newly added papers!
    reused_dois: set[str] = set()
    if reuse_v3_audit and reuse_v3_audit.exists():
        for prev in json.loads(reuse_v3_audit.read_text(encoding="utf-8")):
            d = (prev.get("doi") or "").lower().strip()
            if prev.get("cohort") not in {"retracted_control", "synthetic_control"} and not d.startswith("synth/"):
                reused_dois.add(d)
    new_main = [x for x in verified_main if x["doi"].lower().strip() not in reused_dois]
    reused_count = len(verified_main) - len(new_main)
    if reused_count:
        print(f"Reusing {reused_count} verified v3 audits from {reuse_v3_audit}; running fresh blind v3 on {len(new_main)} new empirical papers!")

    selected_ret = verified_ret[:retracted_n] if retracted_n > 0 else []
    verified = new_main + selected_ret

    print(f"Dual Gate passed: full_main={len(verified_main)} (fresh_to_audit={len(new_main)}), retracted={len(selected_ret)} (avail={len(verified_ret)}) | by cohort: {dict(Counter(x['cohort'] for x in verified))}")
    print(f"  Rejected ({len(rejected)}): {dict(Counter(r['gate_reason'].split('(')[0] for r in rejected))}")

    # Add 5 un-watermarked synthetic traps cloned from matched_peer_control or extra verified papers
    peers = [x for x in verified_main if x["cohort"] == "matched_peer_control"]
    donors = extras_for_synth[:5] if len(extras_for_synth) >= 5 else (peers[:5] if len(peers) >= 5 else verified_main[-5:])
    synth_kinds = list(EXPECTED_LEVEL)
    synths = [
        {
            **d,
            "cohort": "synthetic_control",
            "synthetic_kind": k,
            "doi": f"SYNTH/{k}/{d['doi']}",
            "source_donor_doi": d["doi"],
        }
        for d, k in zip(donors, synth_kinds)
    ]

    combined = verified + synths
    rng = random.Random(20261215)
    rng.shuffle(combined)

    sealed_key_map = []
    blind_manifest = []
    pad = 4 if len(combined) >= 1000 else 3
    for idx, rec in enumerate(combined, 1):
        oid = f"{prefix}-{idx:0{pad}d}"
        rec["opaque_id"] = oid
        sealed_key_map.append(rec)
        blind_manifest.append({
            "opaque_id": oid,
            "doi": rec["doi"],
            "title": rec.get("title", ""),
            "local_dir": rec["local_dir"],
            "is_synthetic": rec["cohort"] == "synthetic_control",
            "synthetic_kind": rec.get("synthetic_kind"),
        })

    (cohort_dir / "SEALED_KEY_MAP.json").write_text(json.dumps(sealed_key_map, indent=2), encoding="utf-8")
    (cohort_dir / "blind_manifest.json").write_text(json.dumps(blind_manifest, indent=2), encoding="utf-8")

    # 2. Parallel local PDF decomposition
    unique_dirs = []
    seen_ld: set[str] = set()
    for it in blind_manifest:
        ld = str(Path(it["local_dir"]).resolve())
        if ld not in seen_ld:
            seen_ld.add(ld)
            unique_dirs.append((it["opaque_id"], Path(it["local_dir"])))

    def _proc(item: tuple[str, Path]) -> tuple[str, str]:
        oid, pdir = item
        od = pdir / "processed"
        if (od / "paper_manifest.json").exists():
            return oid, "skip"
        res = subprocess.run(["uv", "run", "--offline", PROCESS_SCRIPT, "--paper_dir", str(pdir.resolve()), "--output_dir", str(od.resolve())], capture_output=True, text=True)
        return oid, "ok" if res.returncode == 0 and (od / "paper_manifest.json").is_file() else "warn"

    print(f"Decomposing {len(unique_dirs)} unique PDFs across {workers} workers...", flush=True)
    ok = skip = warn = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for fut in as_completed([pool.submit(_proc, it) for it in unique_dirs]):
            _, st = fut.result()
            if st == "ok": ok += 1
            elif st == "skip": skip += 1
            else: warn += 1
    print(f"Decomposition DONE: ok={ok}, skip={skip}, warn={warn}", flush=True)

    if warn:
        raise RuntimeError(f"Decomposition failed for {warn} papers")

    # 3. Tier 0 v3 + Tier 0 v4 Forensics + Smart Trimmer
    t1_dir = cohort_dir / "tier1_inputs"
    t1_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    rw_map = load_rw_map()
    tortured = load_tortured_phrases()
    index_rows = []
    summary_papers = []

    for item in blind_manifest:
        oid = item["opaque_id"]
        pdir = Path(item["local_dir"])
        raw_text = load_paper_text(pdir)
        if not raw_text.strip():
            raise ValueError(f"Empty manuscript for {oid}")
        doi = item.get("doi", "")
        if item.get("is_synthetic"):
            kind, doi = split_control(doi)
            if kind != item["synthetic_kind"]:
                raise ValueError(f"Control type mismatch for {oid}")
        blinded = build_zero_truncation_blinded_text(raw_text, item.get("title", ""), doi)
        cov_pct = round(100.0 * len(blinded) / max(1, len(raw_text)), 1)
        if item.get("is_synthetic") and item.get("synthetic_kind"):
            res_syn = inject_synthetic_perturbation(blinded, item["synthetic_kind"])
            blinded = res_syn[0] if isinstance(res_syn, tuple) else res_syn

        txt_path = t1_dir / f"{oid}_text.txt"
        txt_path.write_text(blinded, encoding="utf-8")

        trimmed = build_trimmed_tier1_text(blinded, max_chars=24_000)
        trim_path = t1_dir / f"{oid}_trimmed.txt"
        trim_path.write_text(trimmed, encoding="utf-8")

        imgs = collect_paper_images(pdir)
        sups = collect_supplements(pdir)

        stat_res = analyze_paper_stats(blinded)
        grim_res = run_wired_grim_and_pct_check(blinded)
        tbl_res = run_table_and_stat_forensics(blinded)
        int_sd = detect_integer_pct_sd_templates(blinded)
        zvar = detect_zero_variance_pvalues(blinded)
        splicing = detect_excel_digit_splicing(sups)
        raw_res = _sanitize_raw_res(analyze_supplementary_tables(sups), oid) if sups else {}
        t_hits = scan_tortured_phrases(blinded, tortured)
        bio_res = scan_bio_and_reproducibility(blinded)
        cited_ret = check_cited_retractions(raw_text, item.get("doi", ""), rw_map)
        v4_res = run_tier0_v4_checks(blinded, imgs, sups)

        flags: list[str] = []
        if stat_res.get("statcheck", {}).get("decision_errors"): flags.append(f"statcheck_dec:{stat_res['statcheck']['decision_errors']}")
        if grim_res.get("grim_impossible_count"): flags.append(f"grim:{grim_res['grim_impossible_count']}")
        if tbl_res.get("identical_row_pairs"): flags.append(f"ident_rows:{len(tbl_res['identical_row_pairs'])}")
        if tbl_res.get("synthetic_step_sequences"): flags.append(f"synth_steps:{len(tbl_res['synthetic_step_sequences'])}")
        if int_sd: flags.append(f"int_pct_sd:{len(int_sd)}")
        if zvar: flags.append(f"zero_var_p:{len(zvar)}")
        if splicing: flags.append(f"excel_digit_splicing:{len(splicing)}")
        if t_hits: flags.append(f"tortured:{len(t_hits)}")
        if cited_ret.get("retracted_citations_found"): flags.append(f"cites_retracted:{cited_ret['retracted_citations_found']}")
        flags.extend(v4_res["v4_flags"])

        hp_trigger = bool(
            stat_res.get("statcheck", {}).get("decision_errors")
            or grim_res.get("grim_impossible_count")
            or tbl_res.get("identical_row_pairs")
            or tbl_res.get("synthetic_step_sequences")
            or int_sd or zvar or splicing or t_hits
            or v4_res["v4_high_precision_trigger"]
        )

        pkt = {
            "opaque_id": oid,
            "text_chars": len(blinded),
            "trimmed_chars": len(trimmed),
            "coverage_pct": cov_pct,
            "supplements_count": len(sups),
            "images_count": len(imgs),
            "tier0_score": len(flags) * 2,
            "tier0_flags": flags,
            "high_precision_trigger": hp_trigger,
            "stats": stat_res,
            "grim": grim_res,
            "tables": tbl_res,
            "int_pct_sd": int_sd,
            "zero_variance_pvalues": zvar,
            "excel_digit_splicing": splicing,
            "raw_supplements": raw_res,
            "tortured_phrases": t_hits,
            "bio_repro": bio_res,
            "cited_retractions": cited_ret,
            **v4_res,
        }
        pkt_path = t1_dir / f"{oid}_packet.json"
        pkt_path.write_text(json.dumps(pkt, indent=2, default=str), encoding="utf-8")

        index_rows.append({
            "opaque_id": oid,
            "text_path": str(txt_path.resolve()),
            "trimmed_text_path": str(trim_path.resolve()),
            "packet_path": str(pkt_path.resolve()),
            "text_chars": len(blinded),
            "trimmed_chars": len(trimmed),
        })
        summary_papers.append({
            "opaque_id": oid,
            "text_chars": len(blinded),
            "trimmed_chars": len(trimmed),
            "coverage_pct": cov_pct,
            "tier0_score": pkt["tier0_score"],
            "tier0_flags": flags,
            "v4_flags": v4_res["v4_flags"],
            "high_precision_trigger": hp_trigger,
            "subpanel_photo_duplicates": v4_res["subpanel_photo_duplicates"],
            "packet_path": str(pkt_path.resolve()),
            "text_path": str(txt_path.resolve()),
        })

    (t1_dir / "index.json").write_text(json.dumps(index_rows, indent=2), encoding="utf-8")
    (out_dir / "tier0_v4_summary.json").write_text(json.dumps({"papers": summary_papers}, indent=2), encoding="utf-8")
    avg_trim = sum(x["trimmed_chars"] for x in index_rows) / max(1, sum(x["text_chars"] for x in index_rows)) * 100
    print(f"Tier 0 v4 DONE: {len(index_rows)} papers | HP triggers={sum(1 for x in summary_papers if x['high_precision_trigger'])} | avg trimmed size={avg_trim:.1f}% of original")


def prepare_split_tier2_queues(cohort_dir: Path, out_dir: Path) -> None:
    """Build v3 Token-Optimized Split Tier 2 Queues:
    - queue_2b_pro: ONLY L3_misconduct candidates + v4 hard-evidence photo/matrix/splicing triggers
    - queue_2a_flash: L2_serious + other Tier 0 HP alerts + 8% random (minimum four where available) clean calibration sample
    Also applies SELECTIVE VISION (symlinks ONLY figures flagged by Tier 0 or Tier 1!).
    """
    t1_list = json.loads((out_dir / "tier1_results.json").read_text(encoding="utf-8"))
    t0_map = index(json.loads((out_dir / "tier0_v4_summary.json").read_text(encoding="utf-8"))["papers"], "Tier 0")
    blind_manifest = index(json.loads((cohort_dir / "blind_manifest.json").read_text(encoding="utf-8")), "blind manifest")
    require_ids(t0_map, blind_manifest, "Tier 0")
    require_ids(index(t1_list, "Tier 1", "triage_tier"), blind_manifest, "Tier 1")

    fig_root = cohort_dir / "tier2_figures"
    fig_root.mkdir(parents=True, exist_ok=True)

    q_pro, q_flash, unrouted = [], [], []
    for r in t1_list:
        oid = r["opaque_id"]
        t0 = t0_map[oid]
        tier = r["triage_tier"]
        pdir = Path(blind_manifest[oid]["local_dir"])

        # Selective Vision: symlink ONLY figures flagged by Tier 0 photo dups OR Tier 1 figures_to_inspect
        flagged_names: set[str] = set()
        for dup in t0.get("subpanel_photo_duplicates", []):
            flagged_names.add(dup["img_a"]); flagged_names.add(dup["img_b"])
        t1_figs = r.get("figures_to_inspect") or []
        all_imgs = collect_paper_images(pdir) if flagged_names or t1_figs else []
        chosen_imgs = [p for p in all_imgs if p.name in flagged_names or p.name in t1_figs][:6]
        # PDF extraction order need not match printed figure numbers.
        if t1_figs and not chosen_imgs:
            chosen_imgs = all_imgs[:4]

        sel_paths: list[str] = []
        if chosen_imgs:
            od = fig_root / oid
            od.mkdir(parents=True, exist_ok=True)
            for idx, src in enumerate(chosen_imgs, 1):
                dst = od / f"fig_{idx:02d}.png"
                if dst.is_symlink() and dst.resolve() != src.resolve():
                    dst.unlink()
                if not dst.is_symlink():
                    os.symlink(src.resolve(), dst)
                sel_paths.append(str(dst.absolute()))

        entry = {
            "opaque_id": oid,
            "tier1_triage": tier,
            "packet_path": t0["packet_path"],
            "text_path": t0["text_path"],
            "selective_figures": sel_paths,
        }
        target = route(tier, t0)
        if target == "pro":
            entry["routing_group"] = "L3_pro_direct"
            q_pro.append(entry)
        elif target == "flash":
            entry["routing_group"] = "L2_or_tier0_flash_skeptic"
            q_flash.append(entry)
        else:
            unrouted.append(entry)

    selected = calibration(unrouted)
    n_cal = len(selected)
    for x in selected:
        x["routing_group"] = "clean_calibration_flash"
        q_flash.append(x)

    doc = {
        "total_papers": len(t1_list),
        "queue_2b_pro_count": len(q_pro),
        "queue_2a_flash_count": len(q_flash),
        "skipped_minor_clean": len(unrouted) - n_cal,
        "queue_2b_pro": sorted(q_pro, key=lambda x: x["opaque_id"]),
        "queue_2a_flash": sorted(q_flash, key=lambda x: x["opaque_id"]),
    }
    (out_dir / "tier2_queue.json").write_text(json.dumps(doc, indent=2), encoding="utf-8")
    print(f"Prepared v3 SPLIT Tier 2 Queues: Pro_L3_Only={len(q_pro)} | Flash_Tier2A={len(q_flash)} | Skipped={len(unrouted)-n_cal} (Selective Vision figs staged: {sum(len(x['selective_figures']) for x in q_pro + q_flash)})")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["tier0", "prep_tier2"])
    ap.add_argument("--cohort-dir", default="data/v3/gordon_lab")
    ap.add_argument("--out-dir", default="reports/v3/gordon_lab")
    ap.add_argument("--prefix", default="GLAB")
    ap.add_argument("--buffer-json", default="sourcing/gordon_candidate_buffer.json")
    ap.add_argument("--target", type=int, default=0)
    ap.add_argument("--retracted-n", type=int, default=0)
    ap.add_argument("--skip-biomed-cap", action="store_true")
    ap.add_argument("--multidisciplinary-gate", action="store_true")
    ap.add_argument("--reuse-v3-audit", default="")
    args = ap.parse_args()
    if args.stage == "tier0":
        gate_lock_decompose_tier0(
            Path(args.cohort_dir),
            Path(args.out_dir),
            prefix=args.prefix,
            buffer_json=args.buffer_json,
            target_n=args.target,
            retracted_n=args.retracted_n,
            skip_biomed_cap=args.skip_biomed_cap,
            multidisciplinary_gate=args.multidisciplinary_gate,
            reuse_v3_audit=Path(args.reuse_v3_audit) if args.reuse_v3_audit else None,
        )
    else:
        prepare_split_tier2_queues(Path(args.cohort_dir), Path(args.out_dir))


if __name__ == "__main__":
    main()
