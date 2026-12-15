"""Source Top 1,000 Empirical & Quantitative Meta-Analysis Papers from Nature and Science Since 2006 (2006-2026).

- Queries OpenAlex strictly for flagship Nature (S137773608) and Science (S3880285) open-access articles (2006-2026)
  sorted strictly by cited_by_count:desc.
- Excludes non-empirical News, Editorials, Reviews, Perspectives, Comments, Book Reviews, Corrigenda, and Errata
  while keeping original research Articles, Reports, and Nature empirical Letters + quantitative meta-analyses.
- Captures primary_topic domain/field, source_id (for journal prestige), pmcid, and OpenAlex funders/awards.
- Pulls 24 retracted Nature/Science controls (2006-2026) from Retraction Watch.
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

OUT_DIR = Path("data/v3/nature_science_top1000_2006/sourcing")
SELECT_FIELDS = (
    "id,doi,ids,title,publication_year,cited_by_count,fwci,type,"
    "open_access,primary_location,primary_topic,is_retracted,referenced_works_count,funders,awards"
)

# Strictly flagship Nature & Science (not Nature Communications, Science Advances, etc.)
NS_SOURCE_IDS = {"S137773608", "S3880285"}
NS_ISSN_FLT = "0028-0836|1476-4687|0036-8075|1095-9203"

NON_EMPIRICAL_TITLE_RE = re.compile(
    r"(?:\b(?:a\s+review|review\s+of|mini-?review|systematic\s+review|scoping\s+review|"
    r"perspective|commentary|editorial|corrigendum|erratum|author\s+correction|publisher\s+correction|"
    r"retraction\s+note|news\s*(?:&|and)\s*views|news\s+feature|book\s+review|obituary|books\s+et\s+al|"
    r"policy\s+forum|technical\s+comment|response\s+to\s+comment|comment\s+on\s+['\"“]|"
    r"matters\s+arising|reply\s+to:|in\s+brief|world\s+view|career\s+feature|q\s*&\s*a)\b|"
    r"^\s*(?:correction|retraction|editorial|comment|perspectives?|news|letters?)\s*:)",
    re.IGNORECASE,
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
        Path("data/v3/nature_science_top1000_2006/papers"),
        Path("data/v3/ento_top1000_2006/papers"),
        Path("data/v3/top500_2006/papers"),
        Path("data/v2/wave1/papers"),
        Path("data/v2/wave2/papers"),
        Path("data/v2/wave3/papers"),
        Path("data/v2/wave4/papers"),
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

    # Fetch top 2,600 OA Nature + Science articles (2006-2026) sorted strictly by cited_by_count:desc
    # Plus separate PMC-indexed queries to ensure deep OA fulltext retrievability!
    queries = [
        ("ns_all_oa", f"primary_location.source.issn:{NS_ISSN_FLT},is_oa:true,type:article,is_retracted:false,publication_year:2006-2026", tuple(range(1, 13))),
        ("ns_pmc_oa", f"primary_location.source.issn:{NS_ISSN_FLT},has_pmcid:true,type:article,is_retracted:false,publication_year:2006-2026", tuple(range(1, 10))),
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
                src = (w.get("primary_location") or {}).get("source") or {}
                src_id = (src.get("id") or "").replace("https://openalex.org/", "")
                venue = (src.get("display_name") or "").strip()
                # Strictly flagship Nature or Science!
                if src_id not in NS_SOURCE_IDS and venue not in {"Nature", "Science"}:
                    continue
                title = (w.get("title") or "").strip()
                if len(title) < 20:
                    continue
                is_meta = bool(re.search(r"\bmeta-?analys(?:is|es)\b", title, re.IGNORECASE))
                if NON_EMPIRICAL_TITLE_RE.search(title) and not is_meta:
                    continue
                # Require decent reference count (filters out 1-page News/Highlights/Editorial notes)
                ref_cnt = int(w.get("referenced_works_count") or 0)
                if ref_cnt < 10:
                    continue

                pt = w.get("primary_topic") or {}
                domain = (pt.get("domain") or {}).get("display_name") or "Multidisciplinary"
                field = (pt.get("field") or {}).get("display_name") or "General Science"
                pmcid = ((w.get("ids") or {}).get("pmcid") or "").replace("https://www.ncbi.nlm.nih.gov/pmc/articles/", "").strip("/")
                if pmcid and not pmcid.upper().startswith("PMC"):
                    pmcid = f"PMC{pmcid}"
                oa_pdf = (w.get("primary_location") or {}).get("pdf_url") or (w.get("open_access") or {}).get("oa_url") or ""
                cit = int(w.get("cited_by_count") or 0)

                prev = raw_top.get(doi)
                if not prev or cit > prev["cited_by_count"]:
                    raw_top[doi] = {
                        "doi": doi,
                        "openalex_id": (w.get("id") or "").replace("https://openalex.org/", ""),
                        "pmcid": pmcid or None,
                        "oa_pdf_url": oa_pdf or None,
                        "title": title,
                        "journal": venue,
                        "source_id": src_id or ("S137773608" if venue == "Nature" else "S3880285"),
                        "publication_year": yr,
                        "cited_by_count": cit,
                        "fwci": float(w.get("fwci") or 0.0),
                        "domain_tag": field,
                        "broad_domain": domain,
                        "cohort": "nature_science_top1000",
                        "pre_type": "quantitative_meta_analysis" if is_meta else "original_empirical",
                        "openalex_funders": w.get("funders") or [],
                        "openalex_awards": w.get("awards") or [],
                    }

    ranked = sorted(raw_top.values(), key=lambda x: (-x["cited_by_count"], -x["fwci"]))
    # Buffer top 2,000 candidates (so after Dual Gate removing remaining reviews/non-retrievables we cleanly lock exactly 1,000!)
    selected_top = ranked[:2000]

    # Pull 24 retracted Nature & Science controls from 2006-2026 via local Retraction Watch CSV
    rw_df = pd.read_csv("data/retraction_watch/retraction_watch.csv", low_memory=False)
    rw_df["doi_clean"] = rw_df["OriginalPaperDOI"].fillna("").astype(str).str.lower().str.strip()
    ret_cands: dict[str, dict[str, Any]] = {}
    for _, row in rw_df.iterrows():
        jrn = str(row.get("Journal", "")).strip()
        if jrn not in {"Nature", "Science"}:
            continue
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
        rsn = str(row.get("Reason", ""))[:220]
        if len(ttl) < 20:
            continue
        has_data_img = any(k in rsn.lower() for k in ["falsification", "fabrication", "duplication", "manipulation", "unreliable data", "unreliable image"])
        ret_cands[d] = {
            "doi": d,
            "openalex_id": None,
            "pmcid": None,
            "title": ttl,
            "journal": jrn,
            "source_id": "S137773608" if jrn == "Nature" else "S3880285",
            "publication_year": yr,
            "cited_by_count": 0,
            "fwci": 0.0,
            "domain_tag": "Retracted Control",
            "broad_domain": "Control",
            "cohort": "retracted_control",
            "rw_reason": rsn,
            "_prio": (1 if has_data_img else 0, yr),
        }
    selected_ret = sorted(ret_cands.values(), key=lambda x: x["_prio"], reverse=True)[:30]
    for r in selected_ret:
        r.pop("_prio", None)

    combined = selected_top + selected_ret
    (OUT_DIR / "ns_top1000_candidate_buffer.json").write_text(json.dumps(combined, indent=2), encoding="utf-8")

    # Separate FAST PMC-indexed queue vs direct/non-PMC queue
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
        if rec.get("pmcid") or rec.get("cohort") == "retracted_control" or (rec.get("oa_pdf_url") or "").startswith("https://www.nature.com/"):
            if rec.get("pmcid"):
                item["pmcid"] = rec["pmcid"]
            finder_pmc.append(item)
        else:
            finder_other.append(item)

    (OUT_DIR / "ns_top1000_finder_pmc.json").write_text(json.dumps(finder_pmc, indent=2), encoding="utf-8")
    (OUT_DIR / "ns_top1000_finder_other.json").write_text(json.dumps(finder_other[:400], indent=2), encoding="utf-8")

    by_j = Counter(x["journal"] for x in selected_top)
    by_dom = Counter(x["broad_domain"] for x in selected_top)
    pmc_n = sum(1 for x in selected_top if x.get("pmcid"))
    decades = Counter(
        "2006-2010" if x["publication_year"] <= 2010 else ("2011-2015" if x["publication_year"] <= 2015 else ("2016-2019" if x["publication_year"] <= 2019 else "2020-2026"))
        for x in selected_top
    )
    print(f"Saved Nature/Science Top-1,000 buffer: top={len(selected_top)} (has_pmcid={pmc_n}), retracted={len(selected_ret)}")
    print(f"  By journal: {dict(by_j)} | By broad domain: {dict(by_dom)}")
    print(f"  Citation range of top-2000 buffer: {selected_top[-1]['cited_by_count']} to {selected_top[0]['cited_by_count']}")
    print(f"  Era distribution: {dict(sorted(decades.items()))}")
    print(f"  Already local valid PDFs: {reused} | FAST PMC queue: {len(finder_pmc)} | Non-PMC backup: {len(finder_other[:400])}")


if __name__ == "__main__":
    main()
