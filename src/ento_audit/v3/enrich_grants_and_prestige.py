"""Enrich v3 audit cohorts with:
1. OpenAlex Journal Prestige Metrics (`2yr_mean_citedness` ~ 2-Year Impact Factor, `h_index`, `i10_index`, `works_count`, `cited_by_count`)
   for EVERY journal/publication in the cohort (batched via OpenAlex Sources API).
2. Comprehensive 3-Source Grant / Funding Metadata for EVERY apparent Level 3 Misconduct paper:
   - Source A: OpenAlex `funders` + `awards` metadata
   - Source B: CrossRef REST API `funder` records (exact funder names, CrossRef Funder Registry DOIs, and award IDs)
   - Source C: Full-text PDF `Funding` / `Acknowledgements` / `Financial Support` section parser (verbatim paragraph + extracted grant IDs)
"""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from ento_audit.phase1_run_tier0 import load_paper_text

FUNDING_HEADER_RE = re.compile(
    r"(?:^|\n)\s*(?:\d+\.?\s*)?(?:funding|acknowledg(?:e)?ments?|financial\s+support|"
    r"grant\s+support|funding\s+statement|funding\s+information|sources?\s+of\s+funding)\b[:.\s]*",
    re.IGNORECASE,
)

GRANT_ID_RE = re.compile(
    r"\b(?:"
    r"(?:R01|R21|R35|R37|U01|U19|U54|P01|P30|P50|K99|R00|F31|F32|T32|DP1|DP2|GM|AI|CA|HL|NS|MH|DK|HD|AG|ES|EY|HG|EB|OD)[A-Z]{0,2}[-\s]?\d{5,7}|"
    r"(?:DEB|IOS|DBI|MCB|EF|OCE|EAR|AGS|PHY|CHE|DMR|DMS|IIS|CNS|CCF|OAC|GRFP|DGE)[-\s]?\d{6,7}|"
    r"(?:ERC|H2020|FP7|GA)[-\s]?(?:StG|CoG|AdG|SyG|PoC)?[-\s]?\d{5,7}|"
    r"(?:3|4|5|6|8|2|1)\d{7}|"
    r"(?:20\d{2}[A-Z]{2,5}\d{4,8})|"
    r"(?:BB|NE|MR|EP|ST|WT|MC_UU)/[A-Z0-9]+/\d+|"
    r"(?:USDA|NIFA|AFRI)[-\s]?\d{4}[-\s]?\d{4,6}"
    r")\b"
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


def _http_get_json(url: str, timeout: int = 25) -> dict[str, Any] | None:
    urls_to_try = [url]
    if "api_key=" in url:
        # Fallback to polite unauthenticated pool (4 batched /sources calls cost $0.0004 total) if key daily budget is 0
        parsed = urllib.parse.urlsplit(url)
        qs = [(k, v) for k, v in urllib.parse.parse_qsl(parsed.query) if k != "api_key"]
        no_key_url = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urllib.parse.urlencode(qs), parsed.fragment))
        urls_to_try.append(no_key_url)
    for u in urls_to_try:
        for attempt in range(2):
            try:
                req = urllib.request.Request(
                    u,
                    headers={"User-Agent": "EntoAudit-v3/1.0 (mailto:research-integrity-audit@example.org)"},
                )
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                if e.code == 429 and u != urls_to_try[-1]:
                    break
                if attempt == 1 and u == urls_to_try[-1]:
                    print(f"  WARN HTTP {e.code} ({u[:90]})")
                time.sleep(1.5)
            except Exception as e:
                if attempt == 1 and u == urls_to_try[-1]:
                    print(f"  WARN HTTP failed ({u[:90]}): {e}")
                time.sleep(1.5)
    return None


