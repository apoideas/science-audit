"""Fast, polite, strictly legal Open-Access PDF fetcher using already-cached OpenAlex metadata + EuropePMC public PDF API.

Fetches ONLY openly accessible PDFs (verifying %PDF- header and >12 KB):
1. EuropePMC public PDF renderer for PMC-indexed articles & NIHMS author manuscripts
   (https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMCID&blobtype=pdf)
2. Direct OA pdf_url / oa_url from OpenAlex cached works JSON (Nature Gold OA, arXiv, PLOS, BMC, MDPI, Frontiers, etc.)
3. Unpaywall-style Nature OA PDF fallback (https://www.nature.com/articles/<suffix>.pdf for open-access 10.1038/ DOIs)
4. Also checks Retraction Watch retracted controls via EuropePMC DOI->PMCID lookup so we get real retracted PDFs.
"""

from __future__ import annotations

import argparse
import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

UA = "EntoAudit-v3/1.0 (Academic Scientific Integrity Research; mailto:research-integrity-audit@example.org)"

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


def _has_valid_pdf(doi: str, target_dir: Path) -> bool:
    slug = doi.replace("/", "_")
    for root in [target_dir] + LOCAL_ROOTS:
        if not root.is_dir():
            continue
        p = root / slug
        if p.is_dir() and any(f.stat().st_size > 12_000 and f.read_bytes()[:5] == b"%PDF-" for f in p.glob("*.pdf")):
            return True
    return False


def _extract_oa_urls_from_cache(sourcing_dir: Path) -> dict[str, dict[str, Any]]:
    """Scan all cached OpenAlex page JSONs to harvest every legal pdf_url, oa_url, pmcid, and arxiv id."""
    info: dict[str, dict[str, Any]] = {}
    for jf in sorted(sourcing_dir.glob("*.json")):
        if any(k in jf.name for k in ("buffer", "finder")):
            continue
        try:
            data = json.loads(jf.read_text(encoding="utf-8"))
        except Exception:
            continue
        for w in data.get("results") or []:
            doi = (w.get("doi") or "").replace("https://doi.org/", "").lower().strip()
            if not doi:
                continue
            urls: list[str] = []
            pl = w.get("primary_location") or {}
            oa = w.get("open_access") or {}
            for u in (pl.get("pdf_url"), oa.get("oa_url")):
                if u and isinstance(u, str) and u.startswith("http") and u not in urls:
                    urls.append(u)
            pmcid = ((w.get("ids") or {}).get("pmcid") or "").replace("https://www.ncbi.nlm.nih.gov/pmc/articles/", "").strip("/")
            if pmcid and not pmcid.upper().startswith("PMC"):
                pmcid = f"PMC{pmcid}"
            info[doi] = {"pmcid": pmcid or None, "urls": urls}
    return info


def _lookup_epmc_pmcid(doi: str) -> str | None:
    try:
        q = urllib.parse.quote(f'DOI:"{doi}"')
        url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&format=json&resultType=lite"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=15) as r:
            d = json.loads(r.read().decode("utf-8"))
        for hit in (d.get("resultList") or {}).get("result") or []:
            pmcid = hit.get("pmcid")
            if pmcid:
                return str(pmcid)
    except Exception:
        pass
    return None


