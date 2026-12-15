"""Source Top 1,000 Empirical & Quantitative Meta-Analysis Entomology Papers Since 2006 (2006-2026).

Comprehensive look: does NOT exclude papers audited previously.
- Queries OpenAlex subfield 1109 (Insect Science) + 16 dedicated entomology journals (2006-2026)
  sorted strictly by cited_by_count:desc across 4 time brackets so we capture the true global OA top 1,000+.
- Captures primary_location.source.id (for exact OpenAlex journal prestige metrics: 2yr_mean_citedness, h_index)
  and funding metadata (awards/funders) directly from OpenAlex.
- Reuses all already-downloaded valid local PDFs zero-cost across Phase 0/1/v2/v3.
- Pulls 24 additional retracted entomology controls (2006-2026) from Retraction Watch (excluding any already in top500_2006).
"""

from __future__ import annotations

import json
import os
import re
import time
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd

from ento_audit.phase1_source import ENTO_ISSNS
from ento_audit.v2.source_wave import INSECT_KW, is_clean_empirical_candidate, tag_domain

OUT_DIR = Path("data/v3/ento_top1000_2006/sourcing")
SELECT_FIELDS = (
    "id,doi,ids,title,publication_year,cited_by_count,fwci,type,"
    "open_access,primary_location,primary_topic,is_retracted,referenced_works_count,funders,awards"
)


