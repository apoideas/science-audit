"""Tier 0 deterministic statistical & numerical forensics (statcheck-style, GRIM, p-clustering, bioassay heuristics)."""

from __future__ import annotations

import math
import re
from typing import Any
from scipy import stats


def _parse_p(op: str, val_str: str) -> tuple[str, float] | None:
    try:
        val_str = val_str.replace("−", "-").replace("×10", "e").replace("x10", "e").replace(" ", "")
        val = float(val_str)
        if not (0.0 <= val <= 1.0):
            return None
        return op.strip(), val
    except ValueError:
        return None


def run_statcheck(text: str) -> dict[str, Any]:
    """Extract t, F, chi2, r, z test statistics and verify reported p-values via scipy.stats."""
    findings: list[dict[str, Any]] = []

    # Normalize common unicode minus and spacing
    norm = text.replace("−", "-").replace("–", "-").replace("\u00a0", " ")

    patterns = [
        (
            "t",
            re.compile(
                r"\bt\s*(?:\(\s*(\d+(?:\.\d+)?)\s*\)|[_ ]?(\d+(?:\.\d+)?))\s*=\s*(-?\d+(?:\.\d+)?)\s*[,;]\s*[pP]\s*([=<>≤≥])\s*(0?\.\d+(?:[eE]-?\d+)?|\d+(?:\.\d+)?\s*[×x]\s*10\s*[-^]?\d+)",
            ),
        ),
        (
            "F",
            re.compile(
                r"\bF\s*(?:\(\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*\)|(\d+)\s*,\s*(\d+))\s*=\s*(\d+(?:\.\d+)?)\s*[,;]\s*[pP]\s*([=<>≤≥])\s*(0?\.\d+(?:[eE]-?\d+)?|\d+(?:\.\d+)?\s*[×x]\s*10\s*[-^]?\d+)",
            ),
        ),
        (
            "F_df",
            re.compile(
                r"\bF\s*=\s*(\d+(?:\.\d+)?)\s*[,;]\s*d\.?f\.?\s*=\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*[,;]\s*[pP]\s*([=<>≤≥])\s*(0?\.\d+(?:[eE]-?\d+)?)",
                re.IGNORECASE,
            ),
        ),
        (
            "chi2",
            re.compile(
                r"(?:χ2|χ²|chi2|chi-square)\s*\(\s*(?:df\s*=\s*)?(\d+(?:\.\d+)?)(?:\s*,\s*N\s*=\s*\d+)?\s*\)\s*=\s*(\d+(?:\.\d+)?)\s*[,;]\s*[pP]\s*([=<>≤≥])\s*(0?\.\d+(?:[eE]-?\d+)?)",
                re.IGNORECASE,
            ),
        ),
        (
            "r",
            re.compile(
                r"\br\s*\(\s*(\d+)\s*\)\s*=\s*(-?0?\.\d+)\s*[,;]\s*[pP]\s*([=<>≤≥])\s*(0?\.\d+(?:[eE]-?\d+)?)",
            ),
        ),
    ]

    total_checked = 0
    mismatches = 0
    decision_errors = 0

    for kind, pat in patterns:
        for m in pat.finditer(norm):
            snippet = norm[max(0, m.start() - 60) : min(len(norm), m.end() + 60)].replace("\n", " ")
            try:
                if kind == "t":
                    df = float(m.group(1) or m.group(2))
                    stat_val, op, p_str = float(m.group(3)), m.group(4), m.group(5)
                    if df <= 0:
                        continue
                    p_calc = float(2.0 * stats.t.sf(abs(stat_val), df))
                elif kind == "F":
                    df1 = float(m.group(1) or m.group(3))
                    df2 = float(m.group(2) or m.group(4))
                    stat_val, op, p_str = float(m.group(5)), m.group(6), m.group(7)
                    if df1 <= 0 or df2 <= 0:
                        continue
                    p_calc = float(stats.f.sf(stat_val, df1, df2))
                elif kind == "F_df":
                    stat_val, df1, df2, op, p_str = (
                        float(m.group(1)),
                        float(m.group(2)),
                        float(m.group(3)),
                        m.group(4),
                        m.group(5),
                    )
                    if df1 <= 0 or df2 <= 0:
                        continue
                    p_calc = float(stats.f.sf(stat_val, df1, df2))
                elif kind == "chi2":
                    df, stat_val, op, p_str = float(m.group(1)), float(m.group(2)), m.group(3), m.group(4)
                    if df <= 0:
                        continue
                    p_calc = float(stats.chi2.sf(stat_val, df))
                elif kind == "r":
                    df, r_val, op, p_str = float(m.group(1)), float(m.group(2)), m.group(3), m.group(4)
                    if df <= 0 or abs(r_val) >= 1.0:
                        continue
                    t_eq = r_val * math.sqrt(df / (1.0 - r_val * r_val))
                    p_calc = float(2.0 * stats.t.sf(abs(t_eq), df))
                else:
                    continue
            except Exception:
                continue

            parsed_p = _parse_p(op, p_str)
            if not parsed_p:
                continue
            op_clean, p_rep = parsed_p
            total_checked += 1

            # Check consistency allowing generous rounding tolerance
            inconsistent = False
            decision_err = False
            if op_clean == "=":
                if abs(p_calc - p_rep) > 0.015:
                    inconsistent = True
                if (p_rep < 0.05 and p_calc >= 0.055) or (p_rep >= 0.05 and p_calc < 0.045):
                    decision_err = True
            elif op_clean in ("<", "≤"):
                if p_calc > p_rep + 0.01:
                    inconsistent = True
                if p_rep <= 0.05 and p_calc >= 0.055:
                    decision_err = True
            elif op_clean in (">", "≥"):
                if p_calc < p_rep - 0.01:
                    inconsistent = True
                if p_rep >= 0.05 and p_calc < 0.045:
                    decision_err = True

            if inconsistent or decision_err:
                mismatches += 1
                if decision_err:
                    decision_errors += 1
                findings.append(
                    {
                        "test_type": kind,
                        "matched_text": m.group(0),
                        "reported_p_op": op_clean,
                        "reported_p": p_rep,
                        "recalculated_p": round(p_calc, 6),
                        "decision_error": decision_err,
                        "context": snippet,
                    }
                )

    return {
        "total_stats_checked": total_checked,
        "mismatches": mismatches,
        "decision_errors": decision_errors,
        "details": findings[:25],
    }


