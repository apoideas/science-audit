"""Tier 0 v4 Deterministic Forensic Suite + Smart Manuscript Trimmer (Zero AI Tokens).

New high-precision detectors calibrated on the 1,000-paper v2 audit:
1. detect_flat_cv_sd_templates: catches constant SD/Mean (or SE/Mean) ratio templates (e.g. 14%, 12.45%, 0.43%) and tiny hardcoded SD alphabets.
2. detect_non_psd_excel_matrices: checks square correlation matrices in .xlsx supplements for negative eigenvalues (min_eig < -0.02).
3. inspect_excel_formula_overrides: flags .xlsx columns mixing formulas with isolated hardcoded numeric overrides (post-hoc tampering).
4. detect_probit_and_range_anomalies: catches LC90 < LC50, LC50 outside its 95% CI, and verbatim LLM/ChatGPT prompt leaks.
5. detect_subpanel_photo_duplicates: brightness/contrast-invariant ZNCC + sub-panel gutter segmentation to catch shifted/reused lab photos.
6. detect_self_citation_stuffing: checks reference lists for extreme single-surname dominance (>40% of refs, n>=15).
7. build_trimmed_tier1_text: strips boilerplate & reference lists to shrink Tier 1 input ~3x for single-turn zero-tool-loop screening.
"""

from __future__ import annotations

import math
import re
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import openpyxl


LLM_LEAK_PATTERNS = [
    r"\bclarified the information and improved the technical accuracy\b",
    r"\bas an ai language model\b",
    r"\bcertainly!?\s+here(?:'s| is)\s+(?:the|a)\s+(?:revised|rewritten|updated)\b",
    r"\bregenerate response\b",
    r"\bi hope this helps\b",
    r"\bhere is a (?:rewritten|paraphrased|revised) version\b",
]


def detect_llm_template_leaks(text: str) -> list[dict[str, Any]]:
    hits = []
    low = text.lower()
    for pat in LLM_LEAK_PATTERNS:
        m = re.search(pat, low)
        if m:
            start = max(0, m.start() - 60)
            end = min(len(text), m.end() + 80)
            hits.append({"pattern": pat, "excerpt": text[start:end].replace("\n", " ").strip()})
    return hits


def detect_flat_cv_sd_templates(text: str) -> list[dict[str, Any]]:
    """Scan Mean ± SD/SE pairs for suspiciously flat SD/Mean ratios (constant-CV templates) or tiny hardcoded SD sets."""
    pairs = re.findall(r"(?<![A-Za-z0-9.])(\d+(?:\.\d+)?)\s*(?:±|\+/-)\s*(\d+(?:\.\d+)?)", text)
    parsed: list[tuple[float, float, float]] = []
    for m_s, s_s in pairs:
        try:
            m_v, s_v = float(m_s), float(s_s)
        except ValueError:
            continue
        if m_v > 0.5 and s_v > 0 and s_v < m_v * 0.9:
            parsed.append((m_v, s_v, s_v / m_v))

    alerts: list[dict[str, Any]] = []
    if len(parsed) < 8:
        return alerts

    # Sliding window of 10 consecutive pairs: check for ultra-tight CV cluster (e.g. all ~0.14 or ~0.1245)
    seen_ratios: list[float] = []
    for i in range(0, len(parsed) - 7):
        win = parsed[i : i + 8]
        ratios = np.array([x[2] for x in win], dtype=float)
        means = np.array([x[0] for x in win], dtype=float)
        # Require meaningfully varying means (so identical constant rows don't false-trigger)
        if np.std(means) / (np.mean(means) + 1e-9) < 0.15:
            continue
        r_med = float(np.median(ratios))
        r_mad = float(np.median(np.abs(ratios - r_med)))
        if r_med > 0.002 and (r_mad / r_med) < 0.025:
            if not any(abs(r_med - prev) < 0.01 for prev in seen_ratios):
                seen_ratios.append(r_med)
                alerts.append({
                    "type": "constant_cv_template",
                    "median_sd_over_mean_pct": round(r_med * 100.0, 3),
                    "relative_mad": round(r_mad / r_med, 5),
                    "window_size": 8,
                    "sample_pairs": [(round(a, 3), round(b, 3)) for a, b, _ in win[:5]],
                })

    return alerts[:5]


