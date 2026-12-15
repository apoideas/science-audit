"""Tier 0 raw supplementary data forensics: duplicate row/column blocks, identical SDs, trailing-digit uniformity."""

from __future__ import annotations

from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd
from scipy import stats


def _read_tables(path: Path) -> list[tuple[str, pd.DataFrame]]:
    ext = path.suffix.lower()
    tables: list[tuple[str, pd.DataFrame]] = []
    try:
        if ext == ".csv":
            tables.append((path.name, pd.read_csv(path, low_memory=False)))
        elif ext == ".tsv":
            tables.append((path.name, pd.read_csv(path, sep="\t", low_memory=False)))
        elif ext in (".xlsx", ".xls"):
            xl = pd.ExcelFile(path)
            for s in xl.sheet_names[:12]:
                tables.append((f"{path.name}::{s}", xl.parse(s)))
    except Exception:
        pass
    return tables


def analyze_supplementary_tables(files: list[Path]) -> dict[str, Any]:
    """Scan CSV/TSV/XLSX supplements for duplicated numeric blocks, identical SDs, and digit preference."""
    findings: list[dict[str, Any]] = []
    sheets_scanned = 0

    for fp in files:
        for name, df in _read_tables(fp):
            if df.empty or len(df) < 8:
                continue
            sheets_scanned += 1
            num_df = df.select_dtypes(include=[np.number]).dropna(axis=1, how="all")
            if num_df.shape[1] == 0:
                continue

            # 1. Exact duplicate numeric rows (ignoring trivial binary/small-int columns)
            if num_df.shape[1] >= 3 and len(num_df) >= 10:
                # Filter to columns with >5 unique values so categorical codes don't false-trigger
                rich_cols = [c for c in num_df.columns if num_df[c].nunique(dropna=True) > 5]
                if len(rich_cols) >= 3:
                    sub = num_df[rich_cols].dropna()
                    if len(sub) >= 10:
                        dup_rows = int(sub.duplicated().sum())
                        if dup_rows >= 3 and (dup_rows / len(sub)) > 0.05:
                            findings.append(
                                {
                                    "sheet": name,
                                    "anomaly": "duplicate_numeric_rows",
                                    "duplicate_rows": dup_rows,
                                    "total_rows": len(sub),
                                }
                            )

            # 2. Identical non-zero column SDs across distinct continuous columns (to 5 decimals)
            sds: dict[float, list[str]] = {}
            for c in num_df.columns:
                col = num_df[c].dropna()
                if len(col) >= 10 and col.nunique() > 5:
                    sd = round(float(col.std(ddof=1)), 5)
                    if sd > 0:
                        sds.setdefault(sd, []).append(str(c))
            for sd_val, cols in sds.items():
                if len(cols) >= 2:
                    findings.append(
                        {
                            "sheet": name,
                            "anomaly": "identical_column_sd",
                            "sd": sd_val,
                            "columns": cols[:6],
                        }
                    )

            # 3. Trailing-digit uniformity test on continuous NON-ZERO non-boundary measurements (n >= 60)
            for c in num_df.columns:
                col = num_df[c].dropna()
                if len(col) >= 60 and pd.api.types.is_float_dtype(col):
                    # Exclude exact 0.0 (below-LOD censored values) and exact 1.0/100.0 bounds
                    nz = col[(col != 0.0) & (col != 1.0) & (col != 100.0)]
                    frac = np.abs(nz.values) % 1.0
                    nz = nz[frac > 1e-6]
                    if len(nz) >= 60:
                        digits = (np.floor(np.round(np.abs(nz.values) * 100, 3)) % 10).astype(int)
                        counts = np.bincount(digits, minlength=10)
                        chi2, pval = stats.chisquare(counts)
                        if pval < 1e-4:
                            findings.append(
                                {
                                    "sheet": name,
                                    "anomaly": "trailing_digit_nonuniform",
                                    "column": str(c),
                                    "n": int(len(nz)),
                                    "p_value": float(pval),
                                    "digit_counts": counts.tolist(),
                                }
                            )

    return {
        "files_found": len(files),
        "sheets_scanned": sheets_scanned,
        "anomalies_count": len(findings),
        "anomalies": findings[:25],
    }

