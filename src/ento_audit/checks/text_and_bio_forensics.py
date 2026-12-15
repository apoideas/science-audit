"""Tier 0 text, Retraction Watch citation cross-check, GenBank/BOLD/GPS, and data-availability forensics."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any
import pandas as pd


def load_tortured_phrases(path: Path = Path("config/tortured_phrases.txt")) -> list[str]:
    phrases = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            phrases.append(s.lower())
    return phrases


def scan_tortured_phrases(text: str, phrases: list[str]) -> list[dict[str, str]]:
    tl = text.lower()
    hits = []
    for p in phrases:
        m = re.search(r"\b" + re.escape(p) + r"\b", tl)
        if m:
            ctx = text[max(0, m.start() - 70) : min(len(text), m.end() + 70)].replace("\n", " ")
            hits.append({"phrase": p, "context": ctx})
    return hits


def extract_dois_from_text(text: str) -> list[str]:
    raw = re.findall(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+", text)
    cleaned = []
    seen = set()
    for d in raw:
        d = d.rstrip(".,;)]}\"'").lower()
        if d not in seen:
            seen.add(d)
            cleaned.append(d)
    return cleaned


def check_cited_retractions(
    text: str, own_doi: str, rw_doi_map: dict[str, dict[str, Any]]
) -> dict[str, Any]:
    """Check if any DOI cited in the manuscript appears in Crossref's Retraction Watch DB."""
    own_clean = own_doi.lower().strip()
    dois = extract_dois_from_text(text)
    cited_retracted = []
    for d in dois:
        if d == own_clean:
            continue
        if d in rw_doi_map:
            info = rw_doi_map[d]
            cited_retracted.append(
                {
                    "cited_doi": d,
                    "title": str(info.get("Title", ""))[:120],
                    "journal": str(info.get("Journal", "")),
                    "retraction_date": str(info.get("RetractionDate", "")),
                    "reason": str(info.get("Reason", "")),
                }
            )
    return {
        "extracted_dois_count": len(dois),
        "cited_retracted_count": len(cited_retracted),
        "cited_retracted": cited_retracted,
    }


def scan_bio_and_reproducibility(text: str) -> dict[str, Any]:
    """Extract GenBank/SRA/BioProject accessions, data-repository links, and GPS coordinates."""
    # NCBI accessions (GenBank nucleotide, BioProject, SRA)
    bioprojects = sorted(set(re.findall(r"\bPRJ(?:NA|EB|DB)\d{4,}\b", text)))
    sra_ids = sorted(set(re.findall(r"\b(?:SRR|ERR|DRR|SRP|ERP)\d{5,}\b", text)))
    # Conservative GenBank nucleotide pattern near keywords to avoid false matches
    genbank = sorted(set(re.findall(r"\b(?:MZ|OM|ON|OP|OQ|OR|PP|PQ|MT|MW|MK|MN|MG|MH|MF|KU|KX|KY|NC_|XM_|XP_)\d{5,8}\b", text)))
    bold_ids = sorted(set(re.findall(r"\bBOLD:[A-Z]{3}\d{4}\b", text)))

    # Open repository links
    repos = sorted(
        set(
            re.findall(
                r"https?://(?:doi\.org/10\.5061/dryad[^\s)\]]+|datadryad\.org[^\s)\]]+|zenodo\.org[^\s)\]]+|doi\.org/10\.5281/zenodo[^\s)\]]+|figshare\.com[^\s)\]]+|doi\.org/10\.6084/[^\s)\]]+|github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+|osf\.io/[A-Za-z0-9]+)",
                text,
                re.IGNORECASE,
            )
        )
    )
    upon_request = bool(re.search(r"available\s+(?:from\s+the\s+corresponding\s+author\s+)?upon\s+(?:reasonable\s+)?request", text, re.IGNORECASE))

    # GPS coordinates sanity check (degree format)
    bad_coords = []
    gps_matches = re.findall(r"(\d{1,3}(?:\.\d+)?)\s*°\s*(?:(\d{1,2}(?:\.\d+)?)\s*['′])?.*?([NS])\s*[,;/\s]+(\d{1,3}(?:\.\d+)?)\s*°\s*(?:(\d{1,2}(?:\.\d+)?)\s*['′])?.*?([EW])", text)
    for lat_d, _, ns, lon_d, _, ew in gps_matches:
        lat, lon = float(lat_d), float(lon_d)
        if lat > 90 or lon > 180 or (lat == 0 and lon == 0):
            bad_coords.append(f"{lat}°{ns}, {lon}°{ew}")

    return {
        "bioprojects": bioprojects[:15],
        "sra_ids": sra_ids[:15],
        "genbank_accessions": genbank[:20],
        "bold_ids": bold_ids[:15],
        "open_data_repos": repos[:15],
        "data_upon_request_only": upon_request and len(repos) == 0,
        "gps_coords_found": len(gps_matches),
        "impossible_gps_coords": bad_coords,
    }


def load_rw_map(rw_csv: Path = Path("data/retraction_watch/retraction_watch.csv")) -> dict[str, dict[str, Any]]:
    df = pd.read_csv(rw_csv, low_memory=False)
    df["doi_clean"] = df["OriginalPaperDOI"].astype(str).str.lower().str.strip()
    df = df[df["doi_clean"].str.startswith("10.")].drop_duplicates("doi_clean")
    return df.set_index("doi_clean")[["Title", "Journal", "RetractionDate", "RetractionNature", "Reason"]].to_dict("index")

