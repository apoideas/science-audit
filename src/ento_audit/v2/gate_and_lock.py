"""v2 Post-Download Dual Gate (PDF Title/DOI Similarity Gate + Empirical/Meta-Analysis Structure Gate) & Triple-Blind Wave Locker."""

from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path
from typing import Any
import pymupdf

from ento_audit.phase1_gate_and_lock import verify_pdf_title_or_doi


def _find_local_dir(doi: str, wave: int) -> Path | None:
    slug = doi.replace("/", "_").lower()
    tail = doi.split("/")[-1].lower()
    roots = [Path(f"data/v2/wave{w}/papers") for w in range(wave, 0, -1)] + [Path("data/phase1/papers"), Path("data/papers")]
    for root in roots:
        if not root.is_dir():
            continue
        exact = root / doi.replace("/", "_")
        if exact.is_dir():
            return exact
        for d in root.iterdir():
            if d.is_dir() and (d.name.lower() == slug or (len(tail) >= 8 and tail in d.name.lower())):
                return d
    return None


def verify_empirical_or_meta_pdf(pdir: Path) -> tuple[bool, str]:
    """Post-download Empirical/Meta-Analysis Gate: reject untitled narrative reviews BEFORE locking & spending AI tokens."""
    pdfs = sorted(p for p in pdir.glob("main.pdf") if p.stat().st_size > 12_000) or sorted(
        p for p in pdir.glob("*.pdf") if p.stat().st_size > 12_000 and "MOESM" not in p.name
    )
    if not pdfs:
        return False, "no_pdf"
    try:
        doc = pymupdf.open(str(pdfs[0]))
        n_pages = len(doc)
        first_page = doc[0].get_text("text") if n_pages else ""
        # Sample up to first 10 pages + last 3 pages (covers Abstract, Methods, Results, STAR Methods)
        sample_idxs = sorted(set(list(range(min(10, n_pages))) + list(range(max(0, n_pages - 3), n_pages))))
        full_sample = "\n".join(doc[i].get_text("text") for i in sample_idxs)
        doc.close()
    except Exception as e:
        return False, f"err:{e}"

    head_low = first_page[:1500].lower()
    low = full_sample.lower()

    # Check explicit article-type header badges (MDPI / Frontiers / Springer / Elsevier / Wiley)
    explicit_review_badge = bool(
        re.search(r"^\s*(?:mini-?review|review|systematic\s+review|review\s+article|perspective|opinion|commentary|editorial)\s*$", head_low, re.MULTILINE)
        or re.search(r"\b(?:type\s*:\s*review|article\s+type\s*:\s*review)\b", head_low)
    )
    has_quant_meta = bool(
        re.search(r"\b(?:meta-analysis|meta-regression|effect\s+size|hedges'?\s*g|cohen'?\s*d|log\s+response\s+ratio|forest\s+plot|random-effects\s+model)\b", low)
    )
    if explicit_review_badge and not has_quant_meta:
        return False, "explicit_review_badge"

    # Require concrete empirical / statistical / methods signals
    methods_hits = sum(
        1
        for pat in [
            r"\b(?:materials?\s+and\s+methods?|methods?\s+and\s+materials?|experimental\s+design|study\s+area|field\s+experiment|bioassay|star\s+methods)\b",
            r"\b(?:statistical\s+analys(?:is|es)|one-way\s+anova|two-way\s+anova|kruskal[- ]wallis|mann[- ]whitney|glm|glmm|lmer|p\s*[<≤=]\s*0\.0\d|tukey|duncan|chi[- ]square|regression)\b",
            r"\b(?:replicates?|treatments?|specimens?|larvae\s+were|adults\s+were|insects\s+were|colonies\s+were|samples\s+were|sequenced|extracted\s+using)\b",
            r"\btable\s+1\b|\bfig(?:ure)?\.?\s*1\b",
        ]
        if re.search(pat, low)
    )
    if methods_hits >= 3 or (has_quant_meta and methods_hits >= 2):
        return True, f"ok(methods_hits={methods_hits},meta={has_quant_meta})"
    return False, f"non_empirical(methods_hits={methods_hits},meta={has_quant_meta})"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wave", type=int, default=1)
    parser.add_argument("--target", type=int, default=250)
    parser.add_argument("--retracted-n", type=int, default=5)
    args = parser.parse_args()

    wave_root = Path(f"data/v2/wave{args.wave}")
    src_dir = wave_root / "sourcing"
    buffer = json.loads((src_dir / f"wave{args.wave}_candidate_buffer.json").read_text(encoding="utf-8"))

    top_verified: list[dict[str, Any]] = []
    ctrl_verified: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []

    for rec in buffer:
        pdir = _find_local_dir(rec["doi"], args.wave)
        if not pdir:
            rejected.append({**rec, "gate_reason": "dir_not_found"})
            continue
        ok_title, sim, reason_t = verify_pdf_title_or_doi(pdir, rec["doi"], rec["title"])
        if not ok_title:
            rejected.append({**rec, "local_dir": str(pdir), "gate_reason": reason_t, "title_sim": sim})
            continue
        if rec["cohort"] == "retracted_control":
            ctrl_verified.append({**rec, "local_dir": str(pdir), "title_sim": sim, "gate_note": reason_t})
        else:
            ok_emp, reason_e = verify_empirical_or_meta_pdf(pdir)
            if not ok_emp:
                rejected.append({**rec, "local_dir": str(pdir), "gate_reason": reason_e, "title_sim": sim})
                continue
            top_verified.append({**rec, "local_dir": str(pdir), "title_sim": sim, "gate_note": f"{reason_t};{reason_e}"})

    print(f"Wave {args.wave} Dual Gate passed: top_empirical={len(top_verified)}, retracted_ctrl={len(ctrl_verified)}, rejected={len(rejected)}")
    from collections import Counter
    print("  Reject reasons:", dict(Counter(r["gate_reason"].split("(")[0] for r in rejected)))

    # Year-stratified round-robin lock up to args.target (hard <=15% biomed cap!)
    by_yr: dict[int, list[dict[str, Any]]] = {}
    for x in top_verified:
        by_yr.setdefault(x["publication_year"], []).append(x)
    for yr in by_yr:
        by_yr[yr].sort(key=lambda a: (float(a.get("fwci") or 0), int(a.get("cited_by_count") or 0)), reverse=True)

    biomed_cap = int(args.target * 0.15)
    selected_top: list[dict[str, Any]] = []
    used: set[str] = set()
    biomed_n = 0
    years = sorted(by_yr.keys())
    while len(selected_top) < args.target:
        progressed = False
        for yr in years:
            if len(selected_top) >= args.target:
                break
            for cand in by_yr[yr]:
                if cand["doi"] in used:
                    continue
                if cand["domain_tag"] == "biomed_human_disease" and biomed_n >= biomed_cap:
                    continue
                selected_top.append(cand)
                used.add(cand["doi"])
                if cand["domain_tag"] == "biomed_human_disease":
                    biomed_n += 1
                progressed = True
                break
        if not progressed:
            break

    selected_ctrl = ctrl_verified[: args.retracted_n]

    # 5 un-watermarked synthetic-perturbation controls cloned from verified extras outside selected_top (or tail of selected_top if tight)
    extras = [x for x in top_verified if x["doi"] not in used]
    donors = extras[:5] if len(extras) >= 5 else selected_top[-5:]
    synth_kinds = [
        "grim_impossible_pct",
        "shuffled_identical_table",
        "synthetic_step_table",
        "tortured_and_impossible_bio",
        "invalid_yates_chi2_reversal",
    ]
    selected_synth = [
        {
            **donor,
            "cohort": "synthetic_control",
            "synthetic_kind": kind,
            "doi": f"SYNTH/{kind}/{donor['doi']}",
            "source_donor_doi": donor["doi"],
        }
        for donor, kind in zip(donors, synth_kinds)
    ]

    combined = selected_top + selected_ctrl + selected_synth
    rng = random.Random(20261214 + args.wave * 101)
    rng.shuffle(combined)

    sealed_key_map = []
    blind_index = []
    prefix = f"V2W{args.wave}"
    for idx, rec in enumerate(combined, 1):
        oid = f"{prefix}-{idx:03d}"
        rec["opaque_id"] = oid
        sealed_key_map.append(rec)
        blind_index.append({
            "opaque_id": oid,
            "local_dir": rec["local_dir"],
            "is_synthetic": rec["cohort"] == "synthetic_control",
            "synthetic_kind": rec.get("synthetic_kind"),
        })

    wave_root.mkdir(parents=True, exist_ok=True)
    (wave_root / "SEALED_KEY_MAP.json").write_text(json.dumps(sealed_key_map, indent=2), encoding="utf-8")
    (wave_root / "blind_manifest.json").write_text(json.dumps(blind_index, indent=2), encoding="utf-8")
    (wave_root / "agent_blind_index.json").write_text(json.dumps([{"opaque_id": x["opaque_id"]} for x in blind_index], indent=2), encoding="utf-8")
    (src_dir / f"wave{args.wave}_gate_rejected.json").write_text(json.dumps(rejected, indent=2), encoding="utf-8")

    yr_dist = {yr: sum(1 for x in selected_top if x["publication_year"] == yr) for yr in years}
    print(f"\nLOCKED v2 WAVE {args.wave} TRIPLE-BLIND COHORT: total={len(combined)} (top_empirical={len(selected_top)}, retracted_ctrl={len(selected_ctrl)}, synth_ctrl={len(selected_synth)}, biomed={biomed_n}/{biomed_cap} max)")
    print(f"  Year distribution: {yr_dist}")


if __name__ == "__main__":
    main()
