"""Top-up both Top-1,000 Entomology and Top-1,000 Nature & Science cohorts with guaranteed PMC Open-Access Subset
(`OPEN_ACCESS:Y`) top-cited papers from Europe PMC REST API (free, no API key), then emit PMC-only
paper-finder manifests for ultra-fast (~98% hit rate) PMC S3 retrieval!
"""

from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from ento_audit.phase1_source import ENTO_ISSNS
from ento_audit.v2.source_wave import tag_domain
from ento_audit.v3.source_nature_science_top1000 import NON_EMPIRICAL_TITLE_RE

UA = "EntoAudit-v3/1.0 (mailto:research-integrity-audit@example.org)"

LOCAL_ROOTS = [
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


def _has_valid_pdf(doi: str) -> bool:
    slug = doi.replace("/", "_")
    for root in LOCAL_ROOTS:
        if not root.is_dir():
            continue
        p = root / slug
        if p.is_dir() and any(f.stat().st_size > 12_000 and f.read_bytes()[:5] == b"%PDF-" for f in p.glob("*.pdf")):
            return True
    return False


def query_epmc(q: str, max_results: int = 1200, page_size: int = 500) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    cursor = "*"
    while len(results) < max_results:
        params = {
            "query": q,
            "sort": "CITED desc",
            "pageSize": str(min(page_size, max_results - len(results))),
            "cursorMark": cursor,
            "resultType": "lite",
            "format": "json",
        }
        url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(params)
        data = None
        for att in range(3):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=45) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                break
            except Exception as e:
                print(f"  retry {att+1} epmc ({q[:45]}): {e}", flush=True)
                time.sleep(2.5 * (att + 1))
        if not data:
            break
        batch = (data.get("resultList") or {}).get("result") or []
        if not batch:
            break
        results.extend(batch)
        nxt = data.get("nextCursorMark")
        if not nxt or nxt == cursor:
            break
        cursor = nxt
        time.sleep(0.5)
    return results


def topup_nature_science() -> None:
    cdir = Path("data/v3/nature_science_top1000_2006/sourcing")
    buf_p = cdir / "ns_top1000_candidate_buffer.json"
    buf: list[dict[str, Any]] = json.loads(buf_p.read_text(encoding="utf-8"))
    by_doi = {r["doi"].lower().strip(): r for r in buf}

    # Fetch top-cited OPEN_ACCESS:Y Nature + Science articles (2006-2026)
    nat_hits = query_epmc('ISSN:0028-0836 AND OPEN_ACCESS:Y AND PUB_YEAR:[2006 TO 2026]', max_results=1400)
    sci_hits = query_epmc('ISSN:0036-8075 AND OPEN_ACCESS:Y AND PUB_YEAR:[2006 TO 2026]', max_results=700)
    print(f"EuropePMC OPEN_ACCESS:Y fetched: Nature={len(nat_hits)}, Science={len(sci_hits)}", flush=True)

    added = 0
    for r in nat_hits + sci_hits:
        doi = (r.get("doi") or "").lower().strip()
        pmcid = (r.get("pmcid") or "").strip()
        ttl = (r.get("title") or "").strip().rstrip(".")
        if not doi or not pmcid or len(ttl) < 20:
            continue
        is_meta = bool(re.search(r"\bmeta-?analys(?:is|es)\b", ttl, re.IGNORECASE))
        if NON_EMPIRICAL_TITLE_RE.search(ttl) and not is_meta:
            continue
        jrn = "Nature" if (r.get("journalIssn") or "").startswith("0028") or "nature" in (r.get("journalTitle") or "").lower() else "Science"
        yr = int(r.get("pubYear") or 0)
        if yr < 2006 or yr > 2026:
            continue
        cit = int(r.get("citedByCount") or 0)
        if doi in by_doi:
            if not by_doi[doi].get("pmcid"):
                by_doi[doi]["pmcid"] = pmcid
            by_doi[doi]["epmc_open_access"] = True
        else:
            rec = {
                "doi": doi,
                "openalex_id": None,
                "pmcid": pmcid,
                "oa_pdf_url": None,
                "title": ttl,
                "journal": jrn,
                "source_id": "S137773608" if jrn == "Nature" else "S3880285",
                "publication_year": yr,
                "cited_by_count": cit,
                "fwci": 0.0,
                "domain_tag": "Life & Multidisciplinary Sciences",
                "broad_domain": "Life Sciences",
                "cohort": "nature_science_top1000",
                "pre_type": "quantitative_meta_analysis" if is_meta else "original_empirical",
                "epmc_open_access": True,
            }
            by_doi[doi] = rec
            buf.append(rec)
            added += 1

    # Re-sort non-retracted by cited_by_count desc
    main_rows = sorted([x for x in buf if x.get("cohort") != "retracted_control"], key=lambda x: -int(x.get("cited_by_count") or 0))
    ret_rows = [x for x in buf if x.get("cohort") == "retracted_control"]
    buf_p.write_text(json.dumps(main_rows + ret_rows, indent=2), encoding="utf-8")

    # Emit guaranteed PMC-OA-only queue (top 900 missing OPEN_ACCESS:Y papers!)
    q_pmc = []
    for r in main_rows:
        if r.get("epmc_open_access") and r.get("pmcid") and not _has_valid_pdf(r["doi"]):
            q_pmc.append({"doi": r["doi"], "pmcid": r["pmcid"], "name_by": "doi", "content_needed": ["fulltext_pdf", "supplements"]})
            if len(q_pmc) >= 950:
                break
    (cdir / "ns_topup_epmc_oa.json").write_text(json.dumps(q_pmc, indent=2), encoding="utf-8")
    print(f"Nature/Science buffer updated: +{added} new OA rows (total main={len(main_rows)}), PMC-OA topup queue={len(q_pmc)}", flush=True)