def run_p_clustering_check(text: str) -> dict[str, Any]:
    """Check clustering of exact reported p-values near the 0.05 threshold."""
    norm = text.replace("−", "-")
    p_vals = []
    for m in re.finditer(r"\bp\s*=\s*(0?\.\d+)\b", norm, re.IGNORECASE):
        try:
            v = float(m.group(1))
            if 0.0 <= v <= 1.0:
                p_vals.append(v)
        except ValueError:
            pass
    just_below = [v for v in p_vals if 0.040 <= v < 0.050]
    just_above = [v for v in p_vals if 0.050 <= v <= 0.060]
    return {
        "exact_p_count": len(p_vals),
        "p_040_to_049": len(just_below),
        "p_050_to_060": len(just_above),
        "suspicious_caliper": len(just_below) >= 4 and len(just_below) > 3 * max(1, len(just_above)),
    }


def grim_possible(mean_val: float, n: int, decimals: int = 2) -> bool:
    """Return True if mean_val (rounded to `decimals`) is mathematically possible for n integers."""
    if n <= 0 or n >= 10**decimals:
        return True
    scaled = mean_val * n
    low = math.floor(scaled)
    high = math.ceil(scaled)
    tol = 0.5 * (10 ** (-decimals)) + 1e-9
    return (abs(low / n - mean_val) <= tol) or (abs(high / n - mean_val) <= tol)


def run_entomology_design_heuristics(text: str) -> dict[str, Any]:
    """Detect bioassay / toxicology and pseudoreplication indicators for Tier 1/2 AI review."""
    tl = text.lower()
    has_lc50 = bool(re.search(r"\b(lc50|ld50|lc\s*50|ld\s*50|probit)\b", tl))
    mentions_abbott = "abbott" in tl
    mentions_control_mortality = bool(re.search(r"control\s+mortality", tl))
    pseudorep_hits = re.findall(
        r"(?:petri\s+dish|cage|arena|jar|vial|box|colony|plot).{0,60}(?:larvae|adults|insects|individuals|bees|beetles|mosquitoes)",
        tl,
    )
    return {
        "is_bioassay_lc50": has_lc50,
        "mentions_abbott_correction": mentions_abbott,
        "mentions_control_mortality": mentions_control_mortality,
        "lc50_missing_abbott_flag": has_lc50 and not mentions_abbott,
        "pseudoreplication_cues_count": len(pseudorep_hits),
    }


def analyze_paper_stats(text: str) -> dict[str, Any]:
    return {
        "statcheck": run_statcheck(text),
        "p_clustering": run_p_clustering_check(text),
        "entomology_design": run_entomology_design_heuristics(text),
    }