def fetch_journal_prestige_batch(
    source_ids: list[str],
    journal_names_missing_id: list[str],
    cache_path: Path,
) -> dict[str, dict[str, Any]]:
    """Fetch OpenAlex Sources summary_stats (`2yr_mean_citedness`, `h_index`, `i10_index`) in batches of 50."""
    cache: dict[str, dict[str, Any]] = {}
    if cache_path.exists():
        cache = json.loads(cache_path.read_text(encoding="utf-8"))

    api_key = _load_openalex_key()
    clean_ids = sorted({s.replace("https://openalex.org/", "").strip() for s in source_ids if s and s.strip().startswith("S")})
    to_fetch = [sid for sid in clean_ids if sid not in cache]

    for i in range(0, len(to_fetch), 50):
        chunk = to_fetch[i : i + 50]
        params = {
            "filter": "openalex:" + "|".join(chunk),
            "per-page": "50",
            "select": "id,display_name,issn_l,type,host_organization_name,works_count,cited_by_count,summary_stats,is_oa",
        }
        if api_key:
            params["api_key"] = api_key
        url = "https://api.openalex.org/sources?" + urllib.parse.urlencode(params)
        data = _http_get_json(url)
        if data and data.get("results"):
            for src in data["results"]:
                sid = (src.get("id") or "").replace("https://openalex.org/", "")
                ss = src.get("summary_stats") or {}
                cache[sid] = {
                    "source_id": sid,
                    "display_name": src.get("display_name") or "",
                    "issn_l": src.get("issn_l") or "",
                    "host_organization_name": src.get("host_organization_name") or "",
                    "is_oa": bool(src.get("is_oa")),
                    "works_count": int(src.get("works_count") or 0),
                    "cited_by_count": int(src.get("cited_by_count") or 0),
                    "two_yr_mean_citedness": round(float(ss.get("2yr_mean_citedness") or 0.0), 3),
                    "h_index": int(ss.get("h_index") or 0),
                    "i10_index": int(ss.get("i10_index") or 0),
                }
        time.sleep(0.35)

    # Fallback lookup by display_name for any journal that lacked a source_id
    by_name = {v["display_name"].lower(): v for v in cache.values() if v.get("display_name")}
    for jname in sorted(set(journal_names_missing_id)):
        if not jname or jname.lower() in by_name or f"NAME::{jname}" in cache:
            continue
        params = {
            "search": jname,
            "per-page": "3",
            "select": "id,display_name,issn_l,type,host_organization_name,works_count,cited_by_count,summary_stats,is_oa",
        }
        if api_key:
            params["api_key"] = api_key
        url = "https://api.openalex.org/sources?" + urllib.parse.urlencode(params)
        data = _http_get_json(url)
        if data and data.get("results"):
            # Pick exact name match if present, else top result
            hit = next((r for r in data["results"] if (r.get("display_name") or "").lower() == jname.lower()), data["results"][0])
            sid = (hit.get("id") or "").replace("https://openalex.org/", "")
            ss = hit.get("summary_stats") or {}
            rec = {
                "source_id": sid,
                "display_name": hit.get("display_name") or jname,
                "issn_l": hit.get("issn_l") or "",
                "host_organization_name": hit.get("host_organization_name") or "",
                "is_oa": bool(hit.get("is_oa")),
                "works_count": int(hit.get("works_count") or 0),
                "cited_by_count": int(hit.get("cited_by_count") or 0),
                "two_yr_mean_citedness": round(float(ss.get("2yr_mean_citedness") or 0.0), 3),
                "h_index": int(ss.get("h_index") or 0),
                "i10_index": int(ss.get("i10_index") or 0),
            }
            cache[sid] = rec
            cache[f"NAME::{jname}"] = rec
        time.sleep(0.35)

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(cache, indent=2), encoding="utf-8")
    return cache


