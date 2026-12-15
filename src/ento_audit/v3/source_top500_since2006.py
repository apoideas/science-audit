"""Source Top 500 Empirical & Quantitative Meta-Analysis Entomology Papers Since 2006 (2006-2026).

Queries OpenAlex subfield 1109 (Insect Science) + 16 dedicated entomology journals across 2006-2026 sorted by
cited_by_count:desc, enforces strict empirical/meta-analysis pre-filtering and <=15% biomedical cap, adds retracted
controls from 2006-2026, and reuses any already-downloaded PDFs from Phase 0/1/v2 zero-cost.
"""

from __future__ import annotations

import json
import re
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any
import pandas as pd

from ento_audit.phase1_source import ENTO_ISSNS, OPENALEX_CLI, SELECT_FIELDS
from ento_audit.v2.source_wave import INSECT_KW, is_clean_empirical_candidate, tag_domain

OUT_DIR = Path("data/v3/top500_2006/sourcing")


def fetch_oa(flt: str, out_file: Path, page: int = 1, per_page: int = 100) -> list[dict[str, Any]]:
    if out_file.exists() and out_file.stat().st_size > 200:
        return json.loads(out_file.read_text(encoding="utf-8")).get("results", [])
    cmd = [
        "uv", "run", OPENALEX_CLI, "filter", "works",
        "--filter", flt,
        "--sort", "cited_by_count:desc",
        "--per-page", str(per_page),
        "--page", str(page),
        "--select", SELECT_FIELDS,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"WARN OpenAlex failed {out_file.name}: {res.stderr[:220]}")
        return []
    data = json.loads(res.stdout)
    out_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data.get("results", [])


