"""v2 Wave Sourcing: Deduplicated OpenAlex/Cached/EuropePMC Pool + Strict Empirical/Meta-Analysis Pre-Filter.

Excludes every DOI audited in Phase 0, Phase 1, and all prior v2 waves so ZERO papers are duplicated.
Outputs data/v2/wave{k}/sourcing/wave{k}_candidate_buffer.json and wave{k}_paper_finder_input.json.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any
import pandas as pd

# Strict title & venue exclusions to eliminate untitled narrative reviews BEFORE downloading!
STRICT_REVIEW_TITLE_KW = [
    "review", "overview", "perspective", "perspectives", "guidance", "opinion",
    "framework of definitions", "current state", "recent advances", "progress and prospects",
    "challenges and prospects", "state of the art", "roadmap", "paradigm for",
    "insights into biology", "literature-based", "update on", "opportunities and challenges",
    "opportunities, challenges", "sustainable alternatives", "potential uses", "potential contribution",
    "role of insects", "nutritional value of insects", "edible insects in human nutrition",
    "edible insects versus", "status of the", "future of", "lessons from", "a primer",
    "what do we know", "what we know", "trends in", "recent developments", "current status",
    "emerging trends", "comprehensive analysis on", "a bibliometric", "bibliometric analysis",
    "scoping", "commentary", "editorial", "corrigendum", "erratum", "retraction note",
    "history and future", "biology, ecology, and management of", "biology, invasion and management",
    "biology and management of", "from waste to", "circular economy", "valorization of food waste:",
]

META_TITLE_KW = [
    "meta-analysis", "meta analysis", "quantitative synthesis", "global synthesis",
    "global analysis", "global phylogeny", "global distribution", "global patterns",
]

EXCLUDED_VENUES = [
    "annual review", "current opinion", "efsa journal", "trends in", "food frontiers",
    "frontiers in agronomy", "frontiers in sustainable", "comprehensive reviews",
    "critical reviews", "biological reviews", "nature reviews", "nutrients",
    "sustainability", "foods", "molecules", "animals", "agronomy",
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
    "acridid", "carabid", "cerambycid", "chironom", "culicid", "drosophil", "scarab", "staphylin",
    "syrphid", "tabanid", "tachinid", "tephrit", "tortricid", "trichoptera", "ephemeroptera",
    "plecoptera", "neuroptera", "mantodea", "phasmatodea", "blattodea", "psocoptera", "siphonaptera",
]

BIOMED_KW = [
    "alzheimer", "parkinson", "huntington", "tauopathy", "tumor", "tumour", "carcinoma",
    "glioma", "leukemia", "cancer", "oncogene", "human disease", "clinical trial", "patients",
    "malaria", "dengue", "zika", "chikungunya", "yellow fever", "west nile", "leishmaniasis",
    "chagas", "trypanosomiasis", "filariasis", "sars-cov-2", "covid-19", "neurodegeneration",
    "aedes aegypti", "aedes albopictus", "anopheles", "plasmodium", "arbovirus", "vector-borne",
    "apoptosis", "hepatocellular", "propolis and bee venom",
]


def load_previously_audited_dois(current_wave: int) -> set[str]:
    """Collect every DOI already audited in Phase 0, Phase 1, and prior v2 waves."""
    used: set[str] = set()
    p0 = Path("data/sourcing/phase0_locked_20.json")
    if p0.exists():
        for r in json.loads(p0.read_text(encoding="utf-8")):
            used.add(r["doi"].lower().strip())
    p1 = Path("data/phase1/SEALED_KEY_MAP.json")
    if p1.exists():
        for r in json.loads(p1.read_text(encoding="utf-8")):
            d = (r.get("source_donor_doi") or r["doi"]).lower().strip()
            if not d.startswith("synth/"):
                used.add(d)
    for w in range(1, current_wave):
        km = Path(f"data/v2/wave{w}/SEALED_KEY_MAP.json")
        if km.exists():
            for r in json.loads(km.read_text(encoding="utf-8")):
                d = (r.get("source_donor_doi") or r["doi"]).lower().strip()
                if not d.startswith("synth/"):
                    used.add(d)
    return used


def is_clean_empirical_candidate(w: dict[str, Any]) -> tuple[bool, str]:
    doi = (w.get("doi") or "").replace("https://doi.org/", "").strip()
    title = (w.get("title") or "").strip()
    if not doi or not title or len(title) < 22:
        return False, "missing_meta"
    if w.get("is_retracted"):
        return False, "retracted"
    if w.get("type") not in {"article", None}:
        return False, "non_article_type"
    tl = title.lower()
    venue = (((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "").lower()
    is_meta = any(k in tl for k in META_TITLE_KW)
    if not is_meta:
        if any(k in tl for k in STRICT_REVIEW_TITLE_KW):
            return False, "review_title"
        if any(v in venue for v in EXCLUDED_VENUES) and not any(k in tl for k in ["experiment", "effect of", "effects of", "impact of", "response", "genome", "gene", "population", "diversity", "behavior", "behaviour", "toxicity", "resistance"]):
            return False, "excluded_venue"
    if not any(k in tl or k in venue for k in INSECT_KW):
        return False, "non_insect"
    return True, "meta" if is_meta else "empirical"


def tag_domain(title: str, venue: str) -> str:
    tl = (title + " " + venue).lower()
    if any(k in tl for k in BIOMED_KW):
        return "biomed_human_disease"
    return "core_entomology"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wave", type=int, default=1)
    parser.add_argument("--target", type=int, default=250)
    parser.add_argument("--buffer", type=int, default=370)
    parser.add_argument("--ctrl-buffer", type=int, default=14)
    args = parser.parse_args()

    out_dir = Path(f"data/v2/wave{args.wave}/sourcing")
    out_dir.mkdir(parents=True, exist_ok=True)
    used_dois = load_previously_audited_dois(args.wave)
    print(f"Excluding {len(used_dois)} previously audited DOIs (Phase 0 + Phase 1 + prior waves).")

    # Load all cached OpenAlex JSON pools (from Phase 1 + shared v2 pool + wave-specific pool)
    pool_files = (
        sorted(Path("data/phase1/sourcing").glob("oa_*.json"))
        + sorted(Path("data/v2/sourcing").glob("oa_*.json"))
        + sorted(out_dir.glob("oa_*.json"))
    )
    raw_top: dict[str, dict[str, Any]] = {}
    raw_ret: dict[str, dict[str, Any]] = {}

    for pf in pool_files:
        try:
            works = json.loads(pf.read_text(encoding="utf-8")).get("results", [])
        except Exception:
            continue
        for w in works:
            doi = (w.get("doi") or "").replace("https://doi.org/", "").lower().strip()
            if not doi or doi in used_dois:
                continue
            yr = int(w.get("publication_year") or 0)
            if yr < 2020 or yr > 2026:
                continue
            venue = (((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "")
            rec = {
                "doi": doi,
                "openalex_id": (w.get("id") or "").replace("https://openalex.org/", ""),
                "title": (w.get("title") or "").strip(),
                "journal": venue,
                "publication_year": yr,
                "cited_by_count": int(w.get("cited_by_count") or 0),
                "fwci": float(w.get("fwci") or 0.0),
                "domain_tag": tag_domain(w.get("title") or "", venue),
                "oa_url": (w.get("open_access") or {}).get("oa_url"),
            }
            if w.get("is_retracted"):
                if any(k in (rec["title"] + " " + venue).lower() for k in INSECT_KW):
                    raw_ret[doi] = {**rec, "cohort": "retracted_control"}
            else:
                ok, kind = is_clean_empirical_candidate(w)
                if ok:
                    raw_top[doi] = {**rec, "cohort": "top_empirical_v2", "pre_type": kind}

    # Also supplement retracted controls directly from local Crossref Retraction Watch CSV (post-2020 entomology!)
    rw_df = pd.read_csv("data/retraction_watch/retraction_watch.csv", low_memory=False)
    rw_df["doi_clean"] = rw_df["OriginalPaperDOI"].fillna("").astype(str).str.lower().str.strip()
    for _, row in rw_df.iterrows():
        d = str(row["doi_clean"])
        if not d.startswith("10.") or d in used_dois or d in raw_ret:
            continue
        if str(row.get("RetractionNature", "")).strip().lower() != "retraction":
            continue
        pdate = str(row.get("OriginalPaperDate", ""))
        m_yr = re.search(r"(202[0-6])", pdate)
        if not m_yr:
            continue
        yr = int(m_yr.group(1))
        ttl = str(row.get("Title", "")).strip()
        jrn = str(row.get("Journal", "")).strip()
        if any(k in (ttl + " " + jrn).lower() for k in INSECT_KW) and len(ttl) >= 25:
            raw_ret[d] = {
                "doi": d,
                "openalex_id": None,
                "title": ttl,
                "journal": jrn,
                "publication_year": yr,
                "cited_by_count": 0,
                "fwci": 0.0,
                "domain_tag": tag_domain(ttl, jrn),
                "cohort": "retracted_control",
                "rw_reason": str(row.get("Reason", ""))[:200],
            }

    print(f"Filtered unused local candidates: top_empirical={len(raw_top)} | retracted_controls={len(raw_ret)}")

    # Year-stratified round-robin selection across 2020-2026 with strict <=15% biomed cap
    by_yr: dict[int, list[dict[str, Any]]] = {}
    for rec in raw_top.values():
        by_yr.setdefault(rec["publication_year"], []).append(rec)
    for yr in by_yr:
        by_yr[yr].sort(key=lambda a: (a["fwci"], a["cited_by_count"]), reverse=True)

    biomed_cap = int(args.buffer * 0.14)
    selected_top: list[dict[str, Any]] = []
    seen_sel: set[str] = set()
    biomed_n = 0
    years = sorted(by_yr.keys())
    while len(selected_top) < args.buffer:
        progressed = False
        for yr in years:
            if len(selected_top) >= args.buffer:
                break
            for cand in by_yr[yr]:
                if cand["doi"] in seen_sel:
                    continue
                if cand["domain_tag"] == "biomed_human_disease" and biomed_n >= biomed_cap:
                    continue
                selected_top.append(cand)
                seen_sel.add(cand["doi"])
                if cand["domain_tag"] == "biomed_human_disease":
                    biomed_n += 1
                progressed = True
                break
        if not progressed:
            break

    # Prioritize recent diverse retracted controls (favoring genuine content/data/review flaws over pure publisher-admin duplicates)
    oa_pub_prefixes = ("10.1038/", "10.1371/", "10.3390/", "10.3389/", "10.1186/", "10.1155/", "10.1007/", "10.1016/", "10.7717/", "10.1093/", "10.1111/")
    def _ret_priority(r: dict[str, Any]) -> tuple[int, int, int, int]:
        reason = (r.get("rw_reason") or "").lower()
        is_admin_dup = 1 if ("error by journal/publisher" in reason and "duplication" not in reason and "fake" not in reason and "plagiar" not in reason and "manipul" not in reason and "data" not in reason and "peer review" not in reason) else 0
        return (1 - is_admin_dup, 1 if r["doi"].startswith(oa_pub_prefixes) else 0, r["publication_year"], r["cited_by_count"])

    ret_list = sorted(raw_ret.values(), key=_ret_priority, reverse=True)
    selected_ret = ret_list[: args.ctrl_buffer]

    combined = selected_top + selected_ret
    (out_dir / f"wave{args.wave}_candidate_buffer.json").write_text(json.dumps(combined, indent=2), encoding="utf-8")

    # Format for Scientific Literature paper-finder (skipping any DOIs already on disk in data/papers or data/phase1/papers!)
    def _has_existing_pdf(doi: str) -> bool:
        slug = doi.replace("/", "_").lower()
        bases = [Path("data/papers"), Path("data/phase1/papers")] + [Path(f"data/v2/wave{w}/papers") for w in range(1, args.wave + 1)]
        for base in bases:
            if not base.is_dir():
                continue
            for d in base.iterdir():
                if d.is_dir() and d.name.lower() == slug:
                    if any(f.stat().st_size > 12_000 and f.read_bytes()[:5] == b"%PDF-" for f in d.glob("*.pdf")):
                        return True
        return False

    # Skip any DOI already attempted & failed in this wave's paper-finder logs.json
    prev_failed: set[str] = set()
    pf_log = Path(f"data/v2/wave{args.wave}/papers/logs.json")
    if pf_log.exists():
        try:
            for entry in json.loads(pf_log.read_text(encoding="utf-8")):
                d_low = (entry.get("doi") or "").lower().strip()
                fns = ((entry.get("found") or {}).get("fulltext_pdf") or {}).get("filenames") or []
                if d_low and not fns:
                    prev_failed.add(d_low)
        except Exception:
            pass

    finder_items = []
    already_local = 0
    skipped_failed = 0
    for rec in combined:
        if _has_existing_pdf(rec["doi"]):
            already_local += 1
            continue
        if rec["doi"].lower().strip() in prev_failed:
            skipped_failed += 1
            continue
        item: dict[str, Any] = {
            "doi": rec["doi"],
            "name_by": "doi",
            "content_needed": ["fulltext_pdf", "supplements"],
        }
        if rec.get("openalex_id"):
            item["openalex"] = rec["openalex_id"]
        finder_items.append(item)

    (out_dir / f"wave{args.wave}_paper_finder_input.json").write_text(json.dumps(finder_items, indent=2), encoding="utf-8")

    yr_counts = {yr: sum(1 for x in selected_top if x["publication_year"] == yr) for yr in years}
    print(f"Saved Wave {args.wave} buffer: top={len(selected_top)} (biomed={biomed_n}), retracted_ctrl={len(selected_ret)}, total={len(combined)}")
    print(f"  Year distribution: {yr_counts}")
    print(f"  Already local valid PDFs: {already_local} | Skipped prior failed: {skipped_failed} | Queued for paper-finder download: {len(finder_items)}")


if __name__ == "__main__":
    main()
