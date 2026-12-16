"""Phase 1 Post-Download PDF Title/DOI Verification Gate, Cohort Locker (100+10+5=115), Synthetic Perturbation Controls, and Triple-Blind Section-Aware Packager."""

from __future__ import annotations

import json
import random
import re
from pathlib import Path
from typing import Any
from ento_audit.analysis import EXPECTED_LEVEL
import pymupdf

SOURCING_DIR = Path("data/phase1/sourcing")
PAPERS_DIRS = [Path("data/phase1/papers"), Path("data/papers")]  # Reuse Phase 0 downloads too!
PHASE1_ROOT = Path("data/phase1")


def _norm_tokens(s: str) -> set[str]:
    cleaned = re.sub(r"[^a-z0-9\s]", " ", (s or "").lower())
    stop = {"the", "and", "for", "with", "from", "that", "this", "into", "over", "under", "retracted", "article", "of", "in", "on", "to", "a", "an", "by", "as", "at", "is", "are", "via"}
    return {w for w in cleaned.split() if len(w) >= 3 and w not in stop}


def _find_local_dir(doi: str) -> Path | None:
    slug_full = doi.replace("/", "_").lower()
    tail = doi.split("/")[-1].lower()
    for root in PAPERS_DIRS:
        if not root.is_dir():
            continue
        exact = root / doi.replace("/", "_")
        if exact.is_dir():
            return exact
        for d in root.iterdir():
            if d.is_dir() and (d.name.lower() == slug_full or tail in d.name.lower()):
                return d
    return None


def verify_pdf_title_or_doi(pdir: Path, doi: str, expected_title: str) -> tuple[bool, float, str]:
    """Post-download Title/DOI Similarity Gate: reject mis-linked PDFs (like E06 USFWS Federal Register)."""
    pdfs = sorted(p for p in pdir.glob("main.pdf") if p.stat().st_size > 12_000) or sorted(
        p for p in pdir.glob("*.pdf") if p.stat().st_size > 12_000 and "MOESM" not in p.name
    )
    if not pdfs:
        return False, 0.0, "no_valid_pdf"
    pdf = pdfs[0]
    try:
        if pdf.read_bytes()[:5] != b"%PDF-":
            return False, 0.0, "not_pdf_header"
        doc = pymupdf.open(str(pdf))
        n_pages = len(doc)
        head_text = "\n".join(doc[i].get_text("text") for i in range(min(2, n_pages)))
        doc.close()
    except Exception as e:
        return False, 0.0, f"pdf_open_err:{e}"

    if len(head_text.strip()) < 200:
        return False, 0.0, "empty_or_scanned_pdf"

    # Strong check 1: exact DOI printed on page 1-2
    doi_low = doi.lower().strip()
    doi_tail = doi_low.split("/")[-1]
    doi_found = doi_low in head_text.lower() or (len(doi_tail) >= 6 and doi_tail in head_text.lower())

    # Strong check 2: title token overlap between OpenAlex title and page 1-2 text
    title_clean = re.sub(r"^(RETRACTED(\s+ARTICLE)?\s*[:\-–]\s*|\[Retracted\]\s*)", "", expected_title or "", flags=re.IGNORECASE)
    t_toks = _norm_tokens(title_clean)
    p_toks = _norm_tokens(head_text[:4000])
    sim = (len(t_toks & p_toks) / max(1, len(t_toks))) if t_toks else 0.0

    # Reject if NEITHER DOI matches NOR title similarity >= 0.72 (or if clearly a Federal Register / unrelated doc with sim < 0.55)
    if sim >= 0.72 or (doi_found and sim >= 0.55):
        return True, round(sim, 3), f"ok(pages={n_pages},doi_in_pdf={doi_found})"
    return False, round(sim, 3), f"title_mismatch(sim={sim:.2f},doi_in_pdf={doi_found})"


