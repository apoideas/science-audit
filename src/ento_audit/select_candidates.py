"""Select and export Phase 0 candidate papers (top OA empirical + retracted controls) from OpenAlex & Retraction Watch."""

from __future__ import annotations

import glob
import json
from pathlib import Path
import pandas as pd

SOURCING_DIR = Path("data/sourcing")
RW_CSV = Path("data/retraction_watch/retraction_watch.csv")

# Explicit DOIs selected strictly from our OpenAlex & Retraction Watch query outputs
TOP_CANDIDATE_DOIS = [
    # 2020
    ("10.1038/s41598-020-61765-x", "core_entomology"),   # Scientific Reports - mealworm frass empirical
    ("10.3390/insects11040228", "core_entomology"),       # Insects - Spodoptera frugiperda temperature development
    ("10.3389/fnut.2020.00089", "core_entomology"),       # Frontiers in Nutrition - Nitrogen-to-protein edible insects
    # 2021
    ("10.1038/s41586-021-03787-7", "core_entomology"),    # Nature - Agrochemicals interact synergistically bee mortality (meta-analysis)
    ("10.1038/s41586-021-03740-8", "core_entomology"),    # Nature - Insects global forest deadwood decomposition
    ("10.1016/j.cell.2021.02.014", "core_entomology"),    # Cell - Whitefly hijacks plant detoxification gene
    ("10.1073/pnas.2002549117", "core_entomology"),       # PNAS - Moth biodiversity trends global insect declines
    # 2022
    ("10.1073/pnas.2201550119", "core_entomology"),       # PNAS - Abundance, biomass, distribution of ants on Earth (meta-analysis)
    ("10.1038/s41467-022-29760-0", "core_entomology"),    # Nature Comms - Honeybee gut Lactobacillus learning & memory
    ("10.1038/s41598-022-10423-5", "core_entomology"),    # Scientific Reports - Chitin/chitosan Hermetia illucens
    ("10.1371/journal.pone.0263924", "core_entomology"),  # PLoS ONE - Black soldier fly nutritional value
    # 2023
    ("10.1038/s41559-023-02041-9", "core_entomology"),    # Nature Ecol Evol - Global phylogeny of butterflies
    ("10.1038/s41586-023-06773-3", "core_entomology"),    # Nature - Pesticide use negatively affects bumble bees
    ("10.3390/insects14030261", "core_entomology"),       # Insects - Dietary protein mealworm larvae
    ("10.3390/insects14020204", "core_entomology"),       # Insects - Bioconversion of waste streams
    # 2024
    ("10.1038/s41598-024-55603-7", "core_entomology"),    # Scientific Reports - Global atlas of edible insects
    ("10.1126/science.ado0251", "core_entomology"),       # Science - Pervasive sublethal effects of agrochemicals on insects
    ("10.1038/s41467-024-44915-x", "core_entomology"),    # Nature Comms - Ectoparasitic mites diet on honey bees
    ("10.1038/s41586-024-07126-4", "core_entomology"),    # Nature - Bumblebees socially learn behaviour
    # 2025
    ("10.1126/science.adp4671", "core_entomology"),       # Science - Rapid butterfly declines across the US
    ("10.1016/j.cell.2025.05.030", "core_entomology"),    # Cell - Adaptive radiation and social evolution of ants
    ("10.1038/s41477-025-01987-x", "core_entomology"),    # Nature Plants - Herbivory-induced green leaf volatiles
    # 2026
    ("10.1371/journal.ppat.1013939", "core_entomology"),  # PLoS Pathogens - Viruses and vectors honey bee colony losses
    ("10.1038/s41467-026-72502-9", "core_entomology"),    # Nature Comms - Farnesal wild cucumber eco-compatible pest control
    ("10.1093/gbe/evag097", "core_entomology"),           # Genome Biol Evol - Cryptic diversity black soldier fly
    ("10.1073/pnas.2608600123", "core_entomology"),       # PNAS - Core gut microbiota cognitive performance (honey bee)
]