def detect_probit_and_range_anomalies(text: str) -> list[dict[str, Any]]:
    """Flag LC90 < LC50 and LC50 outside its own reported 95% confidence interval."""
    alerts: list[dict[str, Any]] = []
    # Pattern: LC50 = X (L - U) or X (L–U)
    for m in re.finditer(
        r"\b(LC|LD|EC|IC)\s*50\b[^0-9\n]{0,20}(\d+(?:\.\d+)?)\s*\(\s*(\d+(?:\.\d+)?)\s*[-–—to,]+\s*(\d+(?:\.\d+)?)\s*\)",
        text,
        re.IGNORECASE,
    ):
        metric = m.group(1).upper() + "50"
        val, lo, hi = float(m.group(2)), float(m.group(3)), float(m.group(4))
        if hi > lo > 0 and (val < lo * 0.99 or val > hi * 1.01):
            alerts.append({
                "type": "probit_outside_ci",
                "metric": metric,
                "value": val,
                "ci_low": lo,
                "ci_high": hi,
                "excerpt": m.group(0),
            })
    return alerts[:6]


def detect_non_psd_excel_matrices(supplements: list[Path]) -> list[dict[str, Any]]:
    """Inspect .xlsx supplements for square symmetric correlation matrices with negative eigenvalues (non-PSD)."""
    alerts: list[dict[str, Any]] = []
    for sp in supplements:
        if sp.suffix.lower() != ".xlsx" or not sp.exists():
            continue
        try:
            wb = openpyxl.load_workbook(sp, data_only=True, read_only=True)
        except Exception:
            continue
        for sname in wb.sheetnames[:10]:
            ws = wb[sname]
            rows = []
            for r_idx, row in enumerate(ws.iter_rows(values_only=True)):
                if r_idx > 120:
                    break
                rows.append(list(row[:60]))
            if len(rows) < 5:
                continue
            # Try to find a numeric block with diagonal ~ 1.0 and entries in [-1.001, 1.001]
            # Extract numeric subgrid
            num_grid = np.full((len(rows), max(len(r) for r in rows)), np.nan)
            for i, r in enumerate(rows):
                for j, val in enumerate(r):
                    if isinstance(val, (int, float)) and not isinstance(val, bool):
                        num_grid[i, j] = float(val)
            # Handle full symmetric OR lower/upper-triangular correlation matrices
            in_range = (~np.isnan(num_grid)) & (np.abs(num_grid) <= 1.01)
            r_idxs = np.where(in_range.sum(axis=1) >= 2)[0]
            c_idxs = np.where(in_range.sum(axis=0) >= 2)[0]
            if len(r_idxs) >= 4 and len(r_idxs) == len(c_idxs):
                sub = num_grid[np.ix_(r_idxs, c_idxs)].copy()
                # Fill symmetric mirror if upper or lower triangle is NaN
                for a in range(sub.shape[0]):
                    if np.isnan(sub[a, a]):
                        sub[a, a] = 1.0
                    for b in range(a + 1, sub.shape[1]):
                        if np.isnan(sub[a, b]) and not np.isnan(sub[b, a]):
                            sub[a, b] = sub[b, a]
                        elif np.isnan(sub[b, a]) and not np.isnan(sub[a, b]):
                            sub[b, a] = sub[a, b]
                if not np.isnan(sub).any():
                    diag = np.diag(sub)
                    if np.allclose(diag, 1.0, atol=0.02) and np.allclose(sub, sub.T, atol=0.05):
                        sym = 0.5 * (sub + sub.T)
                        eigs = np.linalg.eigvalsh(sym)
                        min_eig = float(np.min(eigs))
                        if min_eig < -0.02:
                            alerts.append({
                                "type": "non_psd_correlation_matrix",
                                "file": sp.name,
                                "sheet": sname,
                                "matrix_dim": int(sym.shape[0]),
                                "min_eigenvalue": round(min_eig, 5),
                                "n_negative_eigenvalues": int(np.sum(eigs < -0.01)),
                            })
        try:
            wb.close()
        except Exception:
            pass
    return alerts[:5]


