"""Source Neil D. Tsutsui (UC Berkeley, A5029894710) + his UC Berkeley trainees (capped <=100 lab papers)
+ matched peer social-insect/evolutionary-ecology controls for triple-blind v3 audit.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

OPENALEX_CLI = "/Users/tuckerchambers/.gemini/config/plugins/scientific-literature/skills/literature_search_openalex/scripts/openalex_cli.py"
TSUTSUI_ID = "A5029894710"
BERKELEY_ID = "I95457486"
OUT_DIR = Path("data/v3/tsutsui_lab/sourcing")
SELECT = "id,doi,title,publication_year,cited_by_count,fwci,type,open_access,primary_location,authorships,is_retracted"

REVIEW_KW = ["review", "commentary", "editorial", "perspective", "corrigendum", "erratum", "book review", "preface", "foreword", "opinion", "reply to", "response to", "errata"]


def oa_query(flt: str, per_page: int = 100, page: int = 1, sort: str = "cited_by_count:desc", out_file: Path | None = None) -> list[dict[str, Any]]:
    if out_file and out_file.exists() and out_file.stat().st_size > 200:
        return json.loads(out_file.read_text(encoding="utf-8")).get("results", [])
    cmd = ["uv", "run", OPENALEX_CLI, "filter", "works", "--filter", flt, "--sort", sort, "--per-page", str(per_page), "--page", str(page), "--select", SELECT]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"WARN OpenAlex query failed: {res.stderr[:240]}")
        return []
    data = json.loads(res.stdout)
    if out_file:
        out_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data.get("results", [])


def pack_work(w: dict[str, Any], group: str, trainee_name: str = "") -> dict[str, Any] | None:
    doi = (w.get("doi") or "").replace("https://doi.org/", "").lower().strip()
    title = (w.get("title") or "").strip()
    if not doi or not title or len(title) < 18 or w.get("is_retracted"):
        return None
    if not (w.get("open_access") or {}).get("is_oa"):
        return None
    tl = title.lower()
    if any(k in tl for k in REVIEW_KW) and "meta-analysis" not in tl:
        return None
    venue = (((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "")
    authors = [((a.get("author") or {}).get("display_name") or "") for a in (w.get("authorships") or [])]
    return {
        "doi": doi,
        "openalex_id": (w.get("id") or "").replace("https://openalex.org/", ""),
        "title": title,
        "journal": venue,
        "publication_year": int(w.get("publication_year") or 0),
        "cited_by_count": int(w.get("cited_by_count") or 0),
        "fwci": float(w.get("fwci") or 0.0),
        "authors": authors[:8],
        "cohort": group,
        "student_focus": trainee_name,
    }


def _has_local_pdf(doi: str) -> bool:
    slug = doi.replace("/", "_").lower()
    for base in [
        Path("data/papers"), Path("data/phase1/papers"),
        Path("data/v2/wave1/papers"), Path("data/v2/wave2/papers"),
        Path("data/v2/wave3/papers"), Path("data/v2/wave4/papers"),
        Path("data/v3/gordon_lab/papers"), Path("data/v3/tsutsui_lab/papers"),
    ]:
        if not base.is_dir():
            continue
        p = base / doi.replace("/", "_")
        if p.is_dir() and any(f.stat().st_size > 12_000 and f.read_bytes()[:5] == b"%PDF-" for f in p.glob("*.pdf")):
            return True
    return False


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. All Neil D. Tsutsui articles (pages 1-2 covers all 109 works!)
    tsutsui_raw = (
        oa_query(f"authorships.author.id:{TSUTSUI_ID},type:article", per_page=100, page=1, out_file=OUT_DIR / "oa_tsutsui_p1.json")
        + oa_query(f"authorships.author.id:{TSUTSUI_ID},type:article", per_page=100, page=2, out_file=OUT_DIR / "oa_tsutsui_p2.json")
    )

    seen_dois: set[str] = set()
    tsutsui_papers: list[dict[str, Any]] = []
    berkeley_trainees: dict[str, tuple[str, int]] = {}

    for w in tsutsui_raw:
        auths = w.get("authorships") or []
        for idx, a in enumerate(auths):
            aid = ((a.get("author") or {}).get("id") or "").replace("https://openalex.org/", "")
            aname = ((a.get("author") or {}).get("display_name") or "")
            inst_ids = [((ins.get("id") or "").replace("https://openalex.org/", "")) for ins in (a.get("institutions") or [])]
            if aid and aid != TSUTSUI_ID and BERKELEY_ID in inst_ids and idx <= 1:
                prev_n = berkeley_trainees.get(aid, (aname, 0))[1]
                berkeley_trainees[aid] = (aname, prev_n + 1)

        rec = pack_work(w, "tsutsui_coauthored")
        if rec and rec["doi"] not in seen_dois:
            seen_dois.add(rec["doi"])
            tsutsui_papers.append(rec)

    top_trainees = sorted(berkeley_trainees.items(), key=lambda kv: -kv[1][1])[:12]
    print(f"Neil D. Tsutsui OA empirical candidates: {len(tsutsui_papers)} (from {len(tsutsui_raw)} total articles)")
    print("Top UC Berkeley first-author trainees identified:", [(v[0], v[1]) for _, v in top_trainees])

    # 2. Additional independent OA empirical entomology papers by his top UC Berkeley trainees (capped so total lab <= 100)
    trainee_cap = max(0, 100 - len(tsutsui_papers))
    trainee_ids = "|".join(k for k, _ in top_trainees[:10])
    trainee_papers: list[dict[str, Any]] = []
    if trainee_ids and trainee_cap > 0:
        t_raw = oa_query(
            f"authorships.author.id:{trainee_ids},publication_year:2006-2026,type:article,is_oa:true,primary_topic.subfield.id:subfields/1109",
            per_page=100,
            page=1,
            out_file=OUT_DIR / "oa_tsutsui_trainees.json",
        )
        for w in t_raw:
            aids = {((a.get("author") or {}).get("id") or "").replace("https://openalex.org/", "") for a in (w.get("authorships") or [])}
            if TSUTSUI_ID in aids:
                continue
            matched = [berkeley_trainees[aid][0] for aid in aids if aid in berkeley_trainees]
            rec = pack_work(w, "tsutsui_trainee_independent", trainee_name=", ".join(matched[:2]))
            if rec and rec["doi"] not in seen_dois:
                seen_dois.add(rec["doi"])
                trainee_papers.append(rec)
    trainee_papers = trainee_papers[:trainee_cap]
    print(f"Additional UC Berkeley trainee independent OA entomology papers: {len(trainee_papers)} (lab subtotal={len(tsutsui_papers)+len(trainee_papers)} <= 100 cap)")

    # 3. Matched Peer Social-Insect / Invasion Genetics / Cuticular Hydrocarbon Controls (non-Tsutsui)
    peer_raw = oa_query(
        "default.search:argentine ant cuticular hydrocarbons invasive supercolony recognition,publication_year:2006-2026,type:article,is_oa:true,is_retracted:false",
        per_page=60,
        page=1,
        out_file=OUT_DIR / "oa_peer_social_insect_controls.json",
    )
    peer_papers: list[dict[str, Any]] = []
    for w in peer_raw:
        aids = {((a.get("author") or {}).get("id") or "").replace("https://openalex.org/", "") for a in (w.get("authorships") or [])}
        if TSUTSUI_ID in aids or (aids & set(berkeley_trainees.keys())):
            continue
        rec = pack_work(w, "matched_peer_control")
        if rec and rec["doi"] not in seen_dois:
            seen_dois.add(rec["doi"])
            peer_papers.append(rec)
    peer_papers = peer_papers[:25]
    print(f"Matched peer social-insect OA controls: {len(peer_papers)}")

    combined = tsutsui_papers + trainee_papers + peer_papers
    (OUT_DIR / "tsutsui_candidate_buffer.json").write_text(json.dumps(combined, indent=2), encoding="utf-8")

    finder_items = []
    reused = 0
    for r in combined:
        if _has_local_pdf(r["doi"]):
            reused += 1
            continue
        item: dict[str, Any] = {"doi": r["doi"], "name_by": "doi", "content_needed": ["fulltext_pdf", "supplements"]}
        if r.get("openalex_id"):
            item["openalex"] = r["openalex_id"]
        finder_items.append(item)

    (OUT_DIR / "tsutsui_paper_finder_input.json").write_text(json.dumps(finder_items, indent=2), encoding="utf-8")
    print(f"TOTAL Tsutsui buffer: {len(combined)} (Tsutsui={len(tsutsui_papers)}, Trainees={len(trainee_papers)}, Peers={len(peer_papers)}) | Reused local={reused} | Queued={len(finder_items)}")


if __name__ == "__main__":
    main()