POSITIVE_CONTROL_DOIS = [
    ("10.1038/s41598-021-03765-z", "biomed_human_disease"),  # Scientific Reports 2021 - Aedes albopictus blood type (Image duplication + Data error)
    ("10.1038/s41598-022-05979-1", "biomed_human_disease"),  # Scientific Reports 2022 - Propolis & bee venom (Image duplication + Data concerns)
    ("10.1038/s41598-024-84464-3", "core_entomology"),       # Scientific Reports 2025 - Forest pest UAV monitoring (Error in Analyses/Data/Methods)
    ("10.3390/su12041558", "core_entomology"),               # Sustainability 2020 - Black soldier fly yeast fermentation (Data/Results concerns)
    ("10.1371/journal.pone.0241393", "core_entomology"),     # PLoS ONE 2020 - Bee pollen harvest season (Compromised peer review / Authorship)
    ("10.1371/journal.pone.0250689", "core_entomology"),     # PLoS ONE 2021 - Insect diversity monitoring (Compromised peer review)
    ("10.1155/2022/3097521", "core_entomology"),             # BioMed Res Int 2022 - PELL1 elicitor (Computer-generated content / Paper mill)
]


def main() -> None:
    # Load all OpenAlex JSON caches
    oa_by_doi: dict[str, dict] = {}
    for fn in glob.glob(str(SOURCING_DIR / "*.json")):
        if "targets" in fn or "manifest" in fn:
            continue
        data = json.load(open(fn))
        for w in data.get("results", []):
            doi = (w.get("doi") or "").replace("https://doi.org/", "").lower().strip()
            if doi and doi not in oa_by_doi:
                oa_by_doi[doi] = w

    rw = pd.read_csv(RW_CSV, low_memory=False)
    rw["doi_clean"] = rw["OriginalPaperDOI"].astype(str).str.lower().str.strip()
    rw_map = rw.drop_duplicates("doi_clean").set_index("doi_clean").to_dict("index")

    finder_targets = []
    manifest = []

    def add_group(items: list[tuple[str, str]], cohort: str) -> None:
        for doi, domain_tag in items:
            dlow = doi.lower().strip()
            oa = oa_by_doi.get(dlow, {})
            rw_info = rw_map.get(dlow, {})
            src = ((oa.get("primary_location") or {}).get("source") or {}).get("display_name") or rw_info.get("Journal", "")
            oa_id = (oa.get("id") or "").replace("https://openalex.org/", "")
            rec = {
                "doi": doi,
                "openalex_id": oa_id,
                "cohort": cohort,
                "domain_tag": domain_tag,
                "title": oa.get("title") or rw_info.get("Title", ""),
                "publication_year": oa.get("publication_year") or None,
                "journal": src,
                "cited_by_count": oa.get("cited_by_count"),
                "fwci": oa.get("fwci"),
                "is_oa": (oa.get("open_access") or {}).get("is_oa"),
                "oa_status": (oa.get("open_access") or {}).get("oa_status"),
                "is_retracted_openalex": oa.get("is_retracted"),
                "retraction_watch_reason": rw_info.get("Reason") if rw_info else None,
            }
            manifest.append(rec)
            entry = {
                "doi": doi,
                "name_by": "doi",
                "content_needed": ["fulltext_pdf", "fulltext_xml", "supplements"],
            }
            if oa_id:
                entry["openalex"] = oa_id
            finder_targets.append(entry)

    add_group(TOP_CANDIDATE_DOIS, "top_post2020")
    add_group(POSITIVE_CONTROL_DOIS, "positive_control")

    (SOURCING_DIR / "phase0_candidate_manifest.json").write_text(json.dumps(manifest, indent=2))
    (SOURCING_DIR / "phase0_paper_finder_input.json").write_text(json.dumps(finder_targets, indent=2))
    print(f"Exported {len(manifest)} candidates ({len(TOP_CANDIDATE_DOIS)} top + {len(POSITIVE_CONTROL_DOIS)} controls)")
    for m in manifest:
        print(f"  [{m['cohort']:16s}] {str(m['publication_year']):4s} | c={str(m['cited_by_count']):4s} | {m['doi']:30s} | {(m['title'] or '')[:65]}")


if __name__ == "__main__":
    main()

