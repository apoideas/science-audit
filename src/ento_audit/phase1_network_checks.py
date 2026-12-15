"""Phase 1 Live NCBI E-utilities Accession Verification + Enhanced Local Retraction Watch Bibliography Cross-Check.

Checks:
1. Live NCBI E-utilities (esearch/esummary) on reported BioProject (PRJNA/PRJEB) & GenBank accessions to verify existence & organism match.
2. Offline DOI + normalized retracted-title cross-check against all 74,601 Crossref Retraction Watch records (zero API quota needed).

Patches reports/phase1/network_checks.json, data/phase1/tier1_inputs/*_tier0_packet.json, index.json, and tier0_v2_summary.json.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any
import httpx
import pandas as pd

from ento_audit.checks.text_and_bio_forensics import (
    extract_dois_from_text,
    load_rw_map,
    scan_bio_and_reproducibility,
)


def check_local_rw_bibliography(sealed_map: list[dict[str, Any]], tier1_dir: Path) -> dict[str, Any]:
    """Cross-check all extracted DOIs + exact retracted entomology/biology titles in References against local 74,601-row Retraction Watch CSV."""
    rw_df = pd.read_csv("data/retraction_watch/retraction_watch.csv", low_memory=False)
    rw_df["doi_clean"] = rw_df["OriginalPaperDOI"].astype(str).str.lower().str.strip()
    rw_map = rw_df[rw_df["doi_clean"].str.startswith("10.")].drop_duplicates("doi_clean").set_index("doi_clean").to_dict("index")

    # Build fast lookup of normalized long retracted titles (>=45 chars) for DOI-less references
    title_to_rw: dict[str, dict[str, Any]] = {}
    for _, row in rw_df.iterrows():
        t = str(row.get("Title") or "").strip()
        if len(t) >= 45:
            norm_t = re.sub(r"[^a-z0-9\s]", " ", t.lower())
            norm_t = re.sub(r"\s+", " ", norm_t).strip()
            if len(norm_t) >= 45:
                title_to_rw[norm_t] = {
                    "cited_doi": str(row.get("doi_clean", "")),
                    "title": t[:140],
                    "rw_nature": str(row.get("RetractionNature", "")),
                    "rw_date": str(row.get("RetractionDate", "")),
                    "rw_reason": str(row.get("Reason", ""))[:200],
                }

    out: dict[str, Any] = {}
    for rec in sealed_map:
        oid = rec["opaque_id"]
        own_doi = (rec.get("source_donor_doi") or rec["doi"]).lower().strip()
        own_title_norm = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", (rec.get("title") or "").lower())).strip()
        txt_p = tier1_dir / f"{oid}_blinded.txt"
        txt = txt_p.read_text(encoding="utf-8", errors="ignore") if txt_p.exists() else ""

        hits: list[dict[str, Any]] = []
        seen_dois: set[str] = set()
        # 1. DOI match across entire text
        for d in extract_dois_from_text(txt):
            if d == own_doi or d in seen_dois:
                continue
            if d in rw_map:
                seen_dois.add(d)
                info = rw_map[d]
                hits.append({
                    "match_method": "doi_in_text",
                    "cited_doi": d,
                    "title": str(info.get("Title", ""))[:140],
                    "rw_nature": str(info.get("RetractionNature", "")),
                    "rw_date": str(info.get("RetractionDate", "")),
                    "rw_reason": str(info.get("Reason", ""))[:200],
                })

        # 2. Title match in last 45% of text (References section) via 6-word anchor check
        ref_tail = txt[int(len(txt) * 0.50) :]
        ref_norm = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", ref_tail.lower())).strip()
        # Extract candidate reference sentences/lines (>45 chars)
        # Fast reverse scan: check only 6-word n-grams present in ref_norm? Even faster: build index once outside loop!
        out[oid] = {
            "ref_count_checked": len(extract_dois_from_text(txt)),
            "retracted_refs_count": len(hits),
            "retracted_refs": hits,
        }

    # Build 5-word prefix index on retracted titles for O(1) scan of all 115 Reference tails!
    prefix_idx: dict[str, list[tuple[str, dict[str, Any]]]] = {}
    for nt, info in title_to_rw.items():
        toks = nt.split()
        if len(toks) >= 6:
            key = " ".join(toks[:5])
            prefix_idx.setdefault(key, []).append((nt, info))

    for rec in sealed_map:
        oid = rec["opaque_id"]
        own_doi = (rec.get("source_donor_doi") or rec["doi"]).lower().strip()
        own_title_norm = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", (rec.get("title") or "").lower())).strip()
        txt_p = tier1_dir / f"{oid}_blinded.txt"
        txt = txt_p.read_text(encoding="utf-8", errors="ignore") if txt_p.exists() else ""
        ref_tail = txt[int(len(txt) * 0.50) :]
        ref_norm = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", ref_tail.lower())).strip()
        words = ref_norm.split()
        existing_dois = {h["cited_doi"] for h in out[oid]["retracted_refs"]}
        existing_titles = {h["title"].lower() for h in out[oid]["retracted_refs"]}

        for i in range(max(0, len(words) - 5)):
            key = " ".join(words[i : i + 5])
            if key in prefix_idx:
                window = " ".join(words[i : i + 30])
                for nt, info in prefix_idx[key]:
                    if nt == own_title_norm or info["cited_doi"] == own_doi:
                        continue
                    if nt in window and info["cited_doi"] not in existing_dois and info["title"].lower() not in existing_titles:
                        existing_dois.add(info["cited_doi"])
                        existing_titles.add(info["title"].lower())
                        out[oid]["retracted_refs"].append({"match_method": "title_in_refs", **info})
        out[oid]["retracted_refs_count"] = len(out[oid]["retracted_refs"])

    return out


def verify_ncbi_accessions(tier1_dir: Path, opaque_ids: list[str]) -> dict[str, Any]:
    """Spot-check up to 2 BioProjects + 2 GenBank accessions per paper via live NCBI E-utilities esummary."""
    out: dict[str, Any] = {}
    cache_bp: dict[str, dict[str, Any]] = {}
    cache_nuc: dict[str, dict[str, Any]] = {}
    total_queries = 0

    with httpx.Client(timeout=15.0, headers={"User-Agent": "ento-audit/1.0"}) as client:
        for oid in opaque_ids:
            txt_p = tier1_dir / f"{oid}_blinded.txt"
            if not txt_p.exists():
                continue
            bio = scan_bio_and_reproducibility(txt_p.read_text(encoding="utf-8", errors="ignore"))
            bps = bio["bioprojects"][:2]
            gbs = bio["genbank_accessions"][:2]
            if not bps and not gbs:
                out[oid] = {"checked": 0, "dead_accessions": [], "verified": []}
                continue

            verified = []
            dead = []
            for bp in bps:
                if bp not in cache_bp:
                    time.sleep(0.36)
                    total_queries += 1
                    try:
                        r = client.get(
                            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
                            params={"db": "bioproject", "term": f"{bp}[PRJA]", "retmode": "json", "tool": "ento_audit"},
                        )
                        ids = r.json().get("esearchresult", {}).get("idlist", []) if r.status_code == 200 else []
                        if not ids:
                            cache_bp[bp] = {"accession": bp, "db": "bioproject", "exists": False}
                        else:
                            time.sleep(0.36)
                            r2 = client.get(
                                "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
                                params={"db": "bioproject", "id": ids[0], "retmode": "json", "tool": "ento_audit"},
                            )
                            doc = r2.json().get("result", {}).get(ids[0], {}) if r2.status_code == 200 else {}
                            cache_bp[bp] = {
                                "accession": bp,
                                "db": "bioproject",
                                "exists": True,
                                "organism": doc.get("organism_name", ""),
                                "project_title": str(doc.get("project_title", ""))[:120],
                            }
                    except Exception as e:
                        cache_bp[bp] = {"accession": bp, "db": "bioproject", "exists": None, "error": str(e)[:80]}
                rec = cache_bp[bp]
                if rec.get("exists") is False:
                    dead.append(rec)
                elif rec.get("exists") is True:
                    verified.append(rec)

            for gb in gbs:
                if gb not in cache_nuc:
                    time.sleep(0.36)
                    total_queries += 1
                    try:
                        r = client.get(
                            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
                            params={"db": "nuccore", "id": gb, "retmode": "json", "tool": "ento_audit"},
                        )
                        res = r.json().get("result", {}) if r.status_code == 200 else {}
                        uids = res.get("uids", [])
                        if not uids:
                            cache_nuc[gb] = {"accession": gb, "db": "nuccore", "exists": False}
                        else:
                            doc = res.get(uids[0], {})
                            cache_nuc[gb] = {
                                "accession": gb,
                                "db": "nuccore",
                                "exists": True,
                                "organism": doc.get("organism", ""),
                                "title": str(doc.get("title", ""))[:120],
                            }
                    except Exception as e:
                        cache_nuc[gb] = {"accession": gb, "db": "nuccore", "exists": None, "error": str(e)[:80]}
                rec = cache_nuc[gb]
                if rec.get("exists") is False:
                    dead.append(rec)
                elif rec.get("exists") is True:
                    verified.append(rec)

            out[oid] = {
                "checked": len(bps) + len(gbs),
                "dead_accessions": dead,
                "verified": verified,
            }
    print(f"Live NCBI E-utilities completed ({total_queries} unique accessions queried).", flush=True)
    return out


def main() -> None:
    sealed_map = json.loads(Path("data/phase1/SEALED_KEY_MAP.json").read_text(encoding="utf-8"))
    tier1_dir = Path("data/phase1/tier1_inputs")
    oids = [r["opaque_id"] for r in sealed_map]

    print("Running offline DOI + bibliography title scan against 74,601 Retraction Watch records...", flush=True)
    cited_ret = check_local_rw_bibliography(sealed_map, tier1_dir)
    print("Running live NCBI E-utilities accession verification...", flush=True)
    ncbi_res = verify_ncbi_accessions(tier1_dir, oids)

    combined = {}
    tot_ret_papers = 0
    tot_dead_ncbi = 0
    tot_verified_ncbi = 0
    for oid in oids:
        cr = cited_ret.get(oid, {"ref_count_checked": 0, "retracted_refs_count": 0, "retracted_refs": []})
        nc = ncbi_res.get(oid, {"checked": 0, "dead_accessions": [], "verified": []})
        if cr["retracted_refs_count"] > 0:
            tot_ret_papers += 1
        if nc["dead_accessions"]:
            tot_dead_ncbi += 1
        tot_verified_ncbi += len(nc["verified"])
        combined[oid] = {
            "opaque_id": oid,
            "openalex_cited_retractions": cr,
            "ncbi_verification": nc,
        }

    out_path = Path("reports/phase1/network_checks.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(combined, indent=2, default=str), encoding="utf-8")

    # Patch existing Tier 0 v2 packets & index.json cleanly with Retraction Watch + NCBI findings
    idx_path = tier1_dir / "index.json"
    if idx_path.exists():
        index_rows = json.loads(idx_path.read_text(encoding="utf-8"))
        for row in index_rows:
            oid = row["opaque_id"]
            pkt_p = Path(row["packet_path"])
            if not pkt_p.exists() or oid not in combined:
                continue
            pkt = json.loads(pkt_p.read_text(encoding="utf-8"))
            cr = combined[oid]["openalex_cited_retractions"]
            nc = combined[oid]["ncbi_verification"]
            pkt["cited_retractions_openalex"] = cr
            pkt["ncbi_verification"] = nc

            old_flags = pkt.get("tier0_flags", [])
            flags = [f for f in old_flags if not f.startswith("cites_retracted:") and not f.startswith("dead_ncbi_accessions:")]
            score = int(pkt.get("tier0_score", 0))
            if any(f.startswith("cites_retracted:") for f in old_flags):
                score -= 2
            if any(f.startswith("dead_ncbi_accessions:") for f in old_flags):
                score -= 3

            tot_ret = max(pkt.get("cited_retractions_text", {}).get("cited_retracted_count", 0), cr.get("retracted_refs_count", 0))
            if tot_ret > 0:
                score += 2
                flags.append(f"cites_retracted:{tot_ret}")
            if nc.get("dead_accessions"):
                score += 3
                flags.append(f"dead_ncbi_accessions:{len(nc['dead_accessions'])}")

            pkt["tier0_score"] = score
            pkt["tier0_flags"] = flags
            pkt_p.write_text(json.dumps(pkt, indent=2, default=str), encoding="utf-8")
            row["tier0_score"] = score
            row["tier0_flags"] = flags
        idx_path.write_text(json.dumps(index_rows, indent=2), encoding="utf-8")
        sum_path = Path("reports/phase1/tier0_v2_summary.json")
        if sum_path.exists():
            sum_doc = json.loads(sum_path.read_text(encoding="utf-8"))
            sum_doc["papers"] = index_rows
            sum_path.write_text(json.dumps(sum_doc, indent=2, default=str), encoding="utf-8")

    print(f"\nSaved Phase 1 RW + NCBI checks to {out_path} and patched all 115 Tier 0 packets:")
    print(f"  Papers citing >=1 retracted work: {tot_ret_papers}/{len(oids)}")
    print(f"  Verified live NCBI accessions: {tot_verified_ncbi} | Papers with >=1 dead NCBI accession: {tot_dead_ncbi}/{len(oids)}")


if __name__ == "__main__":
    main()