def _load_openalex_key() -> str:
    key = os.environ.get("OPENALEX_API_KEY", "").strip()
    if key:
        return key
    env_p = Path(".env")
    if env_p.exists():
        for line in env_p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("OPENALEX_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def fetch_oa_api(flt: str, out_file: Path, api_key: str, page: int = 1, per_page: int = 200, offline: bool = False) -> list[dict[str, Any]]:
    if out_file.exists() and out_file.stat().st_size > 200:
        return json.loads(out_file.read_text(encoding="utf-8")).get("results", [])
    if offline:
        return []
    params = {
        "filter": flt,
        "sort": "cited_by_count:desc",
        "per-page": str(per_page),
        "page": str(page),
        "select": SELECT_FIELDS,
    }
    if api_key:
        params["api_key"] = api_key
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "EntoAudit-v3/1.0 (mailto:research-integrity-audit@example.org)"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            out_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
            time.sleep(0.8)
            return data.get("results", [])
        except Exception as e:
            if attempt == 2:
                print(f"WARN OpenAlex failed {out_file.name}: {e}")
                return []
            time.sleep(3.0 * (attempt + 1))
    return []


def _has_local_pdf(doi: str) -> bool:
    slug = doi.replace("/", "_")
    for base in [
        Path("data/v3/ento_top1000_2006/papers"),
        Path("data/v3/top500_2006/papers"),
        Path("data/v3/tsutsui_lab/papers"),
        Path("data/v3/gordon_lab/papers"),
        Path("data/v2/wave4/papers"),
        Path("data/v2/wave3/papers"),
        Path("data/v2/wave2/papers"),
        Path("data/v2/wave1/papers"),
        Path("data/phase1/papers"),
        Path("data/papers"),
    ]:
        if not base.is_dir():
            continue
        p = base / slug
        if p.is_dir() and any(f.stat().st_size > 12_000 and f.read_bytes()[:5] == b"%PDF-" for f in p.glob("*.pdf")):
            return True
    return False


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    api_key = _load_openalex_key()
    issn_flt = "|".join(ENTO_ISSNS)

    # Pull generous top-cited OA slices across 2006-2026 (per_page=200!) to cleanly cover top 1,000+ empirical papers
    queries = [
        ("oa_1109_2006_2012", "primary_topic.subfield.id:subfields/1109,is_oa:true,type:article,is_retracted:false,publication_year:2006-2012", (1, 2, 3, 4, 5)),
        ("oa_1109_2013_2019", "primary_topic.subfield.id:subfields/1109,is_oa:true,type:article,is_retracted:false,publication_year:2013-2019", (1, 2, 3, 4, 5, 6)),
        ("oa_1109_2020_2026", "primary_topic.subfield.id:subfields/1109,is_oa:true,type:article,is_retracted:false,publication_year:2020-2026", (1, 2, 3, 4, 5)),
        ("oa_ento_2006_2012", f"primary_location.source.issn:{issn_flt},is_oa:true,type:article,is_retracted:false,publication_year:2006-2012", (1, 2, 3, 4)),
        ("oa_ento_2013_2019", f"primary_location.source.issn:{issn_flt},is_oa:true,type:article,is_retracted:false,publication_year:2013-2019", (1, 2, 3, 4)),
        ("oa_ento_2020_2026", f"primary_location.source.issn:{issn_flt},is_oa:true,type:article,is_retracted:false,publication_year:2020-2026", (1, 2, 3)),
    ]

    import sys
    offline = "--offline" in sys.argv
    raw_top: dict[str, dict[str, Any]] = {}
    for prefix, flt, pages in queries:
        for pg in pages:
            works = fetch_oa_api(flt, OUT_DIR / f"{prefix}_p{pg}.json", api_key=api_key, page=pg, per_page=200, offline=offline)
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
                src = (w.get("primary_location") or {}).get("source") or {}
                venue = src.get("display_name") or ""
                src_id = (src.get("id") or "").replace("https://openalex.org/", "")
                pmcid = ((w.get("ids") or {}).get("pmcid") or "").replace("https://www.ncbi.nlm.nih.gov/pmc/articles/", "").strip("/")
                if pmcid and not pmcid.upper().startswith("PMC"):
                    pmcid = f"PMC{pmcid}"
                cit = int(w.get("cited_by_count") or 0)
                prev = raw_top.get(doi)
                if not prev or cit > prev["cited_by_count"]:
                    raw_top[doi] = {
                        "doi": doi,
                        "openalex_id": (w.get("id") or "").replace("https://openalex.org/", ""),
                        "pmcid": pmcid or None,
                        "title": (w.get("title") or "").strip(),
                        "journal": venue,
                        "source_id": src_id or None,
                        "publication_year": yr,
                        "cited_by_count": cit,
                        "fwci": float(w.get("fwci") or 0.0),
                        "domain_tag": tag_domain(w.get("title") or "", venue),
                        "cohort": "ento_top1000_since2006",
                        "pre_type": kind,
                        "openalex_funders": w.get("funders") or [],
                        "openalex_awards": w.get("awards") or [],
                    }

    print(f"Filtered unique top empirical entomology candidates (2006-2026): {len(raw_top)}")

    # Load previously v3-audited Top-500 DOIs so we guarantee seamless continuity and know exact overlap
    prev_v3_dois: set[str] = set()
    prev_ret_dois: set[str] = set()
    prev_p = Path("reports/v3/top500_2006/targeted_master_audit.json")
    if prev_p.exists():
        for rec in json.loads(prev_p.read_text(encoding="utf-8")):
            d = (rec.get("doi") or "").lower().strip()
            if rec.get("cohort") == "retracted_control":
                prev_ret_dois.add(d)
            elif not d.startswith("synth/"):
                prev_v3_dois.add(d)

    # Pure citation-ranked Top 2,400 buffer (<=15% biomed cap) so PMC S3 + local reuse easily locks >=1,000 verified empirical papers!
    ranked = sorted(raw_top.values(), key=lambda x: (-x["cited_by_count"], -x["fwci"]))
    buffer_n = 2400
    biomed_cap = int(buffer_n * 0.145)
    selected_top: list[dict[str, Any]] = []
    biomed_n = 0
    for rec in ranked:
        if len(selected_top) >= buffer_n:
            break
        if rec["domain_tag"] == "biomed_human_disease":
            if biomed_n >= biomed_cap:
                continue
            biomed_n += 1
        rec["already_v3_audited"] = rec["doi"] in prev_v3_dois
        selected_top.append(rec)

    # Pull 24 fresh retracted entomology controls from 2006-2026 (excluding those already audited in top500_2006)
    rw_df = pd.read_csv("data/retraction_watch/retraction_watch.csv", low_memory=False)
    rw_df["doi_clean"] = rw_df["OriginalPaperDOI"].fillna("").astype(str).str.lower().str.strip()
    oa_pub = ("10.1038/", "10.1371/", "10.3390/", "10.3389/", "10.1186/", "10.1155/", "10.1007/", "10.1016/", "10.7717/", "10.1093/", "10.1111/")
    ret_cands: dict[str, dict[str, Any]] = {}
    for _, row in rw_df.iterrows():
        d = str(row["doi_clean"])
        if not d.startswith("10.") or d in raw_top or d in prev_ret_dois or d in ret_cands:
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
                "pmcid": None,
                "title": ttl,
                "journal": jrn,
                "source_id": None,
                "publication_year": yr,
                "cited_by_count": 0,
                "fwci": 0.0,
                "domain_tag": tag_domain(ttl, jrn),
                "cohort": "retracted_control",
                "rw_reason": rsn,
                "already_v3_audited": False,
                "_prio": (0 if is_admin else 1, 1 if d.startswith(oa_pub) else 0, yr),
            }
    selected_ret = sorted(ret_cands.values(), key=lambda x: x["_prio"], reverse=True)[:24]
    for r in selected_ret:
        r.pop("_prio", None)

    combined = selected_top + selected_ret
    (OUT_DIR / "ento_top1000_candidate_buffer.json").write_text(json.dumps(combined, indent=2), encoding="utf-8")

    # Queue ONLY papers without local valid PDFs (prioritizing PMC-indexed ones first for 2-minute S3 download!)
    finder_pmc: list[dict[str, Any]] = []
    finder_other: list[dict[str, Any]] = []
    reused = 0
    for rec in combined:
        if _has_local_pdf(rec["doi"]):
            reused += 1
            continue
        item: dict[str, Any] = {"doi": rec["doi"], "name_by": "doi", "content_needed": ["fulltext_pdf", "supplements"]}
        if rec.get("openalex_id"):
            item["openalex"] = rec["openalex_id"]
        if rec.get("pmcid") or rec.get("cohort") == "retracted_control":
            if rec.get("pmcid"):
                item["pmcid"] = rec["pmcid"]
            finder_pmc.append(item)
        else:
            finder_other.append(item)

    (OUT_DIR / "ento_top1000_finder_pmc.json").write_text(json.dumps(finder_pmc, indent=2), encoding="utf-8")
    (OUT_DIR / "ento_top1000_finder_other.json").write_text(json.dumps(finder_other[:400], indent=2), encoding="utf-8")

    in_v3 = sum(1 for r in selected_top if r["already_v3_audited"])
    pmc_avail = sum(1 for r in selected_top if r.get("pmcid"))
    decades = Counter(
        "2006-2010" if x["publication_year"] <= 2010 else ("2011-2015" if x["publication_year"] <= 2015 else ("2016-2019" if x["publication_year"] <= 2019 else "2020-2026"))
        for x in selected_top
    )
    print(f"Saved Top-1,000 Entomology buffer: top={len(selected_top)} (biomed={biomed_n}, already_v3={in_v3}, has_pmcid={pmc_avail}), retracted={len(selected_ret)}")
    print(f"  Citation range of top-2400 buffer: {selected_top[-1]['cited_by_count']} to {selected_top[0]['cited_by_count']}")
    print(f"  Era distribution: {dict(sorted(decades.items()))}")
    print(f"  Already local valid PDFs (zero-cost reuse): {reused}")
    print(f"  Queued for FAST PMC download: {len(finder_pmc)} | Non-PMC backup queue: {len(finder_other[:400])}")


if __name__ == "__main__":
    main()