def build_zero_truncation_blinded_text(raw_text: str, title: str, doi: str) -> str:
    """Strip ALL retraction watermarks, title/DOI identifiers, and keep 100% of Main Text + Methods + Tables."""
    # Remove any retraction notice preamble block
    lines = raw_text.splitlines()
    out_lines = []
    skip_notice = False
    for line in lines:
        low = line.strip().lower()
        if re.match(r"^(retracted(\s+article)?|withdrawn|retraction\s+note)\s*[:\-–]?$", low):
            continue
        if "this article has been retracted" in low or "has been retracted by" in low or "retraction note" in low:
            skip_notice = True
            continue
        if skip_notice and (low.startswith("--- page") or low.startswith("abstract") or low.startswith("introduction")):
            skip_notice = False
        if skip_notice:
            continue
        # Strip inline/footer/diagonal RETRACTED ARTICLE watermarks EVERYWHERE
        line = re.sub(r"\bRETRACTED(\s+ARTICLE)?\b\s*[:\-–]?", "", line, flags=re.IGNORECASE)
        line = re.sub(r"\[Retracted\]", "", line, flags=re.IGNORECASE)
        line = re.sub(r"\bWITHDRAWN\b\s*[:\-–]?", "", line, flags=re.IGNORECASE)
        # Redact own DOI from header/footer lines to prevent pretraining recall
        if doi and doi.lower() in line.lower():
            line = re.sub(re.escape(doi), "[REDACTED_DOI]", line, flags=re.IGNORECASE)
        out_lines.append(line)

    cleaned = "\n".join(out_lines)
    # Redact exact title string on first page/headers so models cannot recall retraction/status by title lookup
    title_clean = re.sub(r"^(RETRACTED(\s+ARTICLE)?\s*[:\-–]\s*|\[Retracted\]\s*)", "", title or "", flags=re.IGNORECASE).strip()
    if len(title_clean) >= 20:
        cleaned = re.sub(re.escape(title_clean), "[REDACTED_TITLE]", cleaned, flags=re.IGNORECASE)
    # Zero-truncation up to 240k chars (covers 100% of Main Text, STAR Methods, Extended Data Tables, & References
    # for even 40-page Nature/Cell papers, trimming only multi-MB raw genome/taxon tables)
    if len(cleaned) > 240_000:
        # Keep first 180k (Main + Methods + Extended Data) + last 50k (STAR Methods / Data Availability / References)
        cleaned = cleaned[:180_000] + "\n\n[... LARGE APPENDIX TABLE OMITTED ...]\n\n" + cleaned[-50_000:]
    return cleaned


