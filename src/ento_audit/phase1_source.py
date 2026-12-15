"""Phase 1 deterministic sourcing: OpenAlex CLI (subfield 1109 + curated entomology ISSNs, 2020-2026) + Retraction Watch."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any
import pandas as pd

OPENALEX_CLI = "/Users/tuckerchambers/.gemini/config/plugins/scientific-literature/skills/literature_search_openalex/scripts/openalex_cli.py"
OUT_DIR = Path("data/phase1/sourcing")
RW_CSV = Path("data/retraction_watch/retraction_watch.csv")

# Curated JCR Q1/Q2 Dedicated Entomology Journal ISSNs (electronic/print)
ENTO_ISSNS = [
    "1526-4998",  # Pest Management Science
    "1612-4766",  # Journal of Pest Science
    "0965-1748",  # Insect Biochemistry and Molecular Biology
    "0048-3575",  # Pesticide Biochemistry and Physiology
    "1365-3113",  # Systematic Entomology
    "0171-8177",  # Entomologia Generalis
    "1049-9644",  # Biological Control
    "1938-291X",  # Journal of Economic Entomology
    "1365-2311",  # Ecological Entomology
    "2075-4450",  # Insects
    "0022-1910",  # Journal of Insect Physiology
    "1365-2915",  # Medical and Veterinary Entomology
    "1744-7917",  # Insect Science
    "1756-3305",  # Parasites & Vectors
    "1297-9678",  # Apidologie
    "1752-4598",  # Insect Conservation and Diversity
]

SELECT_FIELDS = "id,doi,title,publication_year,cited_by_count,fwci,type,open_access,primary_location,primary_topic,is_retracted,referenced_works_count"

REVIEW_KW = [
    "a review", "review of", "mini-review", "minireview", "systematic review",
    "scoping review", "literature review", "narrative review", "comprehensive review",
    "overview of", "perspectives on", "guidance on", "safety of", "scientific opinion",
    "framework of definitions", "current state", "recent advances", "progress and prospects",
    "challenges and prospects", "state of the art", "roadmap", "paradigm for", "insights into biology",
    "comprehensive analysis on sustainable", "literature-based assessment", "update on",
]
META_KW = ["meta-analysis", "meta analysis", "quantitative synthesis", "global synthesis", "global analysis", "global atlas", "global phylogeny"]
EXCLUDED_VENUES = [
    "annual review", "current opinion", "efsa journal", "trends in", "food frontiers",
    "frontiers in agronomy", "frontiers in sustainable", "comprehensive reviews", "critical reviews",
    "biological reviews", "nature reviews",
]
INSECT_KW = [
    "insect", "insects", "bee", "bees", "bumble", "bombus", "apis", "honeybee", "honey bee",
    "butterfly", "butterflies", "lepidoptera", "moth", "moths", "ant ", "ants", "formicidae",
    "beetle", "beetles", "coleoptera", "mosquito", "mosquitoes", "aedes", "anopheles", "culex",
    "aphid", "aphids", "locust", "locusta", "grasshopper", "cricket", "acheta", "gryll",
    "armyworm", "spodoptera", "bollworm", "helicoverpa", "tuta absoluta", "plutella", "chilo",
    "wasp", "wasps", "hornet", "vespa", "hymenoptera", "termite", "termites", "pollinat",
    "arthropod", "diptera", "hemiptera", "orthoptera", "odonata", "dragonfly", "damselfly",
    "entomol", "pest", "larva", "larvae", "pupa", "pupal", "mealworm", "tenebrio",
    "soldier fly", "hermetia", "drosophila", "silkworm", "bombyx", "cicada", "thrips",
    "whitefly", "bemisia", "planthopper", "nilaparvata", "leafhopper", "weevil", "curculion",
    "bark beetle", "ips ", "dendroctonus", "varroa", "tsetse", "glossina", "sand fly", "triatom",
    "cockroach", "blattella", "mantis", "stick insect", "phasmid", "firefly", "ladybird", "coccinell",
    "parasitoid", "trichogramma", "braconid", "ichneumon", "herbivor", "caterpillar", "chitin", "frass",
]
BIOMED_KW = [
    "alzheimer", "parkinson", "huntington", "tauopathy", "tumor", "tumour", "carcinoma",
    "glioma", "leukemia", "cancer", "oncogene", "human disease", "clinical trial", "patients",
    "malaria", "dengue", "zika", "chikungunya", "yellow fever", "west nile", "leishmaniasis",
    "chagas", "trypanosomiasis", "filariasis", "sars-cov-2", "covid-19", "neurodegeneration",
    "aedes aegypti", "aedes albopictus", "anopheles", "plasmodium", "arbovirus", "vector-borne",
    "propolis and bee venom", "oxidative stress induced by gamma", "apoptosis", "hepatocellular",
]


def run_oa_filter(filter_expr: str, out_file: Path, per_page: int = 100, sort: str = "cited_by_count:desc") -> list[dict[str, Any]]:
    if out_file.exists() and out_file.stat().st_size > 200:
        return json.loads(out_file.read_text(encoding="utf-8")).get("results", [])
    cmd = [
        "uv", "run", OPENALEX_CLI, "filter", "works",
        "--filter", filter_expr,
        "--sort", sort,
        "--per-page", str(per_page),
        "--select", SELECT_FIELDS,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"WARN OpenAlex query failed for {out_file.name}: {res.stderr[:250]}")
        return []
    out_file.write_text(res.stdout, encoding="utf-8")
    return json.loads(res.stdout).get("results", [])


def is_clean_empirical_or_meta(w: dict[str, Any]) -> bool:
    doi = (w.get("doi") or "").replace("https://doi.org/", "").strip()
    title = (w.get("title") or "").strip()
    if not doi or not title or len(title) < 20:
        return False
    if w.get("is_retracted"):
        return False
    tl = title.lower()
    src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
    sl = src.lower()
    if any(v in sl for v in EXCLUDED_VENUES):
        return False
    # Guard against OpenAlex mis-dated legacy papers (e.g., 2002/2012 DOI stamped as 2020/2026)
    m_yr = re.search(r"/(?:19\d\d|200\d|201[0-8])\.", doi)
    if m_yr:
        return False
    # Exclude narrative reviews unless explicitly quantitative meta-analysis / global synthesis
    is_meta = any(k in tl for k in META_KW)
    if not is_meta and (any(k in tl for k in REVIEW_KW) or tl.endswith(": a review") or "review" in tl.split()):
        return False
    if not any(k in tl for k in INSECT_KW):
        return False
    # Exclude pure plant/fungi papers with no insect focus
    if any(bad in tl for bad in ["basidiomycota", "wood-inhabiting fungal", "wrky transcription factor", "folin-ciocalteu assay"]):
        return False
    return True


def is_biomed_human_disease(w: dict[str, Any]) -> bool:
    tl = (w.get("title") or "").lower()
    topic = ((w.get("primary_topic") or {}).get("display_name") or "").lower()
    blob = f"{tl} {topic}"
    return any(k in blob for k in BIOMED_KW)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_works: dict[str, dict[str, Any]] = {}

    # 1. Year-by-year top 100 OA Insect Science (subfield 1109) for 2020..2026
    for yr in range(2020, 2027):
        f_expr = f"primary_topic.subfield.id:subfields/1109,publication_year:{yr},type:article,open_access.is_oa:true,language:en"
        items = run_oa_filter(f_expr, OUT_DIR / f"oa_1109_{yr}.json", per_page=100)
        print(f"OpenAlex 1109 OA {yr}: {len(items)} works", flush=True)
        for w in items:
            doi = (w.get("doi") or "").replace("https://doi.org/", "").lower().strip()
            if doi and doi not in all_works:
                all_works[doi] = w

    # 2. Dedicated JCR Entomology Journal ISSNs across 2020..2026 (captures insect papers tagged under Ecology/Genetics)
    issn_str = "|".join(ENTO_ISSNS)
    for yrange in ["2020-2022", "2023-2024", "2025-2026"]:
        f_expr = f"primary_location.source.issn:{issn_str},publication_year:{yrange},type:article,open_access.is_oa:true,language:en"
        items = run_oa_filter(f_expr, OUT_DIR / f"oa_entojournals_{yrange}.json", per_page=100)
        print(f"OpenAlex EntoJournals OA {yrange}: {len(items)} works", flush=True)
        for w in items:
            doi = (w.get("doi") or "").replace("https://doi.org/", "").lower().strip()
            if doi and doi not in all_works:
                all_works[doi] = w

    # 3. Retracted OA Insect Science controls (2020..2026)
    ret_items = run_oa_filter(
        "primary_topic.subfield.id:subfields/1109,publication_year:2020-2026,type:article,is_retracted:true,open_access.is_oa:true",
        OUT_DIR / "oa_retracted_1109.json",
        per_page=100,
    )
    ret_ento = run_oa_filter(
        f"primary_location.source.issn:{issn_str},publication_year:2020-2026,type:article,is_retracted:true,open_access.is_oa:true",
        OUT_DIR / "oa_retracted_entojournals.json",
        per_page=100,
    )
    print(f"OpenAlex Retracted OA: 1109={len(ret_items)}, EntoJournals={len(ret_ento)}", flush=True)

    # Load Retraction Watch CSV for ground-truth reasons + extra retracted OA entomology controls
    rw = pd.read_csv(RW_CSV, low_memory=False)
    rw["doi_clean"] = rw["OriginalPaperDOI"].astype(str).str.lower().str.strip()
    rw_map = rw[rw["doi_clean"].str.startswith("10.")].drop_duplicates("doi_clean").set_index("doi_clean").to_dict("index")

    # 4. Deterministic year-stratified selection (buffer ~20/yr -> 140 top candidates so after title-gate we lock exact 100!)
    # Enforce hard biomed cap (<=15 across final 100; <=2 per year in buffer)
    by_year: dict[int, list[dict[str, Any]]] = {yr: [] for yr in range(2020, 2027)}
    for doi, w in all_works.items():
        if not is_clean_empirical_or_meta(w):
            continue
        yr = w.get("publication_year")
        if yr in by_year:
            by_year[yr].append(w)

    top_buffer: list[dict[str, Any]] = []
    biomed_in_buffer = 0
    for yr in range(2020, 2027):
        # Rank deterministically by FWCI (or citations if FWCI missing), favoring high-impact empirical entomology
        cands = sorted(
            by_year[yr],
            key=lambda x: (float(x.get("fwci") or 0.0), int(x.get("cited_by_count") or 0)),
            reverse=True,
        )
        yr_picked = 0
        yr_biomed = 0
        for w in cands:
            if yr_picked >= 20:
                break
            is_bio = is_biomed_human_disease(w)
            if is_bio and (yr_biomed >= 2 or biomed_in_buffer >= 14):
                continue
            doi = (w.get("doi") or "").replace("https://doi.org/", "").strip()
            src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
            top_buffer.append({
                "doi": doi,
                "openalex_id": (w.get("id") or "").replace("https://openalex.org/", ""),
                "cohort": "top_post2020",
                "domain_tag": "biomed_human_disease" if is_bio else "core_entomology",
                "publication_year": yr,
                "journal": src,
                "title": w.get("title") or "",
                "cited_by_count": w.get("cited_by_count") or 0,
                "fwci": w.get("fwci") or 0.0,
                "referenced_works_count": w.get("referenced_works_count") or 0,
                "retraction_watch_reason": None,
            })
            yr_picked += 1
            if is_bio:
                yr_biomed += 1
                biomed_in_buffer += 1
        print(f"  Selected buffer {yr}: {yr_picked} papers (biomed={yr_biomed}, pool={len(cands)})")

    # 5. Select 18 diverse retracted positive-control candidates (to yield 10 verified controls, prioritizing 2022-2026 & substantive misconduct!)
    ctrl_seen: set[str] = set()
    ctrl_pool: list[dict[str, Any]] = []
    for w in ret_items + ret_ento:
        doi = (w.get("doi") or "").replace("https://doi.org/", "").strip()
        dlow = doi.lower()
        if not doi or dlow in ctrl_seen:
            continue
        title = (w.get("title") or "").strip()
        tl = title.lower()
        if "review" in tl.split() or "withdrawn" in tl:
            continue
        rw_info = rw_map.get(dlow, {})
        reason = str(rw_info.get("Reason") or "")
        # Require substantive misconduct/data/image/analysis/paper-mill/peer-review reasons (not publisher duplicate error)
        if not any(k in reason.lower() for k in ["image", "data", "falsif", "fabricat", "paper mill", "computer", "unreliable", "analysis", "analyses", "referencing", "peer review"]):
            continue
        ctrl_seen.add(dlow)
        src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or str(rw_info.get("Journal") or "")
        ctrl_pool.append({
            "doi": doi,
            "openalex_id": (w.get("id") or "").replace("https://openalex.org/", ""),
            "cohort": "retracted_control",
            "domain_tag": "biomed_human_disease" if is_biomed_human_disease(w) else "core_entomology",
            "publication_year": w.get("publication_year") or 2022,
            "journal": src,
            "title": title,
            "cited_by_count": w.get("cited_by_count") or 0,
            "fwci": w.get("fwci") or 0.0,
            "referenced_works_count": w.get("referenced_works_count") or 0,
            "retraction_watch_reason": reason,
        })

    # Also add known high-signal RW entomology controls (e.g. 2024-2026) if not already in pool
    extra_rw = [
        "10.1038/s41598-024-84464-3",  # 2025 Sci Rep UAV forest pest
        "10.1038/s41598-021-03765-z",  # 2021 Sci Rep Anopheles blood type
    ]
    for edoi in extra_rw:
        if edoi.lower() not in ctrl_seen and edoi.lower() in rw_map:
            info = rw_map[edoi.lower()]
            ctrl_seen.add(edoi.lower())
            ctrl_pool.append({
                "doi": edoi,
                "openalex_id": "",
                "cohort": "retracted_control",
                "domain_tag": "biomed_human_disease" if "anopheles" in str(info.get("Title","")).lower() else "core_entomology",
                "publication_year": 2025 if "2024-84464" in edoi else 2021,
                "journal": str(info.get("Journal") or ""),
                "title": str(info.get("Title") or ""),
                "cited_by_count": 0,
                "fwci": 0.0,
                "referenced_works_count": 0,
                "retraction_watch_reason": str(info.get("Reason") or ""),
            })

    # Prioritize recent (2022-2026) + diverse reasons (image, data, computer-generated, analysis, citation)
    def ctrl_priority(c: dict[str, Any]) -> tuple:
        r = (c["retraction_watch_reason"] or "").lower()
        strong = int(any(k in r for k in ["image", "data", "computer", "analysis", "analyses", "referencing"]))
        return (strong, c["publication_year"] >= 2022, c["publication_year"], c["cited_by_count"])

    ctrl_pool.sort(key=ctrl_priority, reverse=True)
    # Cap PLoS ONE compromised-review duplicates to max 3 so controls stay diverse!
    ctrl_buffer = []
    plos_count = 0
    for c in ctrl_pool:
        if len(ctrl_buffer) >= 18:
            break
        if "plos one" in c["journal"].lower():
            if plos_count >= 3:
                continue
            plos_count += 1
        ctrl_buffer.append(c)

    manifest = top_buffer + ctrl_buffer
    finder_input = []
    for m in manifest:
        entry = {
            "doi": m["doi"],
            "name_by": "doi",
            "content_needed": ["fulltext_pdf", "fulltext_xml", "supplements"],
        }
        if m["openalex_id"]:
            entry["openalex"] = m["openalex_id"]
        finder_input.append(entry)

    (OUT_DIR / "phase1_candidate_buffer.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (OUT_DIR / "phase1_paper_finder_input.json").write_text(json.dumps(finder_input, indent=2), encoding="utf-8")
    print(f"\nPhase 1 buffer ready: {len(top_buffer)} top candidates (biomed={biomed_in_buffer}) + {len(ctrl_buffer)} retracted controls = {len(manifest)} total")


if __name__ == "__main__":
    main()