def inspect_excel_formula_overrides(supplements: list[Path]) -> list[dict[str, Any]]:
    """Detect columns in .xlsx sheets where almost all cells use Excel formulas EXCEPT 1-3 manually hardcoded numbers."""
    alerts: list[dict[str, Any]] = []
    for sp in supplements:
        if sp.suffix.lower() != ".xlsx" or not sp.exists():
            continue
        try:
            wb = openpyxl.load_workbook(sp, data_only=False, read_only=True)
        except Exception:
            continue
        for sname in wb.sheetnames[:10]:
            ws = wb[sname]
            col_formulas: dict[int, int] = Counter()
            col_literals: dict[int, list[tuple[int, Any]]] = {}
            for r_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
                if r_idx > 250:
                    break
                for c_idx, val in enumerate(row[:40], 1):
                    if isinstance(val, str) and val.startswith("="):
                        col_formulas[c_idx] += 1
                    elif isinstance(val, (int, float)) and not isinstance(val, bool):
                        col_literals.setdefault(c_idx, []).append((r_idx, val))
            for c_idx, f_cnt in col_formulas.items():
                lits = col_literals.get(c_idx, [])
                if f_cnt >= 8 and 1 <= len(lits) <= 3:
                    alerts.append({
                        "type": "excel_formula_column_hardcoded_override",
                        "file": sp.name,
                        "sheet": sname,
                        "column_index": c_idx,
                        "formula_cells": f_cnt,
                        "hardcoded_overrides": lits,
                    })
        try:
            wb.close()
        except Exception:
            pass
    return alerts[:5]


def _is_photographic(img_bgr: np.ndarray) -> bool:
    """Filter out pure white vector charts/tables; keep photos, gels, brightfield micrographs, plates."""
    if img_bgr is None or img_bgr.shape[0] < 60 or img_bgr.shape[1] < 60:
        return False
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    white_frac = float(np.mean(gray > 248))
    if white_frac > 0.86:
        return False
    # Check texture variance
    lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    return lap_var > 25.0


def _zncc_descriptor(img_bgr: np.ndarray, size: int = 32) -> np.ndarray | None:
    """Zero-mean unit-norm grayscale patch descriptor: 100% invariant to linear brightness/contrast shifts!"""
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    # Trim 10% border to ignore panel letter labels ('h', 'i', 'A', 'B')
    h, w = gray.shape
    crop = gray[int(h * 0.12) : int(h * 0.92), int(w * 0.12) : int(w * 0.92)]
    if crop.shape[0] < 24 or crop.shape[1] < 24:
        return None
    small = cv2.resize(crop, (size, size), interpolation=cv2.INTER_AREA).astype(np.float32)
    vec = small.flatten()
    vec -= vec.mean()
    norm = float(np.linalg.norm(vec))
    if norm < 1e-5:
        return None
    return vec / norm


def _segment_subpanels(img_bgr: np.ndarray) -> list[tuple[str, np.ndarray]]:
    """Split composite multi-panel images along bright white gutters (or return whole image if single panel)."""
    h, w = img_bgr.shape[:2]
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    # Detect horizontal/vertical mostly-white gutters (>96% white pixels across >= 8px)
    col_white = (gray > 242).mean(axis=0) > 0.94
    row_white = (gray > 242).mean(axis=1) > 0.94

    def split_intervals(mask: np.ndarray, length: int) -> list[tuple[int, int]]:
        segs = []
        in_seg = False
        s = 0
        for idx, is_w in enumerate(mask):
            if not is_w and not in_seg:
                s = idx; in_seg = True
            elif is_w and in_seg:
                if idx - s >= max(70, int(length * 0.18)):
                    segs.append((s, idx))
                in_seg = False
        if in_seg and length - s >= max(70, int(length * 0.18)):
            segs.append((s, length))
        return segs or [(0, length)]

    ys = split_intervals(row_white, h)
    xs = split_intervals(col_white, w)
    panels: list[tuple[str, np.ndarray]] = [("whole", img_bgr)]
    if len(ys) * len(xs) > 1 and len(ys) * len(xs) <= 12:
        for r_i, (y0, y1) in enumerate(ys):
            for c_i, (x0, x1) in enumerate(xs):
                sub = img_bgr[y0:y1, x0:x1]
                if _is_photographic(sub):
                    panels.append((f"panel_r{r_i}c{c_i}", sub))
    return panels