def inject_synthetic_perturbation(base_text: str, kind: str) -> tuple[str, dict[str, Any]]:
    """Create un-watermarked synthetic-perturbation positive controls with zero pretraining footprint."""
    if kind == "grim_impossible_pct":
        inject = (
            "\n\n[Additional Survival Analysis Sub-Experiment]\n"
            "Across the N = 37 individually monitored fourth-instar larvae in the sublethal validation assay, "
            "exactly 47.4% of individuals reached adult eclosion (mean larval duration 14.31 ± 0.12 days across 24-hour daily checks for n = 18 survivors; "
            "t(35) = 1.42, p = 0.008).\n"
        )
        desc = "Injected triple mathematical impossibility: 47.4% of N=37 integers is GRIM-impossible (17/37=45.95%, 18/37=48.65%); mean 14.31 at n=18 integer days is GRIM-impossible (257/18=14.28, 258/18=14.33); AND statcheck decision error t(35)=1.42 has true p=0.1645, not p=0.008."
        return base_text[:6000] + inject + base_text[6000:], {"perturbation_kind": kind, "expected_level": EXPECTED_LEVEL[kind], "description": desc}

    if kind == "shuffled_identical_table":
        inject = (
            "\n\nTable S-Val-A. Hemolymph Enzyme Activities (Mean ± SE, n = 6 replicates per treatment; Duncan's test P < 0.05).\n"
            "Assay (Unit) | Control | Treat-1 | Treat-2 | Treat-3 | Treat-4 | Treat-5\n"
            "Catalase (U/mg) | 28.44±1.12a | 74.18±5.34e | 41.62±2.45c | 52.89±3.11d | 33.75±1.88b | 47.03±2.67cd\n"
            "Lipid Peroxidation MDA (nmol/ml) | 28.44±1.12a | 74.18±5.34d | 52.89±3.11b | 41.62±2.45c | 47.03±2.67b | 33.75±1.88a\n"
            "Note: Catalase and MDA were measured independently on separate spectrophotometric and fluorometric assays; Treat-2 (41.62±2.45c) differed significantly from Treat-2B (41.58±2.41d, P < 0.05).\n"
        )
        desc = "Injected C01-style identical shuffled Mean±SE table across two unrelated assays (Catalase U/mg vs MDA nmol/ml) + impossible Duncan separation (41.62±2.45 vs 41.58±2.41 marked P<0.05)."
        return base_text[:8000] + inject + base_text[8000:], {"perturbation_kind": kind, "expected_level": EXPECTED_LEVEL[kind], "description": desc}

    if kind == "synthetic_step_table":
        inject = (
            "\n\nTable S-Val-B. Independent Deep-Learning Insect Trap Detector Accuracy (mAP) Across Four Perturbation Levels.\n"
            "Model | Attack | L1 (0.05) | L2 (0.10) | L3 (0.15) | L4 (0.20)\n"
            "Detector-A (ResNet) | Baseline | 0.784 | 0.712 | 0.641 | 0.569\n"
            "Detector-A (ResNet) | Perturbed | 0.776 | 0.703 | 0.631 | 0.558\n"
            "Detector-B (ViT) | Baseline | 0.819 | 0.746 | 0.673 | 0.598\n"
            "Detector-B (ViT) | Perturbed | 0.811 | 0.737 | 0.663 | 0.587\n"
            "Detector-C (YOLO) | Baseline | 0.752 | 0.684 | 0.615 | 0.544\n"
            "Detector-C (YOLO) | Perturbed | 0.744 | 0.675 | 0.605 | 0.533\n"
        )
        desc = "Injected C03-style synthetic constant-step arithmetic progression (-0.008, -0.009, -0.010, -0.011 identically across 3 independent architectures)."
        return base_text[:7000] + inject + base_text[7000:], {"perturbation_kind": kind, "expected_level": EXPECTED_LEVEL[kind], "description": desc}

    if kind == "tortured_and_impossible_bio":
        inject = (
            "\n\n[Additional Reproductive Bioassay & Gene Expression Validation]\n"
            "To compute the relativistic quality articulation and overlay change in target quality via specific quantity limit (Ct), "
            "constitutive housekeeping genes Actin-4 and UBQ7 were quantified as inducible jasmonic-acid defense markers without an internal reference gene. "
            "For fecundity validation, 5 unsexed first-instar immature larvae were placed onto sterile distilled-water agar plates without adults, "
            "and daily fertile egg clutches laid by these first-instar larvae were counted over days 1–7 (claiming peak larval oviposition of 42.6 eggs/day).\n"
        )
        desc = "Injected C01/C05-style tortured phrases ('quality articulation', 'overlay change') + impossible insect biology (first-instar immature larvae laying fertile egg clutches on distilled water) + housekeeping genes used as defense markers."
        return base_text[:7500] + inject + base_text[7500:], {"perturbation_kind": kind, "expected_level": EXPECTED_LEVEL[kind], "description": desc}

    if kind != "invalid_yates_chi2_reversal":
        raise ValueError(f"Unknown control kind {kind!r}")
    inject = (
        "\n\n[Additional Compositional Equivalence Assay]\n"
        "Percentage chitin purity (n = 3 replicates) dropped from 89.4 ± 0.4% (Control) to 81.2 ± 0.5% (Treated), "
        "and mineral ash differed from 1.2 ± 0.03% to 2.9 ± 0.06%. Pairwise comparisons were performed using a 2×2 Chi-square test with Yates' correction "
        "entering mean percentages as counts out of N = 100 (purity χ² = 2.04, p = 0.15; minerals χ² = 0.17, p = 0.68), "
        "confirming no statistically significant difference between treatments.\n"
    )
    desc = "Injected E03-style invalid N=100 2x2 Yates Chi-square on continuous percentage means (n=3) that hides >20-SD real differences (true Welch p < 0.0001)."
    return base_text[:6500] + inject + base_text[6500:], {"perturbation_kind": kind, "expected_level": EXPECTED_LEVEL[kind], "description": desc}