def topup_entomology() -> None:
    cdir = Path("data/v3/ento_top1000_2006/sourcing")
    buf_p = cdir / "ento_top1000_candidate_buffer.json"
    buf: list[dict[str, Any]] = json.loads(buf_p.read_text(encoding="utf-8"))
    by_doi = {r["doi"].lower().strip(): r for r in buf}

    # Query EuropePMC OPEN_ACCESS:Y across dedicated entomology journals + insect-science OA journals
    issn_q = " OR ".join(f'ISSN:{x}' for x in ENTO_ISSNS)
    hits1 = query_epmc(f"({issn_q}) AND OPEN_ACCESS:Y AND PUB_YEAR:[2006 TO 2026]", max_results=700)
    hits2 = query_epmc(
        '(TITLE:"insect" OR TITLE:"insects" OR TITLE:"beetle" OR TITLE:"butterfly" OR TITLE:"honeybee" OR TITLE:"honey bee" OR TITLE:"bumblebee" OR TITLE:"ant " OR TITLE:"ants" OR TITLE:"locust" OR TITLE:"aphid" OR TITLE:"wasp" OR TITLE:"termite" OR TITLE:"moth" OR TITLE:"silkworm" OR TITLE:"mosquito" OR TITLE:"drosophila") AND OPEN_ACCESS:Y AND PUB_YEAR:[2006 TO 2026]',
        max_results=500,
    )
    print(f"EuropePMC Entomology OPEN_ACCESS:Y fetched: dedicated_journals={len(hits1)}, insect_titles={len(hits2)}", flush=True)

    added = 0
    for r in hits1 + hits2:
        doi = (r.get("doi") or "").lower().strip()
        pmcid = (r.get("pmcid") or "").strip()
        ttl = (r.get("title") or "").strip().rstrip(".")
        if not doi or not pmcid or len(ttl) < 20:
            continue
        if NON_EMPIRICAL_TITLE_RE.search(ttl):
            continue
        yr = int(r.get("pubYear") or 0)
        if yr < 2006 or yr > 2026:
            continue
        jrn = (r.get("journalTitle") or "").strip()
        cit = int(r.get("citedByCount") or 0)
        if doi in by_doi:
            if not by_doi[doi].get("pmcid"):
                by_doi[doi]["pmcid"] = pmcid
            by_doi[doi]["epmc_open_access"] = True
        else:
            rec = {
                "doi": doi,
                "openalex_id": None,
                "pmcid": pmcid,
                "title": ttl,
                "journal": jrn,
                "source_id": None,
                "publication_year": yr,
                "cited_by_count": cit,
                "fwci": 0.0,
                "domain_tag": tag_domain(ttl, jrn),
                "cohort": "ento_top1000_since2006",
                "pre_type": "original_empirical",
                "already_v3_audited": False,
                "epmc_open_access": True,
            }
            by_doi[doi] = rec
            buf.append(rec)
            added += 1

    main_rows = sorted([x for x in buf if x.get("cohort") != "retracted_control"], key=lambda x: -int(x.get("cited_by_count") or 0))
    ret_rows = [x for x in buf if x.get("cohort") == "retracted_control"]
    buf_p.write_text(json.dumps(main_rows + ret_rows, indent=2), encoding="utf-8")

    # Emit guaranteed PMC-OA-only queue (top 350 missing OPEN_ACCESS:Y entomology papers!)
    q_pmc = []
    for r in main_rows:
        if r.get("epmc_open_access") and r.get("pmcid") and not _has_valid_pdf(r["doi"]):
            if r.get("domain_tag") == "biomed_human_disease":
                continue
            q_pmc.append({"doi": r["doi"], "pmcid": r["pmcid"], "name_by": "doi", "content_needed": ["fulltext_pdf", "supplements"]})
            if len(q_pmc) >= 350:
                break
    (cdir / "ento_topup_epmc_oa.json").write_text(json.dumps(q_pmc, indent=2), encoding="utf-8")
    print(f"Entomology buffer updated: +{added} new OA rows (total main={len(main_rows)}), PMC-OA topup queue={len(q_pmc)}", flush=True)


if __name__ == "__main__":
    topup_entomology()
    topup_nature_science()
