"""Tier 0 v2 Deterministic Forensics: Wired Auto-GRIM, Table Statcheck + Post-Hoc Letter Check + Synthetic Step-Ramp Scanner, Text-Masked SIFT, Tortured Phrases, and Live Retraction Watch."""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any
import cv2
import imagehash
import numpy as np
from PIL import Image
from scipy import stats


# ---------------------------------------------------------------------------
# 1. Wired Auto-GRIM & Percentage-Granularity Scanner
# ---------------------------------------------------------------------------
def grim_possible(mean_val: float, n: int, decimals: int = 2) -> bool:
    if n <= 0 or n >= 10**decimals:
        return True
    scaled = mean_val * n
    low, high = math.floor(scaled), math.ceil(scaled)
    tol = 0.5 * (10 ** (-decimals)) + 1e-9
    return (abs(low / n - mean_val) <= tol) or (abs(high / n - mean_val) <= tol)


def pct_granularity_possible(pct: float, n: int, decimals: int = 1) -> bool:
    """Check if a reported percentage (e.g., 46.8% of N=39) is possible for integer counts out of N."""
    if n <= 0 or n >= 1000:
        return True
    scaled = (pct / 100.0) * n
    low, high = math.floor(scaled), math.ceil(scaled)
    tol = 0.5 * (10 ** (-decimals)) + 1e-9
    return (abs(100.0 * low / n - pct) <= tol) or (abs(100.0 * high / n - pct) <= tol)


def run_wired_grim_and_pct_check(text: str) -> dict[str, Any]:
    """Automatically scan for impossible percentages out of N<100 and GRIM-impossible integer means."""
    norm = text.replace("−", "-").replace("\u00a0", " ")
    pct_fails: list[dict[str, Any]] = []
    # Match patterns like "46.8% of 39", "46.8% of the 39", "47.4% (N = 37)"
    pat_pct = re.compile(
        r"(\d{1,2}\.\d{1,2})\s*%\s*(?:of\s+(?:the\s+)?(?:all\s+)?(\d{1,2})\b|\(\s*[nN]\s*=\s*(\d{1,2})\s*\))",
        re.IGNORECASE,
    )
    seen_pct = set()
    for m in pat_pct.finditer(norm):
        pct_str = m.group(1)
        n_str = m.group(2) or m.group(3)
        pct = float(pct_str)
        n = int(n_str)
        dec = len(pct_str.split(".")[1])
        key = (pct, n)
        if 5 <= n <= 95 and key not in seen_pct and not pct_granularity_possible(pct, n, decimals=dec):
            seen_pct.add(key)
            k_lo = int(math.floor(pct / 100.0 * n))
            k_hi = k_lo + 1
            pct_fails.append({
                "matched": m.group(0),
                "pct": pct,
                "n": n,
                "nearest_possible": [round(100 * k_lo / n, 2), round(100 * k_hi / n, 2)],
                "context": norm[max(0, m.start() - 50) : min(len(norm), m.end() + 50)].replace("\n", " "),
            })

    # Also match reverse within-sentence phrasing: "N = 37 ... 47.4%"
    pat_rev = re.compile(
        r"\b[nN]\s*=\s*(\d{1,2})\b[^.\n]{0,95}?(\d{1,2}\.\d{1,2})\s*%",
    )
    for m in pat_rev.finditer(norm):
        n = int(m.group(1))
        pct_str = m.group(2)
        pct = float(pct_str)
        dec = len(pct_str.split(".")[1])
        key = (pct, n)
        if 5 <= n <= 65 and key not in seen_pct and not pct_granularity_possible(pct, n, decimals=dec):
            seen_pct.add(key)
            k_lo = int(math.floor(pct / 100.0 * n))
            k_hi = k_lo + 1
            pct_fails.append({
                "matched": m.group(0)[:70],
                "pct": pct,
                "n": n,
                "nearest_possible": [round(100 * k_lo / n, 2), round(100 * k_hi / n, 2)],
                "context": norm[max(0, m.start() - 40) : min(len(norm), m.end() + 40)].replace("\n", " "),
            })

    # Also check explicit "(mean = X.XX ... n = N)" integer-day/count GRIM cues
    grim_fails: list[dict[str, Any]] = []
    pat_mean = re.compile(
        r"(?:duration|days?|eggs?|offspring|score|larvae|count)[^.\n]{0,35}?(\d{1,3}\.\d{2})\s*(?:±|\+/-)\s*\d+(?:\.\d+)?[^.\n]{0,45}?\bn\s*=\s*(\d{1,2})\b",
        re.IGNORECASE,
    )
    for m in pat_mean.finditer(norm):
        val = float(m.group(1))
        n = int(m.group(2))
        if 4 <= n <= 60 and not grim_possible(val, n, decimals=2):
            grim_fails.append({
                "mean": val,
                "n": n,
                "context": norm[max(0, m.start() - 40) : min(len(norm), m.end() + 40)].replace("\n", " "),
            })

    return {
        "pct_granularity_fails": pct_fails[:15],
        "grim_mean_fails": grim_fails[:15],
        "total_grim_flags": len(pct_fails) + len(grim_fails),
    }