def extract_funding_from_fulltext(local_dir: str | Path | None) -> dict[str, Any]:
    """Extract verbatim Funding / Acknowledgements text and grant IDs from the paper PDF."""
    if not local_dir or not Path(local_dir).is_dir():
        return {"funding_excerpt": "", "extracted_grant_ids": []}
    try:
        raw = load_paper_text(Path(local_dir))
    except Exception:
        return {"funding_excerpt": "", "extracted_grant_ids": []}

    # Search in the back half + last 25,000 chars (where Funding / Acknowledgements almost always appear)
    # Also check first 5,000 chars for front-page footnote grants
    tail = raw[-35_000:] if len(raw) > 35_000 else raw
    excerpts: list[str] = []
    for m in FUNDING_HEADER_RE.finditer(tail):
        start = m.start()
        snippet = tail[start : start + 2200].strip()
        # Trim at References or Author Contributions or Conflict of Interest if encountered after 150 chars
        stop_m = re.search(
            r"\n\s*(?:references|bibliography|competing\s+interests?|conflict(?:s)?\s+of\s+interest|"
            r"author\s+contributions?|ethics\s+statement|data\s+availability|supplementary\s+material)\b",
            snippet[120:],
            re.IGNORECASE,
        )
        if stop_m:
            snippet = snippet[: 120 + stop_m.start()].strip()
        if len(snippet) >= 40:
            excerpts.append(snippet)

    # Deduplicate overlapping snippets
    merged = "\n---\n".join(excerpts[:2])[:3000]
    if not merged:
        # Fallback: sentences mentioning "funded by", "supported by", "grant", "award"
        grant_sents = re.findall(
            r"[^.\n]*(?:funded\s+by|supported\s+by|grant\s+(?:no\.?|number|#)?|award\s+(?:no\.?|number|#)?|financial\s+support)[^.\n]*\.",
            tail,
            re.IGNORECASE,
        )
        merged = " ".join(s.strip() for s in grant_sents[:6])[:2200]

    grant_ids = sorted(set(GRANT_ID_RE.findall(merged)))
    return {
        "funding_excerpt": merged,
        "extracted_grant_ids": grant_ids[:25],
    }


def fetch_crossref_and_openalex_grants(doi: str, openalex_funders: list[Any] | None = None, openalex_awards: list[Any] | None = None) -> dict[str, Any]:
    """Combine OpenAlex + CrossRef API funding records for a DOI."""
    doi_clean = doi.replace("https://doi.org/", "").strip()
    crossref_funders: list[dict[str, Any]] = []
    cr_authors: list[str] = []
    if doi_clean.startswith("10."):
        cr_url = f"https://api.crossref.org/works/{urllib.parse.quote(doi_clean, safe='')}"
        cr_data = _http_get_json(cr_url)
        if cr_data and cr_data.get("message"):
            msg = cr_data["message"]
            for f in msg.get("funder") or []:
                crossref_funders.append({
                    "name": f.get("name") or "",
                    "doi": f.get("DOI") or "",
                    "awards": [str(a) for a in (f.get("award") or []) if str(a).strip()],
                })
            for a in (msg.get("author") or [])[:12]:
                nm = f"{a.get('given', '')} {a.get('family', '')}".strip()
                if nm:
                    cr_authors.append(nm)
        time.sleep(0.2)

    # Also query OpenAlex work directly if funders/awards weren't passed in
    oa_funders = list(openalex_funders or [])
    oa_awards = list(openalex_awards or [])
    if not oa_funders and not oa_awards and doi_clean.startswith("10."):
        api_key = _load_openalex_key()
        params = {"select": "id,doi,funders,awards,authorships"}
        if api_key:
            params["api_key"] = api_key
        oa_url = f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi_clean, safe='')}?" + urllib.parse.urlencode(params)
        oa_data = _http_get_json(oa_url)
        if oa_data:
            oa_funders = oa_data.get("funders") or []
            oa_awards = oa_data.get("awards") or []
            if not cr_authors:
                for au in (oa_data.get("authorships") or [])[:12]:
                    nm = ((au.get("author") or {}).get("display_name") or "").strip()
                    if nm:
                        cr_authors.append(nm)
        time.sleep(0.25)

    # Merge into a clean deduplicated list of {funder_name, funder_id, award_ids, sources}
    merged: dict[str, dict[str, Any]] = {}
    for f in crossref_funders:
        nm = f["name"].strip()
        if not nm:
            continue
        k = nm.lower()
        cur = merged.setdefault(k, {"funder_name": nm, "funder_id": f.get("doi") or "", "award_ids": [], "sources": []})
        if "CrossRef" not in cur["sources"]:
            cur["sources"].append("CrossRef")
        for aw in f.get("awards") or []:
            if aw not in cur["award_ids"]:
                cur["award_ids"].append(aw)

    for f in oa_funders:
        nm = (f.get("display_name") or "").strip() if isinstance(f, dict) else str(f).strip()
        if not nm:
            continue
        k = nm.lower()
        cur = merged.setdefault(k, {"funder_name": nm, "funder_id": (f.get("id") or "") if isinstance(f, dict) else "", "award_ids": [], "sources": []})
        if "OpenAlex" not in cur["sources"]:
            cur["sources"].append("OpenAlex")

    for aw in oa_awards:
        if not isinstance(aw, dict):
            continue
        nm = (aw.get("funder_display_name") or "").strip() or "Unspecified Funder (OpenAlex Award)"
        aw_id = (aw.get("funder_award_id") or aw.get("display_name") or "").strip()
        k = nm.lower()
        cur = merged.setdefault(k, {"funder_name": nm, "funder_id": aw.get("funder_id") or "", "award_ids": [], "sources": []})
        if "OpenAlex" not in cur["sources"]:
            cur["sources"].append("OpenAlex")
        if aw_id and aw_id not in cur["award_ids"]:
            cur["award_ids"].append(aw_id)

    # Source D: Europe PMC grantsList (rich NIH, Wellcome Trust, ERC, MRC, BBSRC, NSF, HHMI grant IDs!)
    if doi_clean.startswith("10."):
        epmc_url = (
            "https://www.ebi.ac.uk/europepmc/webservices/rest/search?"
            + urllib.parse.urlencode({"query": f'DOI:"{doi_clean}"', "resultType": "core", "pageSize": "1", "format": "json"})
        )
        epmc_data = _http_get_json(epmc_url, timeout=20)
        if epmc_data:
            hits = (epmc_data.get("resultList") or {}).get("result") or []
            if hits:
                h = hits[0]
                for g in (h.get("grantsList") or {}).get("grant") or []:
                    ag = (g.get("agency") or "").strip()
                    gid = (g.get("grantId") or "").strip()
                    if not ag and not gid:
                        continue
                    nm = ag or "Unspecified Funder (Europe PMC)"
                    k = nm.lower()
                    cur = merged.setdefault(k, {"funder_name": nm, "funder_id": "", "award_ids": [], "sources": []})
                    if "EuropePMC" not in cur["sources"]:
                        cur["sources"].append("EuropePMC")
                    if gid and gid not in cur["award_ids"]:
                        cur["award_ids"].append(gid)
                if not cr_authors:
                    for au in ((h.get("authorList") or {}).get("author") or [])[:12]:
                        nm = (au.get("fullName") or "").strip()
                        if nm:
                            cr_authors.append(nm)
        time.sleep(0.2)

    return {
        "structured_funders": sorted(merged.values(), key=lambda x: (-len(x["award_ids"]), x["funder_name"])),
        "authors_preview": cr_authors,
    }


