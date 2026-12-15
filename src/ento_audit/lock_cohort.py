"""Inspect paper-finder downloads and lock in the verified 20-paper Phase 0 cohort."""

from __future__ import annotations

import json
from pathlib import Path


def _is_valid_pdf(p: Path) -> bool:
    try:
        return p.stat().st_size > 10_000 and p.read_bytes()[:5] == b"%PDF-"
    except Exception:
        return False


def _is_valid_xml(p: Path) -> bool:
    try:
        if p.stat().st_size < 5_000:
            return False
        head = p.read_bytes()[:500].lower()
        return b"<article" in head or b"<?xml" in head or b"<jats" in head or b"<tei" in head
    except Exception:
        return False


def main() -> None:
    manifest = json.loads(Path("data/sourcing/phase0_candidate_manifest.json").read_text(encoding="utf-8"))
    papers_root = Path("data/papers")
    logs = {}
    logs_path = papers_root / "logs.json"
    if logs_path.exists():
        for entry in json.loads(logs_path.read_text(encoding="utf-8")):
            d = (entry.get("doi") or "").lower().strip()
            if d:
                logs[d] = entry

    accessible_top = []
    accessible_ctrl = []
    skipped = []

    for rec in manifest:
        doi = rec["doi"]
        dlow = doi.lower().strip()
        log_entry = logs.get(dlow, {})
        dirname = log_entry.get("dirname") or doi.replace("/", "_")
        pdir = papers_root / dirname
        if not pdir.is_dir():
            # Search matching folder
            candidates = [d for d in papers_root.iterdir() if d.is_dir() and doi.split("/")[-1].lower() in d.name.lower()]
            pdir = candidates[0] if candidates else pdir

        valid_pdfs = [f for f in pdir.glob("*.pdf") if _is_valid_pdf(f)] if pdir.is_dir() else []
        valid_xmls = [f for f in list(pdir.glob("*.xml")) + list(pdir.glob("*.nxml")) if _is_valid_xml(f)] if pdir.is_dir() else []

        rec_out = dict(rec)
        rec_out["local_dir"] = str(pdir)
        rec_out["valid_pdfs"] = [f.name for f in valid_pdfs]
        rec_out["valid_xmls"] = [f.name for f in valid_xmls]
        rec_out["has_fulltext"] = bool(valid_pdfs or valid_xmls)

        if rec_out["has_fulltext"]:
            if rec["cohort"] == "positive_control":
                accessible_ctrl.append(rec_out)
            else:
                accessible_top.append(rec_out)
        else:
            skipped.append(rec_out)

    print(f"Accessible top candidates: {len(accessible_top)} | Accessible controls: {len(accessible_ctrl)} | Unavailable/paywalled: {len(skipped)}")
    for s in skipped:
        print(f"  SKIPPED ({s['cohort']}): {s['doi']} | {s['title'][:65]}")

    # Select 5 positive controls prioritizing maximum diversity of misconduct mechanisms:
    # (1) Image dup + data (propolis/bee venom), (2) Image dup + data error (Anopheles blood type),
    # (3) Analysis/data/method error (UAV forest pest), (4) Unreliable data/results (BSF yeast),
    # (5) Computer-generated/paper-mill (PELL1 elicitor)
    priority_ctrl_dois = [
        "10.1038/s41598-022-05979-1",
        "10.1038/s41598-021-03765-z",
        "10.1038/s41598-024-84464-3",
        "10.3390/su12041558",
        "10.1155/2022/3097521",
    ]
    ctrl_by_doi = {x["doi"].lower().strip(): x for x in accessible_ctrl}
    selected_ctrl = [ctrl_by_doi[d] for d in priority_ctrl_dois if d in ctrl_by_doi]
    for x in accessible_ctrl:
        if len(selected_ctrl) >= 5:
            break
        if x not in selected_ctrl:
            selected_ctrl.append(x)
    # Fill known publication years from DOI/RW if OpenAlex missed them
    yr_fallback = {"10.1038/s41598-021-03765-z": 2021, "10.1038/s41598-024-84464-3": 2025}
    for x in selected_ctrl:
        if not x.get("publication_year"):
            x["publication_year"] = yr_fallback.get(x["doi"].lower().strip(), 2022)
    biomed_count = sum(1 for x in selected_ctrl if x["domain_tag"] == "biomed_human_disease")

    # Select 15 top post-2020 papers, year-stratified across 2020-2026 (2 per year, +1 extra in 2023/2021)
    by_year: dict[int, list[dict]] = {}
    for x in accessible_top:
        yr = x.get("publication_year") or 2020
        by_year.setdefault(yr, []).append(x)
    for yr in by_year:
        by_year[yr].sort(key=lambda x: (bool(x["valid_pdfs"]), x.get("cited_by_count") or 0), reverse=True)

    selected_top: list[dict] = []
    used_dois: set[str] = set()

    # Round-robin across years 2020..2026 so every single year gets 2-3 papers
    years = sorted(by_year.keys())
    while len(selected_top) < 15:
        added_this_round = False
        for yr in years:
            if len(selected_top) >= 15:
                break
            for cand in by_year[yr]:
                if cand["doi"] in used_dois:
                    continue
                if cand["domain_tag"] == "biomed_human_disease" and biomed_count >= 3:
                    continue
                selected_top.append(cand)
                used_dois.add(cand["doi"])
                if cand["domain_tag"] == "biomed_human_disease":
                    biomed_count += 1
                added_this_round = True
                break
        if not added_this_round:
            break

    locked = []
    for i, item in enumerate(selected_top, 1):
        item["paper_id"] = f"E{i:02d}"
        locked.append(item)
    for i, item in enumerate(selected_ctrl, 1):
        item["paper_id"] = f"C{i:02d}"
        locked.append(item)

    assert len(locked) == 20, f"Expected 20 locked papers, got {len(locked)}"
    assert biomed_count <= 3, f"Biomed cap exceeded: {biomed_count}"

    out_json = Path("data/sourcing/phase0_locked_20.json")
    out_json.write_text(json.dumps(locked, indent=2), encoding="utf-8")
    Path("paper_ids.txt").write_text("\n".join(x["doi"] for x in locked) + "\n", encoding="utf-8")
    Path("data/sourcing/phase0_skipped_log.json").write_text(json.dumps(skipped, indent=2), encoding="utf-8")

    print(f"\nLOCKED 20 PHASE 0 PAPERS (biomed_human_disease count = {biomed_count}/3 max):")
    for x in locked:
        print(
            f"  {x['paper_id']} | {x['cohort']:16s} | {str(x['publication_year']):4s} | pdfs={len(x['valid_pdfs'])} xmls={len(x['valid_xmls'])} | {x['doi']:30s} | {(x['title'] or '')[:60]}"
        )


if __name__ == "__main__":
    main()
