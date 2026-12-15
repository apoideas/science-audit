"""Build self-contained, GitHub-ready, third-party AI-verifiable Level 3 Case Dossiers!

For every apparent Level 3 misconduct paper in an audit cohort, generates:
  audits/<audit_slug>/l3_cases/<rank>_<slug>/
    - evidence.json      (strict machine-readable schema for third-party AI agents: DOI, title, authors, journal,
                          journal prestige, citation rank, 4-source grants + verbatim funding text, Tier 0 v4
                          deterministic hits, claim-by-claim forensic proofs, verbatim quotes, verification checklist)
    - case_dossier.md    (straightforward layman-digestible walkthrough + Grants & Funding table + exact technical
                          evidence + copy-paste third-party AI agent verification prompt)
    - verify.py          (optional standalone deterministic verification script if registered for this DOI)
    - evidence_crop.png  (optional fair-use cropped annotated evidence panel if visual duplication exists)
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from pathlib import Path
from typing import Any


def slugify(doi: str, journal: str, year: int) -> str:
    j = re.sub(r"[^a-z0-9]+", "_", (journal or "journal").lower()).strip("_")[:22]
    tail = re.sub(r"[^a-z0-9]+", "_", doi.split("/")[-1].lower()).strip("_")[:24]
    return f"{j}_{year}_{tail}"


def _format_grants_md(ginfo: dict[str, Any]) -> str:
    lines: list[str] = []
    sf = ginfo.get("structured_funders") or []
    if sf:
        lines.append("| Funder / Agency | Grant / Award IDs | Verification Source(s) |")
        lines.append("|---|---|---|")
        for f in sf:
            awards = ", ".join(f"`{a}`" for a in (f.get("award_ids") or [])) or "*(Award ID not indexed in API)*"
            srcs = ", ".join(f.get("sources") or [])
            lines.append(f"| {f.get('funder_name', 'Unknown')} | {awards} | {srcs} |")
    else:
        lines.append("*No structured funder records returned by OpenAlex, CrossRef, or Europe PMC.*")

    ft_ids = ginfo.get("fulltext_extracted_grant_ids") or []
    if ft_ids:
        lines.append("")
        lines.append("**Grant IDs parsed directly from manuscript PDF:** " + ", ".join(f"`{x}`" for x in ft_ids))

    exc = (ginfo.get("fulltext_funding_excerpt") or "").strip()
    if exc:
        clean_exc = re.sub(r"\s+", " ", exc)[:1400]
        lines.append("")
        lines.append("**Verbatim Funding / Acknowledgements Excerpt from Manuscript:**")
        lines.append(f"> {clean_exc}")
    return "\n".join(lines)


def build_case_dossiers(
    audit_name: str,
    audit_title: str,
    l3_records: list[dict[str, Any]],
    out_audit_dir: Path,
    custom_verifiers: dict[str, str] | None = None,
    custom_images: dict[str, Path] | None = None,
) -> list[dict[str, Any]]:
    cases_root = out_audit_dir / "l3_cases"
    cases_root.mkdir(parents=True, exist_ok=True)
    custom_verifiers = custom_verifiers or {}
    custom_images = custom_images or {}

    index_entries: list[dict[str, Any]] = []

    for idx, rec in enumerate(sorted(l3_records, key=lambda r: int(r.get("citation_rank") or 99999)), 1):
        doi = (rec.get("doi") or "").lower().strip()
        title = rec.get("title") or rec.get("paper_title") or "(Untitled)"
        journal = rec.get("journal") or "Unknown"
        year = int(rec.get("publication_year") or 0)
        cits = int(rec.get("cited_by_count") or 0)
        rank = rec.get("citation_rank")
        ginfo = rec.get("grants_info") or {}
        findings = rec.get("confirmed_findings") or []
        t0_flags = rec.get("tier0_flags") or []
        case_slug = f"{idx:02d}_rank{rank or 'NA'}_{slugify(doi, journal, year)}"
        cdir = cases_root / case_slug
        cdir.mkdir(parents=True, exist_ok=True)

        # Optional deterministic verification script
        has_verify_py = False
        if doi in custom_verifiers:
            vpath = cdir / "verify.py"
            vpath.write_text(custom_verifiers[doi], encoding="utf-8")
            has_verify_py = True

        # Optional fair-use cropped evidence panel
        has_img = False
        if doi in custom_images and custom_images[doi].exists():
            shutil.copy2(custom_images[doi], cdir / "evidence_crop.png")
            has_img = True

        # Build strict machine-readable evidence.json for third-party AI agents
        evidence_obj: dict[str, Any] = {
            "schema_version": "ento-audit-v3-case-1.0",
            "audit_cohort": audit_name,
            "case_id": case_slug,
            "paper": {
                "title": title,
                "doi": doi,
                "doi_url": f"https://doi.org/{doi}" if doi.startswith("10.") else "",
                "journal": journal,
                "publication_year": year,
                "cited_by_count": cits,
                "citation_rank_in_cohort": rank,
                "journal_prestige": {
                    "openalex_2yr_mean_citedness": rec.get("journal_2yr_citedness"),
                    "openalex_h_index": rec.get("journal_h_index"),
                    "publisher": rec.get("journal_publisher") or "",
                },
                "authors_preview": ginfo.get("authors_preview") or [],
            },
            "funding_and_grants": {
                "summary": ginfo.get("grants_summary_line") or "Not disclosed",
                "structured_funders": ginfo.get("structured_funders") or [],
                "fulltext_extracted_grant_ids": ginfo.get("fulltext_extracted_grant_ids") or [],
                "fulltext_funding_excerpt": ginfo.get("fulltext_funding_excerpt") or "",
            },
            "verdict": {
                "final_triage_tier": rec.get("final_triage_tier"),
                "final_evidence_level": rec.get("final_evidence_level"),
                "adjudication_stage": rec.get("adjudicated_by") or rec.get("adjudication_stage") or "",
                "executive_summary": rec.get("executive_summary") or "",
                "disclaimer": (
                    "Apparent Level 3 misconduct indicators are objective forensic anomalies (mathematical impossibilities, "
                    "spreadsheet formula overrides, post-export cell splicing, or image reuse) documented for transparent "
                    "independent review; formal determinations of research misconduct rest solely with journals and institutions."
                ),
            },
            "tier0_deterministic_flags": t0_flags,
            "confirmed_forensic_findings": findings,
            "refuted_false_positives": rec.get("refuted_false_positives") or [],
            "reproducibility_artifacts": {
                "has_verify_py": has_verify_py,
                "verify_command": f"uv run audits/{audit_name}/l3_cases/{case_slug}/verify.py" if has_verify_py else None,
                "has_evidence_crop_png": has_img,
            },
            "third_party_ai_verification_protocol": [
                f"1. Independently retrieve the open-access full text and all supplementary files for DOI {doi} (https://doi.org/{doi}).",
                "2. Locate each exact table, figure, or supplementary sheet cited under `confirmed_forensic_findings[].location`.",
                "3. Verify each verbatim quote (`verbatim_quote`) directly against the published PDF or Excel Source Data.",
                "4. Recompute every reported discrepancy (e.g., ANOVA F-statistics, (SD/SE)^2 sample sizes, correlation matrix eigenvalues, Excel formulas, or visual crop comparisons) using Python/SciPy without relying on our prose.",
                "5. Independently verify all grant/funder entries against CrossRef, OpenAlex, Europe PMC, and the PDF Acknowledgements/Funding section.",
                "6. Classify each claim as CONFIRMED, PARTIALLY_CONFIRMED, or REFUTED with your own numerical/visual proof.",
            ],
        }
        ev_bytes = json.dumps(evidence_obj, indent=2, ensure_ascii=False).encode("utf-8")
        evidence_obj["evidence_sha256"] = hashlib.sha256(ev_bytes).hexdigest()
        (cdir / "evidence.json").write_text(json.dumps(evidence_obj, indent=2, ensure_ascii=False), encoding="utf-8")

        # Build straightforward, layman-digestible + rigorously documented case_dossier.md
        md: list[str] = [
            f"# Case {idx:02d}: {title}",
            "",
            f"- **Audit Cohort:** {audit_title}",
            f"- **Journal & Year:** *{journal}* ({year})",
            f"- **Impact:** **{cits:,} citations** (Rank **#{rank}** in cohort)",
            f"- **DOI:** [{doi}](https://doi.org/{doi})",
            f"- **Journal Prestige (OpenAlex):** 2-Year Mean Citedness = `{rec.get('journal_2yr_citedness')}` | `h-index` = `{rec.get('journal_h_index')}`",
            f"- **Classification:** `Level 3 — Apparent Misconduct Indicator` *(forensic anomaly documented for independent verification; formal misconduct findings rest with journals/institutions)*",
            "",
            "---",
            "",
            "## 1. Plain-English Summary (No Jargon)",
            "",
            rec.get("executive_summary") or "(See detailed findings below.)",
            "",
        ]
        if has_img:
            md.extend([
                "### Visual Evidence Comparison",
                "![Forensic evidence comparison](evidence_crop.png)",
                "",
            ])

        md.extend([
            "---",
            "",
            "## 2. Research Funding & Grants Supporting This Paper",
            "",
            _format_grants_md(ginfo),
            "",
            "---",
            "",
            "## 3. Claim-by-Claim Forensic Evidence (Layman + Technical)",
            "",
        ])

        for fi, cf in enumerate(findings, 1):
            sev = cf.get("severity", 3)
            badge = "Level 3 (Apparent Misconduct Indicator)" if sev == 3 else ("Level 2 (Serious Analytical Error)" if sev == 2 else "Note")
            md.extend([
                f"### Finding {fi}: {cf.get('headline', 'Forensic Anomaly')}",
                f"- **Severity:** {badge}",
                f"- **Domain:** `{cf.get('domain', 'forensics')}`",
                f"- **Exact Location in Paper:** `{cf.get('location', 'See quote')}`",
                f"- **How We Checked It:** {cf.get('verification_method', 'Independent arithmetic/source-file verification')}",
                "",
                f"**Plain-English Explanation of the Method:**  \n{cf.get('plain_english_method_explainer', '')}",
                "",
                f"**What the Paper Claimed:**  \n{cf.get('what_they_claimed', '')}",
                "",
                f"**Why the Numbers / Images Break:**  \n{cf.get('why_it_breaks', '')}",
                "",
                f"**What This Violation Implies:**  \n{cf.get('what_violation_implies', '')}",
                "",
                f"**Honest Error vs. Apparent Misconduct:**  \n{cf.get('honest_error_vs_misconduct', '')}",
                "",
                f"**Verbatim Quote / Table Excerpt:**",
                f"> {cf.get('verbatim_quote', '')}",
                "",
            ])

        if t0_flags:
            md.extend([
                "---",
                "",
                "## 4. Automated Deterministic Triggers (Tier 0 v4)",
                "",
                "- " + "\n- ".join(f"`{fl}`" for fl in t0_flags),
                "",
            ])

        md.extend([
            "---",
            "",
            "## 5. Independent Third-Party Verification (For Human Reviewers & AI Agents)",
            "",
            "All structured metadata, verbatim quotes, exact table/figure coordinates, and grant records for this case are packaged in [`evidence.json`](evidence.json).",
            "",
        ])
        if has_verify_py:
            md.extend([
                "### One-Command Deterministic Reproduction",
                "```bash",
                f"uv run audits/{audit_name}/l3_cases/{case_slug}/verify.py",
                "```",
                "",
            ])
        md.extend([
            "### Prompt for Independent Third-Party AI Agent Review",
            "```text",
            f"Independently audit our forensic claims for DOI {doi} (\"{title}\", {journal}, {year}).",
            "1. Read `evidence.json` in this folder and download the original open-access PDF and supplementary files from the publisher/PMC.",
            "2. Check each `confirmed_forensic_findings` entry by verifying the exact `verbatim_quote` at `location` and recomputing every statistic, matrix eigenvalue, sample size, Excel formula, or image crop independently in Python.",
            "3. Verify all listed grants in `funding_and_grants` against the paper's Funding/Acknowledgements section and CrossRef/OpenAlex.",
            "4. Report CONFIRMED / PARTIALLY_CONFIRMED / REFUTED for each claim with your own exact numerical or visual proof.",
            "```",
            "",
        ])

        (cdir / "case_dossier.md").write_text("\n".join(md), encoding="utf-8")

        index_entries.append({
            "case_number": idx,
            "case_slug": case_slug,
            "dossier_md": f"l3_cases/{case_slug}/case_dossier.md",
            "evidence_json": f"l3_cases/{case_slug}/evidence.json",
            "has_verify_py": has_verify_py,
            "has_evidence_crop_png": has_img,
            "doi": doi,
            "title": title,
            "journal": journal,
            "publication_year": year,
            "cited_by_count": cits,
            "citation_rank": rank,
            "grants_summary": ginfo.get("grants_summary_line") or "",
            "headline": findings[0].get("headline") if findings else "",
        })

    (cases_root / "INDEX.json").write_text(json.dumps(index_entries, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Generated {len(index_entries)} third-party AI-verifiable L3 case dossiers in {cases_root}")
    return index_entries
