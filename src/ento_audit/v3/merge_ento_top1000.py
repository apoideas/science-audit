"""Merge the 492 reused v3 Top-500 audits + 508 fresh v3 expansion audits into the unified
Top-1,000 Entomology Since 2006 dataset (ranked 1..1,000 by citations), canonicalize journal names,
attach OpenAlex journal prestige metrics (`2yr_mean_citedness`, `h_index`), and triangulate
4-source grant metadata for all apparent Level 3 misconduct papers!
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from ento_audit.v3.enrich_grants_and_prestige import enrich_l3_grants

# Canonicalize Medline abbreviations from EuropePMC to exact OpenAlex journal display names
JOURNAL_CANON = {
    "plos one": "PLOS ONE",
    "plos genet": "PLOS Genetics",
    "plos pathog": "PLOS Pathogens",
    "plos biol": "PLOS Biology",
    "plos negl trop dis": "PLOS Neglected Tropical Diseases",
    "plos comput biol": "PLOS Computational Biology",
    "elife": "eLife",
    "nat commun": "Nature Communications",
    "sci rep": "Scientific Reports",
    "proc natl acad sci u s a": "Proceedings of the National Academy of Sciences",
    "proc biol sci": "Proceedings of the Royal Society B: Biological Sciences",
    "curr biol": "Current Biology",
    "bmc genomics": "BMC Genomics",
    "bmc biol": "BMC Biology",
    "bmc evol biol": "BMC Evolutionary Biology",
    "mol ecol": "Molecular Ecology",
    "mol biol evol": "Molecular Biology and Evolution",
    "genome biol": "Genome Biology",
    "genome res": "Genome Research",
    "parasit vectors": "Parasites & Vectors",
    "front microbiol": "Frontiers in Microbiology",
    "front physiol": "Frontiers in Physiology",
    "front plant sci": "Frontiers in Plant Science",
    "front ecol evol": "Frontiers in Ecology and Evolution",
    "j insect sci": "Journal of Insect Science",
    "j pest sci": "Journal of Pest Science",
    "pest manag sci": "Pest Management Science",
    "insect biochem mol biol": "Insect Biochemistry and Molecular Biology",
    "j exp biol": "Journal of Experimental Biology",
    "ecol lett": "Ecology Letters",
    "ecol evol": "Ecology and Evolution",
    "philos trans r soc lond b biol sci": "Philosophical Transactions of the Royal Society B: Biological Sciences",
    "int j mol sci": "International Journal of Molecular Sciences",
    "int j environ res public health": "International Journal of Environmental Research and Public Health",
    "mabs": "mAbs",
    "mbio": "mBio",
    "pnas": "Proceedings of the National Academy of Sciences",
    "trends ecol evol": "Trends in Ecology & Evolution",
    "annu rev entomol": "Annual Review of Entomology",
    "j econ entomol": "Journal of Economic Entomology",
    "biocontrol": "BioControl",
    "insect sci": "Insect Science",
    "nucleic acids res": "Nucleic Acids Research",
    "nat genet": "Nature Genetics",
    "nat ecol evol": "Nature Ecology & Evolution",
    "nat plants": "Nature Plants",
    "nat microbiol": "Nature Microbiology",
    "nat neurosci": "Nature Neuroscience",
    "nat biotechnol": "Nature Biotechnology",
    "nat methods": "Nature Methods",
    "sci adv": "Science Advances",
    "sci transl med": "Science Translational Medicine",
    "cell host microbe": "Cell Host & Microbe",
    "dev cell": "Developmental Cell",
    "mol cell": "Molecular Cell",
    "animal nutrition": "Animal Nutrition",
    "j cell biol": "Journal of Cell Biology",
    "front genet": "Frontiers in Genetics",
    "dis model mech": "Disease Models & Mechanisms",
    "front neural circuits": "Frontiers in Neural Circuits",
    "j agric food chem": "Journal of Agricultural and Food Chemistry",
    "neural dev": "Neural Development",
    "bmc neurosci": "BMC Neuroscience",
    "j comp neurol": "Journal of Comparative Neurology",
    "nat cell biol": "Nature Cell Biology",
    "rna biol": "RNA Biology",
    "evol appl": "Evolutionary Applications",
}


def canon_journal(name: str) -> str:
    nm = re.sub(r"\s*\([^)]+\)\s*$", "", (name or "").strip())
    return JOURNAL_CANON.get(nm.lower(), nm)


def main() -> None:
    locked = json.loads(Path("data/v3/ento_top1000_2006/LOCKED_FULL_COHORT.json").read_text(encoding="utf-8"))
    prev_500 = json.loads(Path("reports/v3/top500_2006/targeted_master_audit.json").read_text(encoding="utf-8"))
    new_508 = json.loads(Path("reports/v3/ento_top1000_2006/targeted_master_audit.json").read_text(encoding="utf-8"))
    prestige_cache = json.loads(Path("reports/v3/journal_prestige_cache.json").read_text(encoding="utf-8"))

    # Build journal prestige lookup by source_id and lowercase canonical display_name
    prestige_by_name: dict[str, dict[str, Any]] = {}
    for k, v in prestige_cache.items():
        if isinstance(v, dict) and v.get("display_name"):
            dn = canon_journal(v["display_name"]).lower()
            if dn not in prestige_by_name or v.get("h_index", 0) > prestige_by_name[dn].get("h_index", 0):
                prestige_by_name[dn] = v

    audit_by_doi: dict[str, dict[str, Any]] = {}
    for rec in prev_500:
        d = (rec.get("doi") or "").lower().strip()
        if rec.get("cohort") not in {"retracted_control", "synthetic_control"} and not d.startswith("synth/"):
            rec["v3_batch"] = "top500_2006"
            audit_by_doi[d] = rec
    for rec in new_508:
        d = (rec.get("doi") or "").lower().strip()
        if rec.get("cohort") not in {"retracted_control", "synthetic_control"} and not d.startswith("synth/"):
            rec["v3_batch"] = "ento_top1000_expansion"
            audit_by_doi[d] = rec

    unified_main: list[dict[str, Any]] = []
    missing = 0
    for rk, lock_rec in enumerate(locked, 1):
        doi = lock_rec["doi"].lower().strip()
        aud = audit_by_doi.get(doi)
        if not aud:
            missing += 1
            continue
        merged = dict(aud)
        merged["citation_rank"] = rk
        merged["cited_by_count"] = int(lock_rec.get("cited_by_count") or merged.get("cited_by_count") or 0)
        merged["source_id"] = lock_rec.get("source_id") or merged.get("source_id")
        merged["local_dir"] = lock_rec.get("local_dir") or merged.get("local_dir")
        merged["openalex_funders"] = lock_rec.get("openalex_funders") or []
        merged["openalex_awards"] = lock_rec.get("openalex_awards") or []
        merged["cohort"] = "ento_top1000_since2006"

        # Canonical journal + prestige metrics
        raw_j = lock_rec.get("journal") or merged.get("journal") or ""
        cj = canon_journal(raw_j)
        pinfo = (
            prestige_cache.get(str(merged.get("source_id") or ""))
            or prestige_by_name.get(cj.lower())
            or prestige_cache.get(f"NAME::{raw_j}")
            or {}
        )
        if pinfo.get("display_name"):
            cj = canon_journal(pinfo["display_name"])
        merged["journal"] = cj
        merged["journal_2yr_citedness"] = pinfo.get("two_yr_mean_citedness")
        merged["journal_h_index"] = pinfo.get("h_index")
        merged["journal_publisher"] = pinfo.get("host_organization_name") or ""
        unified_main.append(merged)

    # Combine sealed controls from both batches (15 retracted + 10 synthetic traps)
    controls: list[dict[str, Any]] = []
    for batch_name, src_list in [("top500_2006", prev_500), ("ento_top1000_expansion", new_508)]:
        for rec in src_list:
            if rec.get("cohort") in {"retracted_control", "synthetic_control"}:
                c = dict(rec)
                c["v3_batch"] = batch_name
                c["citation_rank"] = None
                controls.append(c)

    # Summary stats
    tiers = Counter(r["final_triage_tier"] for r in unified_main)
    l3_rows = [r for r in unified_main if r["final_triage_tier"] == "L3_misconduct"]
    l2s_rows = [r for r in unified_main if r["final_triage_tier"] == "L2_serious"]
    has_prest = sum(1 for r in unified_main if r.get("journal_2yr_citedness") is not None)

    print(f"Unified Top-1,000 Entomology: n={len(unified_main)} (missing={missing}), controls={len(controls)}")
    print(f"  Tiers: {dict(tiers)} | Journal prestige coverage: {has_prest}/{len(unified_main)}")
    print(f"  L3 count={len(l3_rows)} ({100*len(l3_rows)/len(unified_main):.2f}%), L2_serious={len(l2s_rows)} ({100*len(l2s_rows)/len(unified_main):.2f}%)")

    # By citation rank decile (1-100, 101-200, ..., 901-1000)
    print("\n  Prevalence by Citation Rank Decile:")
    for dec in range(10):
        lo, hi = dec * 100 + 1, (dec + 1) * 100
        sub = [r for r in unified_main if lo <= r["citation_rank"] <= hi]
        l3_n = sum(1 for r in sub if r["final_triage_tier"] == "L3_misconduct")
        l2_n = sum(1 for r in sub if r["final_triage_tier"] == "L2_serious")
        c_lo, c_hi = min(r["cited_by_count"] for r in sub), max(r["cited_by_count"] for r in sub)
        print(f"    Rank {lo:4d}-{hi:4d} (cit {c_lo:4d}-{c_hi:4d}): L3={l3_n:2d} ({l3_n:.1f}%), L2s={l2_n:2d} ({l2_n:.1f}%)")

    # Enrich ALL L3 papers with 4-source grant metadata!
    print(f"\nTriangulating 4-source grants for all {len(l3_rows)} Entomology Top-1,000 L3 papers...")
    for r in l3_rows:
        g = enrich_l3_grants(r)
        r["grants_info"] = g
        print(f"  [Rank #{r['citation_rank']}] {r['journal']} ({r['publication_year']}, {r['cited_by_count']} cit) {r['doi']}")
        print(f"     Grants: {g['grants_summary_line'][:180]}")

    out_path = Path("reports/v3/ento_top1000_2006/unified_1000_audit.json")
    out_path.write_text(json.dumps({"main": unified_main, "controls": controls}, indent=2), encoding="utf-8")
    print(f"\nSaved unified dataset -> {out_path}")


if __name__ == "__main__":
    main()
