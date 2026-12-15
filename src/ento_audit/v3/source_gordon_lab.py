"""Source Deborah M. Gordon (Stanford, A5080218242) + her post-2010 Stanford graduate students' papers
+ matched peer behavioral-ecology / social-insect controls (2010-2026, open access) for triple-blind v3 audit.
"""

from __future__ import annotations

import json
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

OPENALEX_CLI = "/Users/tuckerchambers/.gemini/config/plugins/scientific-literature/skills/literature_search_openalex/scripts/openalex_cli.py"
GORDON_ID = "A5080218242"
STANFORD_ID = "I97018004"
OUT_DIR = Path("data/v3/gordon_lab/sourcing")
SELECT = "id,doi,title,publication_year,cited_by_count,fwci,type,open_access,primary_location,authorships,is_retracted"

REVIEW_KW = ["review", "commentary", "editorial", "perspective", "corrigendum", "erratum", "book review", "preface", "foreword", "opinion", "reply to", "response to"]


def oa_query(flt: str, per_page: int = 100, sort: str = "cited_by_count:desc", out_file: Path | None = None) -> list[dict[str, Any]]:
    if out_file and out_file.exists() and out_file.stat().st_size > 200:
        return json.loads(out_file.read_text(encoding="utf-8")).get("results", [])
    cmd = ["uv", "run", OPENALEX_CLI, "filter", "works", "--filter", flt, "--sort", sort, "--per-page", str(per_page), "--select", SELECT]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"WARN OpenAlex query failed: {res.stderr[:240]}")
        return []
    data = json.loads(res.stdout)
    if out_file:
        out_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data.get("results", [])


def pack_work(w: dict[str, Any], group: str, student_name: str = "") -> dict[str, Any] | None:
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
        "student_focus": student_name,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. All Deborah M. Gordon articles 2010-2026
    gordon_raw = oa_query(
        f"authorships.author.id:{GORDON_ID},publication_year:2010-2026,type:article",
        per_page=100,
        out_file=OUT_DIR / "oa_gordon_2010_2026.json",
    )

    seen_dois: set[str] = set()
    gordon_papers: list[dict[str, Any]] = []
    # Identify Stanford graduate students / postdocs: first authors with Stanford affiliation on Gordon's 2010-2026 papers
    stanford_trainees: dict[str, tuple[str, int]] = {}  # author_id -> (name, count)

    for w in gordon_raw:
        auths = w.get("authorships") or []
        for idx, a in enumerate(auths):
            aid = ((a.get("author") or {}).get("id") or "").replace("https://openalex.org/", "")
            aname = ((a.get("author") or {}).get("display_name") or "")
            inst_ids = [((ins.get("id") or "").replace("https://openalex.org/", "")) for ins in (a.get("institutions") or [])]
            if aid and aid != GORDON_ID and STANFORD_ID in inst_ids and idx <= 1:
                prev_n = stanford_trainees.get(aid, (aname, 0))[1]
                stanford_trainees[aid] = (aname, prev_n + 1)

        rec = pack_work(w, "gordon_coauthored")
        if rec and rec["doi"] not in seen_dois:
            seen_dois.add(rec["doi"])
            gordon_papers.append(rec)

    top_trainees = sorted(stanford_trainees.items(), key=lambda kv: -kv[1][1])[:12]
    print(f"Deborah M. Gordon OA empirical candidates (2010-2026): {len(gordon_papers)} (from {len(gordon_raw)} total articles)")
    print("Top Stanford first-author trainees identified:", [(v[0], v[1]) for _, v in top_trainees])

    # 2. Additional independent OA empirical papers by her top Stanford trainees (since 2010, without Gordon as co-author)
    trainee_ids = "|".join(k for k, _ in top_trainees[:10])
    trainee_papers: list[dict[str, Any]] = []
    if trainee_ids:
        t_raw = oa_query(
            f"authorships.author.id:{trainee_ids},publication_year:2010-2026,type:article,is_oa:true,primary_topic.subfield.id:subfields/1109",
            per_page=100,
            out_file=OUT_DIR / "oa_gordon_trainees_2010_2026.json",
        )
        for w in t_raw:
            aids = {((a.get("author") or {}).get("id") or "").replace("https://openalex.org/", "") for a in (w.get("authorships") or [])}
            if GORDON_ID in aids:
                continue
            matched_names = [stanford_trainees[aid][0] for aid in aids if aid in stanford_trainees]
            rec = pack_work(w, "gordon_student_independent", student_name=", ".join(matched_names[:2]))
            if rec and rec["doi"] not in seen_dois:
                seen_dois.add(rec["doi"])
                trainee_papers.append(rec)
    trainee_papers = trainee_papers[:25]
    print(f"Additional Stanford graduate-student independent OA entomology papers: {len(trainee_papers)}")

    # 3. Matched Peer Behavioral-Ecology / Ant-Foraging Controls (2010-2026, non-Gordon, OA)
    peer_raw = oa_query(
        "default.search:harvester ant foraging colony behavior,publication_year:2010-2026,type:article,is_oa:true,is_retracted:false",
        per_page=60,
        out_file=OUT_DIR / "oa_peer_ant_controls.json",
    )
    peer_papers: list[dict[str, Any]] = []
    for w in peer_raw:
        aids = {((a.get("author") or {}).get("id") or "").replace("https://openalex.org/", "") for a in (w.get("authorships") or [])}
        if GORDON_ID in aids or (aids & set(stanford_trainees.keys())):
            continue
        rec = pack_work(w, "matched_peer_control")
        if rec and rec["doi"] not in seen_dois:
            seen_dois.add(rec["doi"])
            peer_papers.append(rec)
    peer_papers = peer_papers[:25]
    print(f"Matched peer ant-behavior OA controls: {len(peer_papers)}")

    combined = gordon_papers + trainee_papers + peer_papers
    (OUT_DIR / "gordon_candidate_buffer.json").write_text(json.dumps(combined, indent=2), encoding="utf-8")

    finder_items = [
        {"doi": r["doi"], "name_by": "doi", "content_needed": ["fulltext_pdf", "supplements"], **({"openalex": r["openalex_id"]} if r.get("openalex_id") else {})}
        for r in combined
    ]
    (OUT_DIR / "gordon_paper_finder_input.json").write_text(json.dumps(finder_items, indent=2), encoding="utf-8")
    print(f"TOTAL buffered for paper-finder: {len(combined)} (Gordon={len(gordon_papers)}, Students={len(trainee_papers)}, MatchedPeers={len(peer_papers)})")


if __name__ == "__main__":
    main()