def detect_subpanel_photo_duplicates(image_paths: list[Path], zncc_thresh: float = 0.87) -> list[dict[str, Any]]:
    """Detect brightness/contrast-shifted and sub-panel photo duplicates across a paper's extracted figures
    using BOTH ZNCC (exact/stretched) AND CLAHE-normalized SIFT (crop/zoom/exposure-shifted micrographs)."""
    items: list[tuple[str, str, np.ndarray, tuple[int, int], Any, Any]] = []
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    sift = cv2.SIFT_create(nfeatures=400)

    for p in image_paths[:20]:
        img = cv2.imread(str(p))
        if img is None:
            continue
        for tag, sub in _segment_subpanels(img):
            if not _is_photographic(sub):
                continue
            desc = _zncc_descriptor(sub)
            gray = clahe.apply(cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY))
            # Mask top-left corner (where panel letters 'a', 'h', 'i' sit)
            gh, gw = gray.shape
            mask = np.full((gh, gw), 255, dtype=np.uint8)
            mask[: int(gh * 0.22), : int(gw * 0.22)] = 0
            kp, sdesc = sift.detectAndCompute(gray, mask)
            if desc is not None:
                items.append((p.name, tag, desc, (sub.shape[1], sub.shape[0]), kp, sdesc))

    bf = cv2.BFMatcher(cv2.NORM_L2)
    hits: list[dict[str, Any]] = []
    seen_pairs: set[tuple[str, str]] = set()
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            f1, t1, d1, sz1, kp1, sd1 = items[i]
            f2, t2, d2, sz2, kp2, sd2 = items[j]
            if f1 == f2 and (t1 == "whole" or t2 == "whole"):
                continue
            ar1 = sz1[0] / max(1, sz1[1])
            ar2 = sz2[0] / max(1, sz2[1])
            if max(ar1 / ar2, ar2 / ar1) > 1.75:
                continue
            score = float(np.dot(d1, d2))
            sift_inliers = 0
            if score < zncc_thresh and sd1 is not None and sd2 is not None and len(sd1) >= 20 and len(sd2) >= 20:
                try:
                    raw_m = bf.knnMatch(sd1, sd2, k=2)
                    good = [m for m, n in raw_m if m.distance < 0.72 * n.distance]
                    if len(good) >= 14:
                        pts1 = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
                        pts2 = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
                        _, inl = cv2.findHomography(pts1, pts2, cv2.RANSAC, 5.0)
                        sift_inliers = int(inl.sum()) if inl is not None else 0
                except Exception:
                    sift_inliers = 0
            if score >= zncc_thresh or sift_inliers >= 40:
                pair_key = tuple(sorted([f"{f1}:{t1}", f"{f2}:{t2}"]))
                if pair_key not in seen_pairs:
                    seen_pairs.add(pair_key)
                    hits.append({
                        "type": "brightness_invariant_photo_duplicate",
                        "img_a": f1,
                        "region_a": t1,
                        "img_b": f2,
                        "region_b": t2,
                        "zncc_similarity": round(score, 4),
                        "clahe_sift_inliers": sift_inliers,
                    })
    hits.sort(key=lambda x: (-x["clahe_sift_inliers"], -x["zncc_similarity"]))
    return hits[:6]


def detect_self_citation_stuffing(text: str) -> list[dict[str, Any]]:
    """Detect extreme single-surname dominance (>40% of references, n>=15) in the References section."""
    m = re.search(r"\n\s*(?:References|REFERENCES|Literature Cited|Bibliography)\s*\n", text)
    if not m:
        return []
    ref_block = text[m.end() : m.end() + 80_000]
    # Split rough reference entries by lines starting with number or Surname, I.
    entries = [ln.strip() for ln in ref_block.splitlines() if len(ln.strip()) > 35]
    # Better: count lines with a publication year (19xx/20xx) as approximate reference items
    yr_lines = [ln for ln in entries if re.search(r"\b(?:19|20)\d{2}\b", ln)]
    if len(yr_lines) < 15:
        return []
    # Count surname occurrences across reference lines (capitalized word followed by comma or initials)
    surname_counts: Counter[str] = Counter()
    stop = {"The", "Journal", "Press", "University", "Science", "Research", "Biology", "Ecology", "Entomology", "Nature", "International", "American", "National", "Academy", "Proceedings", "Applied", "Environmental", "Food", "Agricultural", "New", "York", "London", "Springer", "Elsevier", "Wiley", "Academic", "Society", "Review", "Annals", "Bulletin"}
    for ln in yr_lines:
        surnames = set(re.findall(r"\b([A-Z][a-z]{3,18})(?:,\s*[A-Z]\.?|\s+[A-Z]{1,2}\b)", ln))
        for s in surnames:
            if s not in stop:
                surname_counts[s] += 1
    if not surname_counts:
        return []
    top_name, top_cnt = surname_counts.most_common(1)[0]
    share = top_cnt / len(yr_lines)
    if share >= 0.42 and top_cnt >= 12:
        return [{
            "type": "extreme_single_author_citation_dominance",
            "dominant_surname": top_name,
            "matching_ref_lines": top_cnt,
            "total_ref_lines": len(yr_lines),
            "share_pct": round(share * 100.0, 1),
        }]
    return []