def _try_download_pdf(url: str, dst: Path) -> bool:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf,*/*;q=0.8"})
        with urllib.request.urlopen(req, timeout=22) as resp:
            head = resp.read(16)
            if not head.startswith(b"%PDF-"):
                return False
            body = head + resp.read(45_000_000)
            if len(body) < 12_000:
                return False
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(body)
            return True
    except Exception:
        return False


def fetch_one(rec: dict[str, Any], extra: dict[str, Any], out_papers_dir: Path) -> tuple[str, str]:
    doi = rec["doi"].lower().strip()
    if _has_valid_pdf(doi, out_papers_dir):
        return doi, "already_local"

    pmcid = rec.get("pmcid") or extra.get("pmcid")
    urls: list[str] = []

    # 1. EuropePMC public PDF renderer (serves PMC OA + NIHMS author manuscripts!)
    if not pmcid and rec.get("cohort") == "retracted_control":
        pmcid = _lookup_epmc_pmcid(doi)
    if pmcid:
        urls.append(f"https://europepmc.org/backend/ptpmcrender.fcgi?accid={pmcid}&blobtype=pdf")

    # 2. Direct OA PDF URLs from OpenAlex metadata
    for u in extra.get("urls") or []:
        if u.lower().endswith(".pdf") or "/pdf" in u.lower() or "arxiv.org/pdf" in u.lower():
            urls.append(u)
        elif "arxiv.org/abs/" in u.lower():
            urls.append(u.replace("/abs/", "/pdf/") + ".pdf")
        elif "nature.com/articles/" in u.lower():
            urls.append(u.rstrip("/") + ".pdf")
        elif "pmc.ncbi.nlm.nih.gov/articles/PMC" in u or "ncbi.nlm.nih.gov/pmc/articles/PMC" in u:
            m_p = u.rstrip("/").split("/")[-1]
            if m_p.upper().startswith("PMC"):
                urls.append(f"https://europepmc.org/backend/ptpmcrender.fcgi?accid={m_p}&blobtype=pdf")

    # 3. Direct Nature/BMC/PLOS OA PDF patterns
    if doi.startswith("10.1038/"):
        suf = doi.split("/", 1)[1]
        u_nat = f"https://www.nature.com/articles/{suf}.pdf"
        if u_nat not in urls:
            urls.append(u_nat)
    elif doi.startswith("10.1371/journal."):
        u_plos = f"https://journals.plos.org/plosone/article/file?id={doi}&type=printable"
        if u_plos not in urls:
            urls.append(u_plos)

    dst = out_papers_dir / doi.replace("/", "_") / "main.pdf"
    seen = set()
    for u in urls:
        if u in seen:
            continue
        seen.add(u)
        if _try_download_pdf(u, dst):
            return doi, f"ok:{u[:40]}"
    return doi, "miss"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cohort-dir", required=True)
    ap.add_argument("--buffer-json", required=True)
    ap.add_argument("--max-new", type=int, default=900)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--direct-first", action="store_true", help="Prioritize direct non-PMC OA PDF URLs first")
    args = ap.parse_args()

    cdir = Path(args.cohort_dir)
    pdir = cdir / "papers"
    pdir.mkdir(parents=True, exist_ok=True)
    buf = json.loads((cdir / args.buffer_json).read_text(encoding="utf-8"))
    oa_map = _extract_oa_urls_from_cache(cdir / "sourcing")

    # Keep retracted controls + top missing papers up to max_new attempts
    todo_ret = [r for r in buf if r.get("cohort") == "retracted_control" and not _has_valid_pdf(r["doi"], pdir)]
    todo_main = [r for r in buf if r.get("cohort") != "retracted_control" and not _has_valid_pdf(r["doi"], pdir)]
    if args.direct_first:
        # Prioritize direct publisher OA PDF URLs (skip already-failed PMC-only papers)
        todo_main_sorted = sorted(
            [r for r in todo_main if oa_map.get(r["doi"], {}).get("urls") or r["doi"].startswith(("10.1038/", "10.1371/", "10.3390/", "10.3389/", "10.1186/"))],
            key=lambda r: (
                0 if any(u.lower().endswith(".pdf") or "/pdf" in u.lower() for u in (oa_map.get(r["doi"], {}).get("urls") or [])) else 1,
                -int(r.get("cited_by_count") or 0),
            ),
        )
    else:
        todo_main_sorted = sorted(
            todo_main,
            key=lambda r: (
                0 if (r.get("pmcid") or (oa_map.get(r["doi"], {}).get("pmcid"))) else (1 if oa_map.get(r["doi"], {}).get("urls") else 2),
                -int(r.get("cited_by_count") or 0),
            ),
        )
    queue = todo_ret + todo_main_sorted[: args.max_new]
    print(f"Fetching legal OA PDFs for {cdir.name}: retracted_todo={len(todo_ret)}, main_todo={len(todo_main_sorted[:args.max_new])} (already_local={len(buf)-len(todo_ret)-len(todo_main)})", flush=True)

    ok_n = miss_n = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(fetch_one, r, oa_map.get(r["doi"].lower().strip(), {}), pdir) for r in queue]
        for i, fut in enumerate(as_completed(futs), 1):
            _, st = fut.result()
            if st.startswith("ok:"):
                ok_n += 1
            elif st == "miss":
                miss_n += 1
            if i % 50 == 0 or i == len(queue):
                print(f"  Progress {i}/{len(queue)}: downloaded={ok_n}, miss={miss_n}", flush=True)
    print(f"DONE {cdir.name}: newly_downloaded={ok_n}, miss={miss_n}", flush=True)


if __name__ == "__main__":
    main()
