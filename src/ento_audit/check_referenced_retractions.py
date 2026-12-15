"""Check all OpenAlex-indexed cited references of our 20 Phase 0 papers against Crossref Retraction Watch."""

from __future__ import annotations

import json
import os
from pathlib import Path
import dotenv
import httpx
import pandas as pd

dotenv.load_dotenv(os.path.expanduser("~/.env"))
API_KEY = os.getenv("OPENALEX_API_KEY", "")


def main() -> None:
    cohort = json.loads(Path("data/sourcing/phase0_locked_20.json").read_text(encoding="utf-8"))
    rw = pd.read_csv("data/retraction_watch/retraction_watch.csv", low_memory=False)
    rw["doi_clean"] = rw["OriginalPaperDOI"].astype(str).str.lower().str.strip()
    rw_map = rw[rw["doi_clean"].str.startswith("10.")].drop_duplicates("doi_clean").set_index("doi_clean").to_dict("index")

    out: dict[str, dict] = {}
    with httpx.Client(timeout=30.0) as client:
        for p in cohort:
            pid = p["paper_id"]
            doi = p["doi"]
            # Fetch work metadata including referenced_works
            params = {"select": "id,doi,referenced_works,cited_by_count,publication_year"}
            if API_KEY:
                params["api_key"] = API_KEY
            r = client.get(f"https://api.openalex.org/works/https://doi.org/{doi}", params=params)
            if r.status_code != 200:
                out[pid] = {"doi": doi, "ref_count": 0, "retracted_refs": [], "error": r.status_code}
                continue
            w = r.json()
            refs = w.get("referenced_works", [])
            # Batch-fetch cited works in chunks of 50 to check is_retracted AND match RW DOI!
            retracted_hits = []
            for i in range(0, len(refs), 50):
                chunk = [x.replace("https://openalex.org/", "") for x in refs[i : i + 50]]
                filt = "openalex_id:" + "|".join(chunk)
                p2 = {"filter": filt, "per-page": 50, "select": "id,doi,title,publication_year,is_retracted"}
                if API_KEY:
                    p2["api_key"] = API_KEY
                r2 = client.get("https://api.openalex.org/works", params=p2)
                if r2.status_code != 200:
                    continue
                for cw in r2.json().get("results", []):
                    cdoi = (cw.get("doi") or "").replace("https://doi.org/", "").lower().strip()
                    rw_hit = rw_map.get(cdoi) if cdoi else None
                    if cw.get("is_retracted") or rw_hit:
                        retracted_hits.append(
                            {
                                "cited_doi": cdoi,
                                "title": cw.get("title") or (rw_hit or {}).get("Title", ""),
                                "year": cw.get("publication_year"),
                                "openalex_retracted": bool(cw.get("is_retracted")),
                                "rw_nature": (rw_hit or {}).get("RetractionNature"),
                                "rw_date": (rw_hit or {}).get("RetractionDate"),
                                "rw_reason": (rw_hit or {}).get("Reason"),
                            }
                        )
            out[pid] = {
                "doi": doi,
                "cohort": p["cohort"],
                "ref_count": len(refs),
                "retracted_refs_count": len(retracted_hits),
                "retracted_refs": retracted_hits,
            }
            print(f"  {pid} ({p['cohort'][:4]}): refs={len(refs):3d} | retracted_refs={len(retracted_hits)}")
            for h in retracted_hits:
                print(f"      -> {h['cited_doi']} ({h['year']}) | {h['rw_nature']} | {str(h['rw_reason'])[:75]}")

    Path("reports/cited_retractions_full.json").write_text(json.dumps(out, indent=2, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