# ---------------------------------------------------------------------------
# 2. Table-Aware Statcheck, Post-Hoc Letter Check, Duplicate Shuffled Rows & Synthetic Step-Ramps
# ---------------------------------------------------------------------------
def run_table_and_stat_forensics(text: str) -> dict[str, Any]:
    norm = text.replace("−", "-").replace("–", "-").replace("\u00a0", " ")
    # 2a. Duplicate shuffled Mean±SE rows (catches C01 Urea==IL-6 and synthetic shuffled tables!)
    mean_se_pat = re.compile(r"(\d+\.\d{1,3})\s*(?:±|\+/-)\s*(\d+\.\d{1,3})([a-h]{0,3})")
    row_sigs: list[tuple[int, str, tuple[str, ...]]] = []
    impossible_posthoc: list[dict[str, Any]] = []

    def _row_label(line_s: str) -> str:
        s = re.sub(r"^\s*\[Row\s+\d+\]\s*", "", line_s, flags=re.IGNORECASE)
        s = re.split(r"\d+\.\d+", s, maxsplit=1)[0]
        return re.sub(r"[^a-z]+", " ", s.lower()).strip()

    for line_idx, line in enumerate(norm.splitlines()):
        hits = mean_se_pat.findall(line)
        if len(hits) >= 4:
            # Canonical sorted multiset of (mean, se) pairs in this row
            pairs = tuple(sorted(f"{m}±{s}" for m, s, _ in hits if float(s) > 0))
            if len(pairs) >= 4:
                row_sigs.append((line_idx, line[:140], pairs, _row_label(line)))

            # Check impossible post-hoc letter separation within same row (two values <0.25 SE apart with disjoint letters!)
            for i in range(len(hits)):
                for j in range(i + 1, len(hits)):
                    m1, s1, l1 = float(hits[i][0]), float(hits[i][1]), hits[i][2]
                    m2, s2, l2 = float(hits[j][0]), float(hits[j][1]), hits[j][2]
                    if l1 and l2 and set(l1).isdisjoint(set(l2)) and s1 > 0 and s2 > 0:
                        se_pool = math.sqrt(s1**2 + s2**2)
                        if se_pool > 0 and abs(m1 - m2) / se_pool < 0.25:
                            impossible_posthoc.append({
                                "val1": f"{m1}±{s1}{l1}",
                                "val2": f"{m2}±{s2}{l2}",
                                "approx_t": round(abs(m1 - m2) / se_pool, 3),
                                "line": line[:160],
                            })

    dup_shuffled_rows: list[dict[str, Any]] = []
    seen_dup_pairs = set()
    for i in range(len(row_sigs)):
        for j in range(i + 1, len(row_sigs)):
            # Require at least 4 identical (mean, se) pairs shared between two genuinely DIFFERENT variables!
            lbl_a, lbl_b = row_sigs[i][3], row_sigs[j][3]
            if not lbl_a or not lbl_b:
                continue
            # Skip PDF text vs [Row k] parsed-table echoes of the exact same row label!
            if lbl_a == lbl_b or lbl_a in lbl_b or lbl_b in lbl_a:
                continue
            set_a, set_b = set(row_sigs[i][2]), set(row_sigs[j][2])
            overlap = set_a & set_b
            pair_key = tuple(sorted((lbl_a, lbl_b)))
            if len(overlap) >= 4 and pair_key not in seen_dup_pairs:
                seen_dup_pairs.add(pair_key)
                dup_shuffled_rows.append({
                    "row_a": row_sigs[i][1],
                    "row_b": row_sigs[j][1],
                    "label_a": lbl_a,
                    "label_b": lbl_b,
                    "shared_mean_se_count": len(overlap),
                    "examples": sorted(overlap)[:6],
                })

    # 2b. Synthetic constant-step finite-difference table detector (catches C03 Table 4 & synthetic step tables!)
    # Look for adjacent rows of 4+ 3-decimal numbers (0.xxx) whose element-wise difference forms an exact ±0.001 arithmetic ramp repeated across >=2 pairs!
    dec3_pat = re.compile(r"\b0\.\d{3}\b")
    dec_rows: list[tuple[str, list[float]]] = []
    for line in norm.splitlines():
        nums = [float(x) for x in dec3_pat.findall(line)]
        if len(nums) >= 4:
            dec_rows.append((line[:140], nums[:4]))

    diff_patterns: dict[tuple[float, ...], list[str]] = {}
    for i in range(len(dec_rows) - 1):
        d = tuple(round(dec_rows[i + 1][1][k] - dec_rows[i][1][k], 4) for k in range(4))
        # Check if d is a non-zero strict linear arithmetic progression (e.g., -0.008, -0.009, -0.010, -0.011)
        steps = [round(d[k + 1] - d[k], 4) for k in range(3)]
        if len(set(steps)) == 1 and abs(steps[0]) >= 0.0005 and any(abs(v) > 0 for v in d):
            diff_patterns.setdefault(d, []).append(f"{dec_rows[i][0][:60]} -> {dec_rows[i+1][0][:60]}")

    synthetic_step_tables = [
        {"diff_vector": list(k), "occurrences": len(v), "examples": v[:4]}
        for k, v in diff_patterns.items()
        if len(v) >= 2
    ]

    # 2c. Detect explicit N=100 Yates Chi-square on percentage means (catches E03 & synthetic Yates control!)
    yates_pct_flag = bool(
        re.search(r"chi[- ]?square.{0,45}yates", norm, re.IGNORECASE)
        and re.search(r"(?:%|percentage|mean\s*±)", norm, re.IGNORECASE)
    )

    return {
        "dup_shuffled_table_rows": dup_shuffled_rows[:10],
        "impossible_posthoc_separations": impossible_posthoc[:10],
        "synthetic_step_tables": synthetic_step_tables[:10],
        "yates_chi2_on_percentages_cue": yates_pct_flag,
    }


