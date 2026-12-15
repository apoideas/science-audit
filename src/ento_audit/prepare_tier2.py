"""Prepare replacement 2025 empirical paper E06R (Nature Plants 2025) and run exact Python math checks for Tier 2."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

from ento_audit.checks.stats_forensics import analyze_paper_stats
from ento_audit.checks.text_and_bio_forensics import (
    check_cited_retractions,
    load_rw_map,
    load_tortured_phrases,
    scan_bio_and_reproducibility,
    scan_tortured_phrases,
)


def main() -> None:
    # 1. Prepare E06R (10.1038/s41477-025-01987-x - Nature Plants 2025)
    e06r_dir = Path("data/papers/10.1038_s41477-025-01987-x/processed")
    txt = (e06r_dir / "main.txt").read_text(encoding="utf-8", errors="ignore")
    trimmed = txt[:62_000] + ("\n\n[... TRUNCATED ...]\n\n" + txt[-8_000:] if len(txt) > 70_000 else "")
    out_txt = Path("data/tier1_inputs/E06R_blinded.txt")
    out_txt.write_text(trimmed, encoding="utf-8")

    rw_map = load_rw_map()
    tortured = load_tortured_phrases()
    e06r_pkt = {
        "paper_id": "E06R",
        "doi": "10.1038/s41477-025-01987-x",
        "publication_year": 2025,
        "journal": "Nature Plants",
        "title": "Herbivory-induced green leaf volatiles increase plant performance through jasmonate-dependent and independent pathways",
        "statcheck": analyze_paper_stats(txt),
        "tortured_phrases": scan_tortured_phrases(txt, tortured),
        "cited_retractions": check_cited_retractions(txt, "10.1038/s41477-025-01987-x", rw_map),
        "bio_repro": scan_bio_and_reproducibility(txt),
        "blinded_text_path": str(out_txt.resolve()),
        "processed_dir": str(e06r_dir.resolve()),
    }
    Path("data/tier1_inputs/E06R_tier0_packet.json").write_text(json.dumps(e06r_pkt, indent=2), encoding="utf-8")

    # 2. Exact mathematical proofs for Tier 2 verification
    proofs: dict[str, dict] = {}

    # E03: 2x2 Yates Chi-square on percentages
    e03_checks = []
    for a, b, rep_chi2 in [(13, 10, 0.20), (31, 23, 1.24), (9, 6, 0.29)]:
        chi2, p, _, _ = stats.chi2_contingency([[a, 100 - a], [b, 100 - b]], correction=True)
        e03_checks.append({"a_pct": a, "b_pct": b, "reported_chi2": rep_chi2, "recalc_2x2_yates_chi2": round(float(chi2), 4), "recalc_p": round(float(p), 4)})
    proofs["E03"] = {"yates_2x2_percentage_proof": e03_checks, "visual_copymove_check": "Visual inspection of E03_copymove_main_img3.png confirmed SIFT matched repeated text labels ('Unbleached', 'Bleached', 'L', 'PE') and SEM footers, NOT duplicated SEM micrographs (False Positive dismissed)."}

    # E04: SIMMAP posterior probability check
    proofs["E04"] = {"s11_trailing_digit_check": "Verified 41559_2023_2041_MOESM3_ESM.xlsx::S11 column Unnamed: 2 is SIMMAP maximum posterior probability (0.79-0.999); clustering on trailing digit 9 is completely expected for high-confidence Bayesian posterior probabilities (False Positive dismissed)."}

    # E07: 39 mites GRIM check
    proofs["E07"] = {
        "mites_grim_check": {
            "methods_counts": "16 perished / 23 surviving (N=39)",
            "exact_16_of_39_pct": round(100 * 16 / 39, 2),
            "nearest_integers_to_46_8_pct": {"18/39": round(100 * 18 / 39, 2), "19/39": round(100 * 19 / 39, 2)},
            "grim_impossible_for_N39": True,
        }
    }

    # E11: Visual check of main_img12.png
    proofs["E11"] = {"visual_copymove_check": "Visual inspection of E11_copymove_main_img12.png confirmed SIFT matched the repeated text word 'cocoon' between callout labels 'Eclosed cocoon' and 'Intact cocoon' (False Positive dismissed)."}

    # E14: Source Data Fig. 3f recalculation + Water droplet NCC check + visual checks
    df14 = pd.read_excel("data/papers/10.1038_s41467-026-72502-9/41467_2026_72502_MOESM4_ESM.xlsx", sheet_name="Fig.3")
    fig3f_recalc = []
    rep_map = {"30min": "8.07e-4", "60min": "6.14e-3", "90min": "1.57e-3", "120min": "5.15e-1 (**)", "150min": "6.28e-4", "180min": "1.18e-3"}
    for r in range(23, 29):
        tp = str(df14.iloc[r, 1]).strip()
        wt = pd.to_numeric(df14.iloc[r, 2:12], errors="coerce").dropna().values
        tr = pd.to_numeric(df14.iloc[r, 12:22], errors="coerce").dropna().values
        _, p_eq = stats.ttest_ind(wt, tr, equal_var=True)
        fig3f_recalc.append({"time": tp, "n_wt": int(len(wt)), "n_tr": int(len(tr)), "recalc_student_p": f"{p_eq:.3e}", "reported_on_fig3f": rep_map.get(tp)})
    proofs["E14"] = {
        "fig3f_source_data_recalc": fig3f_recalc,
        "visual_sift_refutation": "Visual inspection of E14_copymove_main_img3.png and E14_copymove_main_img4.png proved SIFT matched repeated text labels ('7%Tween40/80', '0.33 g/L Farnesal nanoemulsion'). Template-matching NCC on Water sessile droplets across 0-120s is uniformly 0.963-0.990 (stationary goniometer droplet, NOT copy-paste fraud). However, visual inspection DID confirm two objective figure errors in Fig. 3: (1) 120min prints p = 5.15x10^-1 (0.515) alongside '**' when actual Source Data p = 5.148x10^-3 (100x exponent typo), and (2) Fig. 3g whole-aphid zoom photos have impossible nanometer scale bars ('409.9 nm' and '387.9 nm' for ~1-2 mm aphids, off by >=1,000x).",
    }

    # E15: GRIM check on 2.70 at n=21 and n=36
    proofs["E15"] = {
        "grim_check_2_70": {
            "n21_bounds": [round(56 / 21, 4), round(57 / 21, 4)],
            "n36_bounds": [round(97 / 36, 4), round(98 / 36, 4)],
            "note": "Must check Methods for whether observations were daily (24h integer days -> GRIM fails!) or sub-daily (e.g., 12h/6h checks -> GRIM valid).",
        }
    }

    # C01: Visual SIFT confirmation + Duncan t-test check
    # IL10: 38.92 +/- 2.44 vs 38.87 +/- 2.33 (n=6)
    se_diff = float(np.sqrt(2.44**2 + 2.33**2))
    t_il10 = (38.92 - 38.87) / se_diff
    p_il10 = float(2 * stats.t.sf(abs(t_il10), 10))
    proofs["C01"] = {
        "visual_histology_duplication_confirmed": "Visual inspection of C01_copymove_main_img6.png confirmed unmistakable pixel-level duplication between histology Panel (d) and Panel (h) (24 coherent SIFT RANSAC inliers across identical hepatic sinusoidal architecture representing different treatment groups).",
        "il10_impossible_posthoc": {"m1": "38.92±2.44", "m2": "38.87±2.33", "n": 6, "approx_t": round(t_il10, 4), "approx_p": round(p_il10, 4), "reported": "different Duncan letters b vs c (P<0.05)"},
    }

    Path("reports/tier2_math_proofs.json").write_text(json.dumps(proofs, indent=2), encoding="utf-8")
    print("Prepared E06R packet and saved reports/tier2_math_proofs.json")


if __name__ == "__main__":
    main()
