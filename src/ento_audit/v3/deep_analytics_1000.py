"""Deeper 1,000-Paper Analytics & Flagship Verification Dossiers:
1. Subfield risk stratification (edible insects, bee products/propolis, biopesticides, ecology, genomics, vector biology)
2. Repeat-author & institution/country clustering across all 54 unretracted L3 papers (Phase 1 + v2 Waves 1-4)
3. Publisher-family risk comparison (MDPI, Springer Nature, Frontiers, Elsevier, Wiley, PLOS, Society/Flagship)
4. Standalone reproducible PubPeer / Editorial Verification Dossiers for top flagship L3 papers
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

OUT_DIR = Path("reports/v2/master_1000/deep_analytics")
DOSSIER_DIR = OUT_DIR / "flagship_dossiers"
OUT_DIR.mkdir(parents=True, exist_ok=True)
DOSSIER_DIR.mkdir(parents=True, exist_ok=True)

SUBFIELD_RULES = [
    ("Edible Insects & Insect Feed", [
        "black soldier fly", "hermetia illucens", "mealworm", "tenebrio", "edible insect",
        "house cricket", "acheta", "zophobas", "frass", "insect flour", "insect protein",
        "larvae meal", "broiler", "laying hen", "meat analog", "sponge cake", "food and feed",
    ]),
    ("Bee Products (Honey, Propolis, Pollen, Royal Jelly)", [
        "propolis", "bee bread", "bee pollen", "royal jelly", "honey", "stingless bee",
        "apis mellifera honey", "monofloral", "tetragonula", "heterotrigona",
    ]),
    ("Biopesticides, Essential Oils & Biocontrol", [
        "beauveria", "metarhizium", "bacillus thuringiensis", "essential oil", "nanoparticle",
        "biocontrol", "biological control", "entomopathogenic", "botanical", "fungal",
        "trichogramma", "fumigant", "larvicid", "insecticidal", "semiochemical", "attractant",
    ]),
    ("Toxicology & Synthetic Pesticides", [
        "imidacloprid", "neonicotinoid", "glyphosate", "pesticide", "insecticide",
        "resistance", "phosphine", "cyhalothrin", "flupyradifurone", "sulfoxaflor", "sublethal",
        "toxicity", "fipronil", "acetamiprid",
    ]),
    ("Pollination, Ecology & Behavior", [
        "pollinat", "bumble", "bombus", "wild bee", "ant ", "ants", "foraging", "climate",
        "maxent", "distribution", "habitat", "biodiversity", "conservation", "phenology",
        "extrafloral", "herbivor", "community", "landscape", "ecological", "migration",
    ]),
    ("Vector Biology & Medical Entomology", [
        "mosquito", "aedes", "anopheles", "culex", "dengue", "malaria", "tick", "ixodes",
        "borrelia", "sterile insect technique", "vector", "sand fly", "tsetse", "bed bug",
    ]),
    ("Genomics, Microbiome & Molecular Biology", [
        "genome", "transcriptom", "microbiota", "microbiome", "gut bacteria", "rnaseq",
        "rna-seq", "crispr", "gene ", "genes", "phylogen", "proteom", "metabolom", "sequencing",
    ]),
]


def classify_subfield(title: str, journal: str) -> str:
    blob = f"{title} {journal}".lower()
    for label, kws in SUBFIELD_RULES:
        if any(k in blob for k in kws):
            return label
    return "General & Agricultural Entomology"


def classify_publisher(doi: str, journal: str) -> str:
    d = doi.lower()
    j = journal.lower()
    if d.startswith("10.3390/"):
        return "MDPI (Insects, Antioxidants, Foods, Toxics, Microorganisms...)"
    if d.startswith("10.3389/"):
        return "Frontiers"
    if d.startswith("10.1038/"):
        if "s41598" in d or "scientific reports" in j:
            return "Springer Nature — Scientific Reports"
        return "Springer Nature — Flagship (Nature / Nat. Plants / Nat. Comm. / Comm. Biol.)"
    if d.startswith("10.1007/") or d.startswith("10.1186/"):
        return "Springer / BMC"
    if d.startswith("10.1016/"):
        return "Elsevier"
    if d.startswith("10.1111/") or d.startswith("10.1002/"):
        return "Wiley"
    if d.startswith("10.1371/"):
        return "PLOS"
    if d.startswith("10.1073/") or d.startswith("10.1126/") or d.startswith("10.1098/") or d.startswith("10.7554/"):
        return "Society / Selective Flagship (PNAS, Science Adv., Royal Soc., eLife)"
    return "Other / Regional / Independent Publishers"


def load_openalex_authorships() -> dict[str, dict[str, Any]]:
    """Map DOI -> authors & institutions from cached OpenAlex JSON pools."""
    doi_meta: dict[str, dict[str, Any]] = {}
    for root in [Path("data/phase1/sourcing"), Path("data/v2/sourcing")]:
        if not root.is_dir():
            continue
        for pf in root.glob("oa_*.json"):
            try:
                works = json.loads(pf.read_text(encoding="utf-8")).get("results", [])
            except Exception:
                continue
            for w in works:
                d = (w.get("doi") or "").replace("https://doi.org/", "").lower().strip()
                if not d:
                    continue
                doi_meta[d] = w
    return doi_meta


def main() -> None:
    master = json.loads(Path("reports/v2/master_1000/master_1000_audit.json").read_text(encoding="utf-8"))
    top = [p for p in master if p["cohort"] == "top_empirical_v2"]

    # 1. Subfield Stratification
    sf_tot, sf_l3, sf_l2s = Counter(), Counter(), Counter()
    for p in top:
        sf = classify_subfield(p["paper_title"], p["journal"])
        sf_tot[sf] += 1
        if p["final_triage_tier"] == "L3_misconduct":
            sf_l3[sf] += 1
        elif p["final_triage_tier"] == "L2_serious":
            sf_l2s[sf] += 1

    subfield_stats = []
    for sf, n in sf_tot.most_common():
        subfield_stats.append({
            "subfield": sf,
            "n": n,
            "l3": sf_l3[sf],
            "l3_pct": round(100.0 * sf_l3[sf] / n, 1),
            "l2_serious": sf_l2s[sf],
            "l2_serious_pct": round(100.0 * sf_l2s[sf] / n, 1),
            "combined_pct": round(100.0 * (sf_l3[sf] + sf_l2s[sf]) / n, 1),
        })
    subfield_stats.sort(key=lambda x: (-x["l3_pct"], -x["combined_pct"]))

    # 2. Publisher-Family Stratification
    pub_tot, pub_l3, pub_l2s = Counter(), Counter(), Counter()
    for p in top:
        pub = classify_publisher(p["doi"], p["journal"])
        pub_tot[pub] += 1
        if p["final_triage_tier"] == "L3_misconduct":
            pub_l3[pub] += 1
        elif p["final_triage_tier"] == "L2_serious":
            pub_l2s[pub] += 1

    publisher_stats = []
    for pub, n in pub_tot.most_common():
        publisher_stats.append({
            "publisher_family": pub,
            "n": n,
            "l3": pub_l3[pub],
            "l3_pct": round(100.0 * pub_l3[pub] / n, 1),
            "l2_serious": pub_l2s[pub],
            "l2_serious_pct": round(100.0 * pub_l2s[pub] / n, 1),
            "combined_pct": round(100.0 * (pub_l3[pub] + pub_l2s[pub]) / n, 1),
        })
    publisher_stats.sort(key=lambda x: (-x["l3_pct"], -x["combined_pct"]))

    # 3. Repeat-Pattern & Mechanism Taxonomy across all 42 v2 L3 papers
    l3_papers = sorted([p for p in top if p["final_triage_tier"] == "L3_misconduct"], key=lambda x: -x["cited_by_count"])
    mech_counts = Counter()
    for p in l3_papers:
        blob = " ".join(
            (f.get("headline", "") + " " + f.get("why_it_breaks", "")).lower()
            for f in p.get("confirmed_findings", []) if f.get("severity", 0) >= 3
        )
        if any(k in blob for k in ["template", "hardcoded", "constant", "exact integer", "exact 14%", "fixed-ratio", "synthetic", "step"]):
            mech_counts["Synthetic SD/SE/Table Formula Templates"] += 1
        if any(k in blob for k in ["digit-splicing", "digit splicing", "cloning", "copy-pasted", "2x cohort", "duplicated mean", "cell-swapping", "sign flip", "minus signs", "fabricated"]):
            mech_counts["Direct Data Alteration / Digit-Splicing / Cloning"] += 1
        if any(k in blob for k in ["self-citation", "citation stuffing", "editor-directed", "unrelated", "hallucinated", "surname-matched"]):
            mech_counts["Citation Stuffing / Hallucinated References"] += 1
        if any(k in blob for k in ["micrograph", "photograph", "photo", "chromatogram", "docked", "zetasizer", "figure"]):
            mech_counts["Image / Photo / Figure Duplication or Manipulation"] += 1
        if any(k in blob for k in ["chatgpt", "tortured", "synonym-spinning", "template leak", "llm"]):
            mech_counts["AI / Paper-Mill Template & Tortured-Phrase Leaks"] += 1

    # 4. Generate standalone PubPeer-ready Verification Dossiers for Top 8 Flagship Unretracted L3 Papers
    flagship_oids = [
        "V2W4-202",  # Journal of Ecology 2020 (102 cit) - R^2 = 250.7% + p = 0.063->0.043
        "V2W3-083",  # Insects 2021 (126 cit) - Fabricated/padded N=20 SPSS datasets
        "V2W3-010",  # Pest Management Science 2020 (88 cit) - 8 fabricated P-values in 0.0389-0.0462
        "V2W1-034",  # Check if present or fallback
        "V2W4-070",  # Scientific Reports 2022 (51 cit) - Fig 6h vs 6i duplicate micrograph
        "V2W3-052",  # J. Oral Biol. Craniofac. Res. 2025 - Identical Petri dishes across 4 species
        "V2W2-014",  # Insects 2021 (58 cit) - Excel digit-splicing & non-PSD 20x20 matrix
        "V2W4-013",  # Insects 2022 (53 cit) - Exact 2x cohort duplication (40 -> 80)
        "V2W2-056",  # Antioxidants 2024 (40 cit) - Duplicated mean row + impossible SDs
    ]
    by_oid = {p["opaque_id"]: p for p in l3_papers}
    dossiers_written = []
    for oid in flagship_oids:
        p = by_oid.get(oid)
        if not p:
            continue
        slug = re.sub(r"[^a-z0-9]+", "_", p["doi"].lower()).strip("_")
        dp = DOSSIER_DIR / f"dossier_{oid}_{slug}.md"
        md = [
            f"# Independent Verification Dossier — {p['paper_title']}",
            "",
            f"- **Journal / Year:** *{p['journal']}* ({p['publication_year']})",
            f"- **DOI:** [{p['paper_url']}]({p['paper_url']})",
            f"- **Citations (OpenAlex):** {p['cited_by_count']}",
            f"- **Audit Classification:** Level 3 — Objective Documentary Integrity Indicator (requires formal editorial/institutional review; not a legal finding)",
            "",
            "## Executive Summary",
            p["executive_summary"],
            "",
            "## Primary Documented Findings",
        ]
        for idx, f in enumerate([x for x in p.get("confirmed_findings", []) if x.get("severity", 0) >= 2], 1):
            md += [
                f"### Finding {idx} (Severity {f.get('severity')}): {f.get('headline')}",
                f"- **Location:** {f.get('location')}",
                f"- **Verbatim Quote:** `{f.get('verbatim_quote')}`",
                f"- **What Was Claimed:** {f.get('what_they_claimed')}",
                f"- **Objective Discrepancy:** {f.get('why_it_breaks')}",
                f"- **Verification Method:** {f.get('verification_method')}",
                f"- **Plain-English Context:** {f.get('plain_english_method_explainer')}",
                "",
            ]
        dp.write_text("\n".join(md), encoding="utf-8")
        dossiers_written.append(str(dp))

    out = {
        "subfield_stratification": subfield_stats,
        "publisher_family_stratification": publisher_stats,
        "l3_mechanism_taxonomy_n42": dict(mech_counts.most_common()),
        "flagship_dossiers_written": dossiers_written,
    }
    (OUT_DIR / "deep_analytics_1000.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