# ---------------------------------------------------------------------------
# 3. Text-Masked 300 PPI Image Forensics (Kills 'Unbleached'/'cocoon' False Positives!)
# ---------------------------------------------------------------------------
def _build_text_mask(gray: np.ndarray) -> np.ndarray:
    """Return binary mask (255 = keep photographic texture, 0 = mask out high-contrast printed text/white label boxes)."""
    h, w = gray.shape
    mask = np.full((h, w), 255, dtype=np.uint8)

    # 1. Mask ONLY large contiguous bright-white label boxes & margins (area >= 450 px),
    # NOT tiny 2-15 px white histology lumens/vacuoles inside tissue micrographs!
    near_white = (gray > 243).astype(np.uint8) * 255
    n_w, w_lbls, w_stats, _ = cv2.connectedComponentsWithStats(near_white, connectivity=8)
    big_white = np.zeros_like(near_white)
    for i in range(1, n_w):
        area = w_stats[i, cv2.CC_STAT_AREA]
        cw = w_stats[i, cv2.CC_STAT_WIDTH]
        ch = w_stats[i, cv2.CC_STAT_HEIGHT]
        if area >= 450 or (cw >= 80 and ch >= 14):
            big_white[w_lbls == i] = 255
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (21, 17))
    white_margin = cv2.dilate(big_white, kernel)
    mask[white_margin > 0] = 0

    # 2. Mask crisp high-contrast black-on-white or white-on-black text strokes (MSER-like gradient density)
    # Using morphological blackhat & tophat to locate thin crisp lettering (like SEM info bars at bottom of panels!)
    bh = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_RECT, (15, 5)))
    th = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_RECT, (15, 5)))
    text_strokes = ((bh > 70) | (th > 70)).astype(np.uint8) * 255
    # Only mask horizontally elongated text bands (lines of characters, not organic cell nuclei)
    horiz = cv2.morphologyEx(text_strokes, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (25, 3)))
    num_lbl, lbls, stats_cc, _ = cv2.connectedComponentsWithStats(horiz, connectivity=8)
    for i in range(1, num_lbl):
        cw, ch, area = stats_cc[i, cv2.CC_STAT_WIDTH], stats_cc[i, cv2.CC_STAT_HEIGHT], stats_cc[i, cv2.CC_STAT_AREA]
        # Printed text bars/labels are wide & thin (aspect > 3.2 and height < 45px)
        if cw > 45 and ch < 48 and (cw / max(1, ch)) > 3.2 and area > 250:
            x, y = stats_cc[i, cv2.CC_STAT_LEFT], stats_cc[i, cv2.CC_STAT_TOP]
            mask[max(0, y - 4) : min(h, y + ch + 4), max(0, x - 4) : min(w, x + cw + 4)] = 0

    return mask


