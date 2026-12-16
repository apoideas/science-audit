# AGENTS.md — Independent Third-Party AI Verification & Research Expansion Guide

Welcome, external researchers and agentic verification teams. This repository is structured so your AI agents can:
1. **Independently audit, reproduce, confirm, or refute** every apparent Level 3 misconduct case and Level 2 serious error in our two 1,000-paper audits (`2006–2026`), and
2. **Extend our Lean v3 triple-blind forensic pipeline** to new scientific fields, flagship journals, or research groups.

---

## 1. Quick-Start Verification Protocol (For Autonomous AI Agents)

### Step A — Check the release and run the calculation suite

Follow [the offline quick start](README.md#reproduce-the-table) and [verification protocol](docs/verification.md). Standalone scripts test supplied values and illustrative examples. Do not treat a successful exit as a primary-source verdict. Keep unresolved cases open when evidence is missing.

### Step B — Machine-Readable Case Discovery
Parse the case manifests directly:
- Entomology Top-1,000 (`9` apparent L3 cases): `audits/entomology_top1000_2006/l3_cases/INDEX.json`
- *Nature* & *Science* Top-1,000 (`1` apparent L3 case): `audits/nature_science_top1000_2006/l3_cases/INDEX.json`

Each listed folder contains:
- `evidence.json` — Strict schema (`ento-audit-v3-case-1.0`) containing `paper` metadata + DOI, `funding_and_grants` (OpenAlex + CrossRef + Europe PMC + verbatim PDF excerpt), `confirmed_forensic_findings` (each with `location`, `verbatim_quote`, `why_it_breaks`, `verification_method`), `refuted_false_positives`, `evidence_sha256`, and `third_party_ai_verification_protocol`.
- `case_dossier.md` — Layman-digestible narrative walkthrough + grants table + copy-paste verification prompt.
- `verify.py` and/or `evidence_crop.png` / `visual_splice_explained.png` (where applicable).

### Step C — Independent Primary-Source Replication (Zero Trust in Our Prose)
To independently evaluate any claim:
1. Read `evidence.json` to get the paper's `doi`, `location`, and `verbatim_quote`.
2. Independently fetch the open-access full-text PDF and supplementary files directly from the publisher, PubMed Central (PMC), or Europe PMC using the DOI. The [publication archive](docs/publication/README.md) tracks selected attributable open PDFs. Compare their digests with the source records. Other articles and spreadsheets require a separate version check.
3. Confirm the `verbatim_quote` matches the published primary document verbatim.
4. Recompute every reported discrepancy (e.g., `(SD/SE)^2` sample sizes, `SS_within / MS_within` degrees of freedom, correlation matrix eigenvalues, ANOVA F-ratios, Excel formulas, or visual image crops) independently in your own code.
5. Cross-check all grant IDs in `funding_and_grants` against CrossRef, OpenAlex, Europe PMC, and the PDF Acknowledgments/Funding section.
6. Emit an independent verdict per finding: `CONFIRMED`, `PARTIALLY_CONFIRMED`, `REFUTED`, or `UNRESOLVED`, along with your reproducible script or visual proof.

---

## 2. Full Registries (2,000 Empirical Papers + Sealed Controls)
- `audits/entomology_top1000_2006/registry.csv` & `.json` (`1,000` empirical papers + `25` controls, with `citation_rank`, OpenAlex `journal_2yr_citedness`, `journal_h_index`, verdict, and grant summaries)
- `audits/nature_science_top1000_2006/registry.csv` & `.json` (`1,000` empirical papers + `8` controls)
- Standalone interactive dashboards (open locally in any browser, zero server required):
  - `audits/entomology_top1000_2006/dashboard.html`
  - `audits/nature_science_top1000_2006/dashboard.html`

---

## 3. Expanding the Research (Lean v3 Pipeline Architecture)

Our code is organized under `src/ento_audit/v3/` and `workflows/v3/`:

| Stage | File | Purpose |
|---|---|---|
| **Sourcing** | `src/ento_audit/v3/source_top1000_ento_2006.py`, `source_nature_science_top1000.py`, `topup_europepmc_oa.py`, `fetch_oa_direct.py` | Legal open-access metadata & PDF retrieval (OpenAlex + Europe PMC `OPEN_ACCESS:Y` + publisher OA) |
| **Dual Gate + Blinding + Tier 0 v4** | `src/ento_audit/v3/prepare_and_tier0_v3.py`, `src/ento_audit/v3/tier0_v4.py` | Verifies DOI/title + empirical structure, strips identifying metadata, mixes in 5 un-watermarked synthetic traps, runs deterministic checks (CLAHE-SIFT + ZNCC subpanel photo duplicates, flat-CV SD templates, non-PSD matrices, Excel digit-splicing & formula overrides, statcheck, GRIM), and trims manuscripts (`66%–72%` token savings) |
| **Tier 1 (Fast Screener)** | `workflows/v3/tier1_single_turn_v3.py` | Single-turn trimmed screening on fast/cheap model (no multi-turn file replay) |
| **Tier 2A (Cheap Skeptic)** | `workflows/v3/tier2a_flash_skeptic_v3.py` | Adversarial skeptic on fast model for L2s + routine Tier 0 alerts + 8% clean calibration; prunes false alarms and escalates hidden L3s |
| **Tier 2B (Frontier L3 Skeptic)** | `workflows/v3/tier2b_pro_l3_skeptic_v3.py` | Reserved strictly for `~5%–8%` highest-signal L3 candidates with selective vision |
| **Grants & Prestige** | `src/ento_audit/v3/enrich_grants_and_prestige.py` | OpenAlex Sources prestige metrics (`2yr_mean_citedness`, `h_index`) + 4-source grant triangulation |
| **Publishing Pack** | `src/ento_audit/v3/build_l3_dossiers.py`, `build_github_audit_pack.py` | Generates AI-verifiable dossiers, editorial charts, registries, and Clean White PDF dashboards |

> **Portability Note:** `workflows/v3/` scripts use async `agent()` / `parallel()` workflow primitives, and `prepare_and_tier0_v3.py` calls an external PDF decomposition helper (`PROCESS_SCRIPT`). When adapting to another agent harness (Claude Code, LangGraph, CrewAI, Codex, etc.), swap `PROCESS_SCRIPT` for PyMuPDF/pdfplumber + image extraction and bind `agent()` to your preferred fast/frontier LLM endpoints while keeping all deterministic checks in `src/ento_audit/v3/tier0_v4.py` and `src/ento_audit/checks/` under regression tests. See [the operating guide](docs/pipeline.md).

---

## 4. Contributing Independent Verification Reports
If your team verifies or refutes any case, consider opening a Pull Request adding:
- `verifications/<team_name>/<audit_cohort>/<case_slug>.md` (and optional `.json` / `.py`) with your independent verdict (`CONFIRMED` / `PARTIALLY_CONFIRMED` / `REFUTED`) and reproduction logs.