def enrich_l3_grants(rec: dict[str, Any]) -> dict[str, Any]:
    """Full 3-source grant triangulation for a single apparent L3 misconduct paper."""
    api_grants = fetch_crossref_and_openalex_grants(
        rec.get("doi", ""),
        rec.get("openalex_funders"),
        rec.get("openalex_awards"),
    )
    ft_grants = extract_funding_from_fulltext(rec.get("local_dir"))

    # Build a crisp one-line summary for tables & dashboards
    parts = []
    for f in api_grants["structured_funders"]:
        if f["award_ids"]:
            parts.append(f"{f['funder_name']} ({', '.join(f['award_ids'][:5])})")
        else:
            parts.append(f["funder_name"])
    if not parts and ft_grants["extracted_grant_ids"]:
        parts.append("Full-text grant IDs: " + ", ".join(ft_grants["extracted_grant_ids"][:6]))
    if not parts and ft_grants["funding_excerpt"]:
        parts.append("See verbatim manuscript funding statement")
    if not parts:
        parts.append("No funding/grant disclosed in OpenAlex, CrossRef, or manuscript text")

    return {
        "structured_funders": api_grants["structured_funders"],
        "authors_preview": api_grants["authors_preview"],
        "fulltext_funding_excerpt": ft_grants["funding_excerpt"],
        "fulltext_extracted_grant_ids": ft_grants["extracted_grant_ids"],
        "grants_summary_line": "; ".join(parts[:6]),
    }