def _has_local_pdf(doi: str) -> bool:
    for base in [
        Path("data/papers"), Path("data/phase1/papers"),
        Path("data/v2/wave1/papers"), Path("data/v2/wave2/papers"),
        Path("data/v2/wave3/papers"), Path("data/v2/wave4/papers"),
        Path("data/v3/gordon_lab/papers"), Path("data/v3/tsutsui_lab/papers"),
        Path("data/v3/top500_2006/papers"),
    ]:
        if not base.is_dir():
            continue
        p = base / doi.replace("/", "_")
        if p.is_dir() and any(f.stat().st_size > 12_000 and f.read_bytes()[:5] == b"%PDF-" for f in p.glob("*.pdf")):
            return True
    return False


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    issn_flt = "|".join(ENTO_ISSNS)

    # Fetch top-cited OA entomology articles across 2006-2026 in 3 historical brackets + 2020-2026 cached pools
    queries = [
        ("oa_1109_2006_2012", "primary_topic.subfield.id:subfields/1109,is_oa:true,type:article,is_retracted:false,publication_year:2006-2012", (1, 2, 3, 4)),
        ("oa_1109_2013_2019", "primary_topic.subfield.id:subfields/1109,is_oa:true,type:article,is_retracted:false,publication_year:2013-2019", (1, 2, 3, 4)),
        ("oa_1109_2020_2026", "primary_topic.subfield.id:subfields/1109,is_oa:true,type:article,is_retracted:false,publication_year:2020-2026", (1, 2, 3)),
        ("oa_ento_2006_2012", f"primary_location.source.issn:{issn_flt},is_oa:true,type:article,is_retracted:false,publication_year:2006-2012", (1, 2, 3)),
        ("oa_ento_2013_2019", f"primary_location.source.issn:{issn_flt},is_oa:true,type:article,is_retracted:false,publication_year:2013-2019", (1, 2, 3)),
        ("oa_ento_2020_2026", f"primary_location.source.issn:{issn_flt},is_oa:true,type:article,is_retracted:false,publication_year:2020-2026", (1, 2)),
    ]

    raw_top: dict[str, dict[str, Any]] = {}
    for prefix, flt, pages in queries:
        for pg in pages:
            works = fetch_oa(flt, OUT_DIR / f"{prefix}_p{pg}.json", page=pg)
            for w in works:
                doi = (w.get("doi") or "").replace("https://doi.org/", "").lower().strip()
                if not doi:
                    continue
                yr = int(w.get("publication_year") or 0)
                if yr < 2006 or yr > 2026:
                    continue
                ok, kind = is_clean_empirical_candidate(w)
                if not ok:
                    continue
                venue = (((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "")
                cit = int(w.get("cited_by_count") or 0)
                prev = raw_top.get(doi)
                if not prev or cit > prev["cited_by_count"]:
                    raw_top[doi] = {
                        "doi": doi,
                        "openalex_id": (w.get("id") or "").replace("https://openalex.org/", ""),
                        "title": (w.get("title") or "").strip(),
                        "journal": venue,
                        "publication_year": yr,
                        "cited_by_count": cit,
                        "fwci": float(w.get("fwci") or 0.0),
                        "domain_tag": tag_domain(w.get("title") or "", venue),
                        "cohort": "top500_since2006",
                        "pre_type": kind,
                    }

    print(f"Filtered unique top empirical candidates (2006-2026): {len(raw_top)}")

    # Pure citation-ranked Top 1,280 buffer (with hard <=15% biomedical cap) so PMC S3 + Publisher OA quickly lock >=500 verified empirical papers!
    ranked = sorted(raw_top.values(), key=lambda x: (-x["cited_by_count"], -x["fwci"]))
    buffer_n = 1280
    biomed_cap = int(buffer_n * 0.14)
    selected_top: list[dict[str, Any]] = []
    biomed_n = 0
    for rec in ranked:
        if len(selected_top) >= buffer_n:
            break
        if rec["domain_tag"] == "biomed_human_disease":
            if biomed_n >= biomed_cap:
                continue
            biomed_n += 1
        selected_top.append(rec)

    # Pull 24 retracted entomology controls from 2006-2026 via local Retraction Watch CSV
    rw_df = pd.read_csv("data/retraction_watch/retraction_watch.csv", low_memory=False)
    rw_df["doi_clean"] = rw_df["OriginalPaperDOI"].fillna("").astype(str).str.lower().str.strip()
    oa_pub = ("10.1038/", "10.1371/", "10.3390/", "10.3389/", "10.1186/", "10.1155/", "10.1007/", "10.1016/", "10.7717/", "10.1093/", "10.1111/")
    ret_cands: dict[str, dict[str, Any]] = {}
    for _, row in rw_df.iterrows():
        d = str(row["doi_clean"])
        if not d.startswith("10.") or d in raw_top or d in ret_cands:
            continue
        if str(row.get("RetractionNature", "")).strip().lower() != "retraction":
            continue
        m_yr = re.search(r"(20(?:0[6-9]|1\d|2[0-6]))", str(row.get("OriginalPaperDate", "")))
        if not m_yr:
            continue
        yr = int(m_yr.group(1))
        ttl = str(row.get("Title", "")).strip()
        jrn = str(row.get("Journal", "")).strip()
        rsn = str(row.get("Reason", ""))[:200]
        if any(k in (ttl + " " + jrn).lower() for k in INSECT_KW) and len(ttl) >= 25:
            is_admin = "error by journal/publisher" in rsn.lower() and "data" not in rsn.lower() and "image" not in rsn.lower()
            ret_cands[d] = {
                "doi": d,
                "openalex_id": None,
                "title": ttl,
                "journal": jrn,
                "publication_year": yr,
                "cited_by_count": 0,
                "fwci": 0.0,
                "domain_tag": tag_domain(ttl, jrn),
                "cohort": "retracted_control",
                "rw_reason": rsn,
                "_prio": (0 if is_admin else 1, 1 if d.startswith(oa_pub) else 0, yr),
            }
    selected_ret = sorted(ret_cands.values(), key=lambda x: x["_prio"], reverse=True)[:24]
    for r in selected_ret:
        r.pop("_prio", None)

    combined = selected_top + selected_ret
    (OUT_DIR / "top500_candidate_buffer.json").write_text(json.dumps(combined, indent=2), encoding="utf-8")

    finder_items = []
    reused = 0
    for rec in combined:
        if _has_local_pdf(rec["doi"]):
            reused += 1
            continue
        item: dict[str, Any] = {"doi": rec["doi"], "name_by": "doi", "content_needed": ["fulltext_pdf", "supplements"]}
        if rec.get("openalex_id"):
            item["openalex"] = rec["openalex_id"]
        finder_items.append(item)

    (OUT_DIR / "top500_paper_finder_input.json").write_text(json.dumps(finder_items, indent=2), encoding="utf-8")

    decades = Counter("2006-2010" if x["publication_year"] <= 2010 else ("2011-2015" if x["publication_year"] <= 2015 else ("2016-2019" if x["publication_year"] <= 2019 else "2020-2026")) for x in selected_top)
    print(f"Saved Top-500 (2006-2026) buffer: top={len(selected_top)} (biomed={biomed_n}), retracted={len(selected_ret)}, total={len(combined)}")
    print(f"  Citation range of buffered top-820: {selected_top[-1]['cited_by_count']} to {selected_top[0]['cited_by_count']}")
    print(f"  Era distribution: {dict(sorted(decades.items()))}")
    print(f"  Already local valid PDFs (zero-cost reuse): {reused} | Queued for download: {len(finder_items)}")


if __name__ == "__main__":
    main()