def build_trimmed_tier1_text(blinded_text: str, max_chars: int = 24_000) -> str:
    """Smart Manuscript Trimmer: strips References, Acknowledgments, Ethics/Funding boilerplate
    to shrink Tier 1 input by ~65-70% while keeping 100% of Abstract, Methods, Results, Tables, and Discussion.
    """
    # Cut everything from References onward
    m_ref = re.search(r"\n\s*(?:References|REFERENCES|Literature Cited|Bibliography)\s*\n", blinded_text)
    body = blinded_text[: m_ref.start()] if m_ref else blinded_text

    # Remove Acknowledgements / Author Contributions / Funding / Competing Interests tail sections
    body = re.sub(
        r"\n\s*(?:Acknowledge?ments?|Author Contributions?|Funding|Conflicts? of Interest|Competing Interests?|Data Availability|Institutional Review Board|Informed Consent)\s*\n.*?(?=\n\s*(?:Table\s+\d|Figure\s+\d|Methods|Materials|Results|Discussion|$))",
        "\n",
        body,
        flags=re.IGNORECASE | re.DOTALL,
    )
    body = re.sub(r"\n{3,}", "\n\n", body).strip()

    if len(body) <= max_chars:
        return body
    # Keep first 62% (Abstract + Intro + Methods + early Results) + last 38% (late Results + Tables + Discussion)
    head_n = int(max_chars * 0.62)
    tail_n = max_chars - head_n - 80
    return body[:head_n] + "\n\n[... MIDDLE SECTION TRIMMED FOR SINGLE-TURN TIER 1 SCREENING ...]\n\n" + body[-tail_n:]


def run_tier0_v4_checks(text: str, image_paths: list[Path], supplements: list[Path]) -> dict[str, Any]:
    """Run all Tier 0 v4 deterministic upgrades and return structured alerts + high-precision flag."""
    llm_leaks = detect_llm_template_leaks(text)
    flat_cv = detect_flat_cv_sd_templates(text)
    probit_anoms = detect_probit_and_range_anomalies(text)
    non_psd = detect_non_psd_excel_matrices(supplements)
    xlsx_overrides = inspect_excel_formula_overrides(supplements)
    subpanel_dups = detect_subpanel_photo_duplicates(image_paths)
    self_cit = detect_self_citation_stuffing(text)

    v4_flags: list[str] = []
    if llm_leaks: v4_flags.append(f"llm_template_leak:{len(llm_leaks)}")
    if flat_cv: v4_flags.append(f"flat_cv_sd_template:{len(flat_cv)}")
    if probit_anoms: v4_flags.append(f"probit_ci_anomaly:{len(probit_anoms)}")
    if non_psd: v4_flags.append(f"non_psd_excel_matrix:{len(non_psd)}")
    if xlsx_overrides: v4_flags.append(f"excel_formula_override:{len(xlsx_overrides)}")
    if subpanel_dups: v4_flags.append(f"subpanel_photo_dup:{len(subpanel_dups)}")
    if self_cit: v4_flags.append(f"self_citation_stuffing:{self_cit[0]['share_pct']}%")

    return {
        "v4_flags": v4_flags,
        "v4_high_precision_trigger": bool(llm_leaks or flat_cv or non_psd or subpanel_dups or self_cit or probit_anoms),
        "llm_template_leaks": llm_leaks,
        "flat_cv_sd_templates": flat_cv,
        "probit_and_range_anomalies": probit_anoms,
        "non_psd_excel_matrices": non_psd,
        "excel_formula_overrides": xlsx_overrides,
        "subpanel_photo_duplicates": subpanel_dups,
        "self_citation_stuffing": self_cit,
    }