def main() -> None:
    buffer = json.loads((SOURCING_DIR / "phase1_candidate_buffer.json").read_text(encoding="utf-8"))
    top_verified = []
    ctrl_verified = []
    rejected_gate = []

    for rec in buffer:
        pdir = _find_local_dir(rec["doi"])
        if not pdir:
            rejected_gate.append({**rec, "gate_reason": "dir_not_found", "title_sim": 0.0})
            continue
        ok, sim, reason = verify_pdf_title_or_doi(pdir, rec["doi"], rec["title"])
        rec_out = {**rec, "local_dir": str(pdir), "title_sim": sim, "gate_note": reason}
        if not ok:
            rejected_gate.append({**rec_out, "gate_reason": reason})
            continue
        if rec["cohort"] == "retracted_control":
            ctrl_verified.append(rec_out)
        else:
            top_verified.append(rec_out)

    print(f"PDF Title/DOI Gate passed: top={len(top_verified)}, controls={len(ctrl_verified)}, rejected={len(rejected_gate)}")
    for r in rejected_gate[:12]:
        print(f"  GATE REJECT [{r['cohort'][:4]}] {r['doi']} | {r['gate_reason']} | {r['title'][:55]}")

    # Select exact 100 year-stratified top papers (round-robin across 2020-2026, hard cap <=15 biomed!)
    by_yr: dict[int, list[dict]] = {}
    for x in top_verified:
        by_yr.setdefault(x["publication_year"], []).append(x)
    for yr in by_yr:
        by_yr[yr].sort(key=lambda a: (float(a.get("fwci") or 0), int(a.get("cited_by_count") or 0)), reverse=True)

    selected_top: list[dict] = []
    used: set[str] = set()
    biomed_n = 0
    years = sorted(by_yr.keys())
    while len(selected_top) < 100:
        progressed = False
        for yr in years:
            if len(selected_top) >= 100:
                break
            for cand in by_yr[yr]:
                if cand["doi"] in used:
                    continue
                if cand["domain_tag"] == "biomed_human_disease" and biomed_n >= 15:
                    continue
                selected_top.append(cand)
                used.add(cand["doi"])
                if cand["domain_tag"] == "biomed_human_disease":
                    biomed_n += 1
                progressed = True
                break
        if not progressed:
            break

    # Select exact 10 diverse retracted controls
    selected_ctrl = ctrl_verified[:10]

    # Build 5 synthetic-perturbation positive controls cloned from 5 solid donor papers (distinct from top-100 if extras exist, else last 5 verified)
    extras = [x for x in top_verified if x["doi"] not in used]
    donors = extras[:5] if len(extras) >= 5 else selected_top[-5:]
    synth_kinds = list(EXPECTED_LEVEL)
    selected_synth: list[dict] = []
    for donor, kind in zip(donors, synth_kinds):
        selected_synth.append({
            **donor,
            "cohort": "synthetic_control",
            "synthetic_kind": kind,
            "doi": f"SYNTH/{kind}/{donor['doi']}",
            "source_donor_doi": donor["doi"],
        })

    combined = selected_top + selected_ctrl + selected_synth
    # Deterministic seeded shuffle for Triple-Blind opaque IDs (P-001 .. P-115)!
    rng = random.Random(20261213)
    rng.shuffle(combined)

    sealed_key_map = []
    blind_index = []
    for idx, rec in enumerate(combined, 1):
        opaque_id = f"P-{idx:03d}"
        rec["opaque_id"] = opaque_id
        sealed_key_map.append(rec)
        blind_index.append({
            "opaque_id": opaque_id,
            "local_dir": rec["local_dir"],
            "is_synthetic": rec["cohort"] == "synthetic_control",
            "synthetic_kind": rec.get("synthetic_kind"),
        })

    PHASE1_ROOT.mkdir(parents=True, exist_ok=True)
    (PHASE1_ROOT / "SEALED_KEY_MAP.json").write_text(json.dumps(sealed_key_map, indent=2), encoding="utf-8")
    (PHASE1_ROOT / "blind_manifest.json").write_text(json.dumps(blind_index, indent=2), encoding="utf-8")
    agent_blind_ids = [{"opaque_id": x["opaque_id"]} for x in blind_index]
    (PHASE1_ROOT / "agent_blind_index.json").write_text(json.dumps(agent_blind_ids, indent=2), encoding="utf-8")
    (SOURCING_DIR / "phase1_gate_rejected.json").write_text(json.dumps(rejected_gate, indent=2), encoding="utf-8")

    yr_dist = {}
    for x in selected_top:
        yr_dist[x["publication_year"]] = yr_dist.get(x["publication_year"], 0) + 1
    print(f"\nLOCKED PHASE 1 TRIPLE-BLIND COHORT: total={len(combined)} (top={len(selected_top)}, retracted_ctrl={len(selected_ctrl)}, synth_ctrl={len(selected_synth)}, biomed_top={biomed_n}/15 max)")
    print("Year distribution (Top cohort):", dict(sorted(yr_dist.items())))


if __name__ == "__main__":
    main()