def detect_text_masked_copymove(path: Path, evidence_dir: Path, opaque_id: str) -> dict[str, Any] | None:
    """Run SIFT+RANSAC intra-image copy-move strictly on non-text photographic/microscopy/gel regions."""
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        return None
    h, w = img.shape[:2]
    if h < 200 or w < 200 or max(h / w, w / h) > 5.0:
        return None
    scale = min(1.0, 1400 / max(h, w))
    if scale < 1.0:
        img = cv2.resize(img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Reject predominantly white vector plots/charts
    if float(np.mean(gray > 240)) > 0.68 or float(np.std(gray)) < 14.0:
        return None

    mask = _build_text_mask(gray)
    # Require enough remaining photographic texture area after masking text!
    if float(np.mean(mask > 0)) < 0.18:
        return None

    sift = cv2.SIFT_create(nfeatures=2200)
    kps, desc = sift.detectAndCompute(gray, mask)
    if desc is None or len(kps) < 40:
        return None

    flann = cv2.FlannBasedMatcher(dict(algorithm=1, trees=5), dict(checks=50))
    matches = flann.knnMatch(desc, desc, k=4)
    pairs = []
    for grp in matches:
        if len(grp) < 3:
            continue
        m1, m2 = grp[1], grp[2]
        if m1.distance < 0.60 * m2.distance and m1.distance < 100.0:
            p1 = np.array(kps[m1.queryIdx].pt)
            p2 = np.array(kps[m1.trainIdx].pt)
            if np.linalg.norm(p1 - p2) >= 55.0 and m1.queryIdx < m1.trainIdx:
                pairs.append((p1, p2))

    if len(pairs) < 16:
        return None

    shifts = np.array([p2 - p1 for p1, p2 in pairs])
    bins: dict[tuple[int, int], list[int]] = {}
    for idx, sh in enumerate(shifts):
        key = (int(round(sh[0] / 10.0)), int(round(sh[1] / 10.0)))
        bins.setdefault(key, []).append(idx)
    best_key = max(bins, key=lambda k: len(bins[k]))
    coh = bins[best_key]

    pts1 = np.float32([p[0] for p in pairs])
    pts2 = np.float32([p[1] for p in pairs])
    _, hmask = cv2.findHomography(pts1, pts2, cv2.RANSAC, 4.0)
    inliers = int(hmask.ravel().sum()) if hmask is not None else 0

    if max(len(coh), inliers) < 18:
        return None

    sel_idx = coh if len(coh) >= inliers else np.where(hmask.ravel().astype(bool))[0]
    arr1 = np.array([pairs[i][0] for i in sel_idx])
    if np.std(arr1[:, 0]) < 25.0 or np.std(arr1[:, 1]) < 25.0:
        return None

    evidence_dir.mkdir(parents=True, exist_ok=True)
    vis = img.copy()
    for i in sel_idx[:50]:
        pt1 = (int(pairs[i][0][0]), int(pairs[i][0][1]))
        pt2 = (int(pairs[i][1][0]), int(pairs[i][1][1]))
        cv2.circle(vis, pt1, 4, (0, 0, 255), -1)
        cv2.circle(vis, pt2, 4, (255, 120, 0), -1)
        cv2.line(vis, pt1, pt2, (0, 220, 255), 1, cv2.LINE_AA)
    out_path = evidence_dir / f"{opaque_id}_masked_cm_{path.stem}.png"
    cv2.imwrite(str(out_path), vis)
    return {
        "image": path.name,
        "coherent_matches": len(coh),
        "ransac_inliers": inliers,
        "evidence_overlay": str(out_path),
    }


def compute_photo_signature(path: Path) -> dict[str, Any] | None:
    """Compute pHash + text-masked SIFT signature STRICTLY on dense photographic/microscopy/gel panels (excludes vector plots & publisher logos)."""
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        return None
    h, w = img.shape[:2]
    # Reject tiny icons, publisher headers/banners, and narrow strips
    if min(h, w) < 260 or (h * w) < 120_000 or max(h / w, w / h) > 4.2:
        return None
    scale = min(1.0, 1200 / max(h, w))
    if scale < 1.0:
        img = cv2.resize(img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Require rich photographic/microscopy midtones (reject white-background vector charts/graphs)
    if float(np.mean(gray > 240)) > 0.65 or float(np.mean((gray > 25) & (gray < 235))) < 0.25 or float(np.std(gray)) < 16.0:
        return None

    mask = _build_text_mask(gray)
    if float(np.mean(mask > 0)) < 0.20:
        return None

    pil_img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    ph = imagehash.phash(pil_img)
    ph_hflip = imagehash.phash(pil_img.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
    ph_rot90 = imagehash.phash(pil_img.transpose(Image.Transpose.ROTATE_90))
    ph_rot180 = imagehash.phash(pil_img.transpose(Image.Transpose.ROTATE_180))

    sift = cv2.SIFT_create(nfeatures=1400)
    kps, desc = sift.detectAndCompute(gray, mask)
    if desc is None or len(kps) < 25:
        return None

    return {
        "path": str(path),
        "shape": (img.shape[0], img.shape[1]),
        "phash": ph,
        "phash_hex": str(ph),
        "phash_variants": [ph, ph_hflip, ph_rot90, ph_rot180],
        "kps": kps,
        "desc": desc,
    }


def compare_photo_signatures(
    sig_a: dict[str, Any],
    sig_b: dict[str, Any],
    evidence_dir: Path,
    label: str,
) -> dict[str, Any] | None:
    """Compare two photographic/microscopy panels requiring genuine text-masked 2D SIFT+RANSAC agreement (kills chart & icon FPs)."""
    min_hamming = min(sig_a["phash"] - hv for hv in sig_b["phash_variants"])
    desc_a, desc_b = sig_a["desc"], sig_b["desc"]
    ransac_inliers = 0
    good_matches = []

    if desc_a is not None and desc_b is not None and len(desc_a) >= 20 and len(desc_b) >= 20:
        bf = cv2.BFMatcher(cv2.NORM_L2)
        knn = bf.knnMatch(desc_a, desc_b, k=2)
        for pair in knn:
            if len(pair) == 2 and pair[0].distance < 0.65 * pair[1].distance and pair[0].distance < 120.0:
                good_matches.append(pair[0])
        if len(good_matches) >= 16:
            pts_a = np.float32([sig_a["kps"][m.queryIdx].pt for m in good_matches])
            pts_b = np.float32([sig_b["kps"][m.trainIdx].pt for m in good_matches])
            if np.std(pts_a[:, 0]) > 25 and np.std(pts_a[:, 1]) > 25:
                _, mask = cv2.findHomography(pts_a, pts_b, cv2.RANSAC, 4.5)
                if mask is not None:
                    ransac_inliers = int(mask.ravel().sum())

    # Require BOTH strong geometric texture match (ransac_inliers >= 22) OR near-identical photo (min_hamming <= 3 AND inliers >= 12)
    if ransac_inliers >= 22 or (min_hamming <= 3 and ransac_inliers >= 12):
        evidence_dir.mkdir(parents=True, exist_ok=True)
        img_a = cv2.imread(sig_a["path"], cv2.IMREAD_COLOR)
        img_b = cv2.imread(sig_b["path"], cv2.IMREAD_COLOR)
        out_path = evidence_dir / f"{label}.png"
        if img_a is not None and img_b is not None:
            for im_ref_name, target_shape in [("a", sig_a["shape"]), ("b", sig_b["shape"])]:
                pass
            img_a = cv2.resize(img_a, (sig_a["shape"][1], sig_a["shape"][0]))
            img_b = cv2.resize(img_b, (sig_b["shape"][1], sig_b["shape"][0]))
            vis = cv2.drawMatches(
                img_a,
                sig_a["kps"],
                img_b,
                sig_b["kps"],
                good_matches[:40],
                None,
                flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS,
            )
            cv2.imwrite(str(out_path), vis)
        return {
            "image_a": Path(sig_a["path"]).name,
            "image_b": Path(sig_b["path"]).name,
            "min_phash_hamming": int(min_hamming),
            "sift_good_matches": len(good_matches),
            "ransac_inliers": ransac_inliers,
            "evidence_overlay": str(out_path) if out_path.exists() else None,
        }
    return None


# ---------------------------------------------------------------------------
# 4. Tier 0 v3 Discoveries (Phase 1 -> v2): Excel Digit-Splicing, Integer-% SD Templates & 0-vs-0 P-Values
# ---------------------------------------------------------------------------
def detect_excel_digit_splicing(supp_paths: list[Path]) -> list[dict[str, Any]]:
    """Scan static Excel Source Data sheets for >=10-digit floats sharing >=8 consecutive trailing digits with different leading digits (catches Nature 2023 P-057!)."""
    import openpyxl

    hits: list[dict[str, Any]] = []
    for sp in supp_paths:
        if sp.suffix.lower() not in {".xlsx"} or sp.stat().st_size > 15_000_000:
            continue
        try:
            wb = openpyxl.load_workbook(sp, data_only=False, read_only=True)
        except Exception:
            continue
        for sname in wb.sheetnames[:40]:
            ws = wb[sname]
            # Collect static long-decimal strings (ignore formulas starting with '=')
            tail_map: dict[str, list[tuple[str, str]]] = {}
            row_count = 0
            for r_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
                if r_idx > 250:
                    break
                row_count += 1
                for c_idx, val in enumerate(row[:25], 1):
                    if isinstance(val, (int, float)) and not isinstance(val, bool):
                        s = repr(float(val))
                        if "e" in s.lower() or "." not in s:
                            continue
                        frac = s.split(".")[1]
                        if len(frac) < 9:
                            continue
                        # Avoid IEEE-754 float jitter (e.g., .610000000000014) or repeating .333333 / .999999
                        core = frac[:-1] if len(frac) >= 10 else frac
                        if len(core) >= 8:
                            sig = core[-8:]
                            if len(set(sig)) < 4 or "0000" in sig or "9999" in sig:
                                continue
                            tail_map.setdefault(sig, []).append((f"R{r_idx}C{c_idx}", s))
            for sig, entries in tail_map.items():
                uniq_vals = sorted({v for _, v in entries})
                if len(uniq_vals) >= 2:
                    # Check that leading digits actually differ (not trivial +0/-0 or exact identical float)
                    # Also skip constant arithmetic sequences (like uniform time steps 0.290730039...)
                    diffs = [abs(float(uniq_vals[k + 1]) - float(uniq_vals[k])) for k in range(len(uniq_vals) - 1)]
                    if len(uniq_vals) >= 3 and len({round(d, 4) for d in diffs}) == 1:
                        continue
                    hits.append({
                        "sheet": sname,
                        "shared_tail": sig,
                        "distinct_values": uniq_vals[:5],
                        "cells": [c for c, _ in entries[:5]],
                    })
                    if len(hits) >= 12:
                        break
        wb.close()
        if len(hits) >= 12:
            break
    return hits


def detect_integer_pct_sd_templates(text: str) -> list[dict[str, Any]]:
    """Detect tables where multiple rows share hardcoded integer-percentage SD/Mean templates (catches Arabian J. Chem. 2021 P-109!)."""
    norm = text.replace("−", "-").replace("\u00a0", " ")
    mean_se_pat = re.compile(r"(\d+\.\d{1,3})\s*(?:±|\+/-)\s*(\d+\.\d{1,3})")
    vec_rows: dict[tuple[int, ...], list[str]] = {}
    for line in norm.splitlines():
        if line.strip().startswith("[Row "):
            continue
        pairs = mean_se_pat.findall(line)
        if len(pairs) < 5:
            continue
        pcts = []
        all_near_int = True
        for m_s, s_s in pairs[:8]:
            m, sd = float(m_s), float(s_s)
            if m <= 1.0 or sd <= 0:
                all_near_int = False
                break
            pct = 100.0 * sd / m
            rnd = round(pct)
            if rnd < 1 or rnd > 25 or abs(pct - rnd) > 0.12:
                all_near_int = False
                break
            pcts.append(rnd)
        if all_near_int and len(pcts) >= 5 and len(set(pcts)) >= 3:
            vec_rows.setdefault(tuple(pcts[:6]), []).append(line[:110])

    return [
        {"pct_template": list(k), "matching_rows": len(v), "examples": v[:4]}
        for k, v in vec_rows.items()
        if len(v) >= 2
    ]


def detect_zero_variance_pvalues(text: str) -> list[dict[str, Any]]:
    """Detect table rows reporting 0 vs 0 (identically zero counts/mortality) paired with a finite non-1.0 P-value (catches Front. Anim. Sci. 2025 P-110!)."""
    norm = text.replace("\u00a0", " ")
    hits: list[dict[str, Any]] = []
    pat = re.compile(
        r"(?:mortality|deaths?|survival|incidence)[^\n]{0,30}?\b0(?:\.0+)?\s*(?:±\s*0(?:\.0+)?)?\s+[|]?\s*0(?:\.0+)?\s*(?:±\s*0(?:\.0+)?)?\s+[|]?\s*(0\.\d{2,4})\b",
        re.IGNORECASE,
    )
    for m in pat.finditer(norm):
        pv = float(m.group(1))
        if 0.001 <= pv <= 0.95:
            hits.append({"reported_p": pv, "matched": m.group(0)[:100]})
    return hits[:8]
