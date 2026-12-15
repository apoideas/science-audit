"""Tier 0 deterministic image forensics: pHash, SIFT+RANSAC intra-paper & cross-paper duplication, intra-image copy-move, ELA."""

from __future__ import annotations

from pathlib import Path
from typing import Any
import cv2
import imagehash
import numpy as np
from PIL import Image


def _load_rgb(path: Path, max_dim: int = 1400) -> np.ndarray | None:
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        return None
    h, w = img.shape[:2]
    if h < 80 or w < 80:
        return None
    scale = min(1.0, max_dim / max(h, w))
    if scale < 1.0:
        img = cv2.resize(img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    return img


def _is_likely_photo_or_panel(img: np.ndarray) -> bool:
    """Filter out tiny icons, publisher logos, solid banners, or sparse white-background line/bar charts."""
    h, w = img.shape[:2]
    if h < 180 or w < 180:
        return False
    aspect = max(h / w, w / h)
    if aspect > 5.0:
        return False
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    if float(np.std(gray)) < 12.0:
        return False
    return True


def _is_photographic_or_microscopy(img: np.ndarray) -> bool:
    """Distinguish dense photographic/microscopy/gel panels from mostly-white vector charts."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    white_frac = float(np.mean(gray > 242))
    # Pure plots/bar charts typically have >72% white background; photo/gel/microscopy plates have rich midtones
    midtone_frac = float(np.mean((gray > 25) & (gray < 235)))
    return white_frac < 0.72 and midtone_frac > 0.22


def compute_image_signature(path: Path) -> dict[str, Any] | None:
    img = _load_rgb(path)
    if img is None or not _is_likely_photo_or_panel(img):
        return None
    pil_img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    ph = imagehash.phash(pil_img)
    ph_hflip = imagehash.phash(pil_img.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
    ph_rot90 = imagehash.phash(pil_img.transpose(Image.Transpose.ROTATE_90))
    ph_rot180 = imagehash.phash(pil_img.transpose(Image.Transpose.ROTATE_180))

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    sift = cv2.SIFT_create(nfeatures=1200)
    kps, desc = sift.detectAndCompute(gray, None)

    return {
        "path": str(path),
        "shape": (img.shape[0], img.shape[1]),
        "phash": ph,
        "phash_variants": [ph, ph_hflip, ph_rot90, ph_rot180],
        "kps": kps,
        "desc": desc,
    }


def detect_intra_image_copymove(
    path: Path, evidence_dir: Path, paper_id: str, min_dist_px: float = 55.0
) -> dict[str, Any] | None:
    """Detect duplicated sub-panels or cloned patches inside a photographic/microscopy/gel figure using SIFT + RANSAC."""
    img = _load_rgb(path, max_dim=1600)
    if img is None or not _is_likely_photo_or_panel(img) or not _is_photographic_or_microscopy(img):
        return None
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    sift = cv2.SIFT_create(nfeatures=2500)
    kps, desc = sift.detectAndCompute(gray, None)
    if desc is None or len(kps) < 40:
        return None

    index_params = dict(algorithm=1, trees=5)
    search_params = dict(checks=50)
    flann = cv2.FlannBasedMatcher(index_params, search_params)
    matches = flann.knnMatch(desc, desc, k=4)

    pairs = []
    for group in matches:
        if len(group) < 3:
            continue
        m1, m2 = group[1], group[2]
        if m1.distance < 0.60 * m2.distance and m1.distance < 100.0:
            p1 = np.array(kps[m1.queryIdx].pt)
            p2 = np.array(kps[m1.trainIdx].pt)
            if np.linalg.norm(p1 - p2) >= min_dist_px:
                if m1.queryIdx < m1.trainIdx:
                    pairs.append((p1, p2, m1.distance))

    if len(pairs) < 16:
        return None

    shifts = np.array([p2 - p1 for p1, p2, _ in pairs])
    bins: dict[tuple[int, int], list[int]] = {}
    for idx, sh in enumerate(shifts):
        key = (int(round(sh[0] / 10.0)), int(round(sh[1] / 10.0)))
        bins.setdefault(key, []).append(idx)

    best_key = max(bins, key=lambda k: len(bins[k]))
    coherent_indices = bins[best_key]

    pts1 = np.float32([pairs[i][0] for i in range(len(pairs))])
    pts2 = np.float32([pairs[i][1] for i in range(len(pairs))])
    inlier_count = 0
    inlier_mask = None
    H, mask = cv2.findHomography(pts1, pts2, cv2.RANSAC, 4.0)
    if mask is not None:
        inlier_count = int(mask.ravel().sum())
        inlier_mask = mask.ravel().astype(bool)

    coherent_count = len(coherent_indices)
    if max(coherent_count, inlier_count) < 18:
        return None

    sel_idx = coherent_indices if coherent_count >= inlier_count else np.where(inlier_mask)[0]
    sel_pts1 = [pairs[i][0] for i in sel_idx]
    sel_pts2 = [pairs[i][1] for i in sel_idx]
    arr1 = np.array(sel_pts1)
    # Require genuine 2D texture region (not collinear axis lines/text rows)
    if np.std(arr1[:, 0]) < 25.0 or np.std(arr1[:, 1]) < 25.0:
        return None

    # Save visual forensic overlay!
    evidence_dir.mkdir(parents=True, exist_ok=True)
    vis = img.copy()
    for p1, p2 in zip(sel_pts1[:60], sel_pts2[:60]):
        pt1 = (int(p1[0]), int(p1[1]))
        pt2 = (int(p2[0]), int(p2[1]))
        cv2.circle(vis, pt1, 4, (0, 0, 255), -1)
        cv2.circle(vis, pt2, 4, (255, 120, 0), -1)
        cv2.line(vis, pt1, pt2, (0, 220, 255), 1, cv2.LINE_AA)
    out_path = evidence_dir / f"{paper_id}_copymove_{path.stem}.png"
    cv2.imwrite(str(out_path), vis)

    return {
        "type": "intra_image_copymove",
        "image": path.name,
        "coherent_translation_matches": coherent_count,
        "ransac_inliers": inlier_count,
        "total_separated_pairs": len(pairs),
        "evidence_overlay": str(out_path),
    }


def compare_two_images(
    sig_a: dict[str, Any],
    sig_b: dict[str, Any],
    evidence_dir: Path,
    label: str,
) -> dict[str, Any] | None:
    """Compare two distinct images via pHash + SIFT+RANSAC homography."""
    min_hamming = min(sig_a["phash"] - hv for hv in sig_b["phash_variants"])
    desc_a, desc_b = sig_a["desc"], sig_b["desc"]
    ransac_inliers = 0
    good_matches = []

    if desc_a is not None and desc_b is not None and len(desc_a) >= 10 and len(desc_b) >= 10:
        bf = cv2.BFMatcher(cv2.NORM_L2)
        knn = bf.knnMatch(desc_a, desc_b, k=2)
        for pair in knn:
            if len(pair) == 2 and pair[0].distance < 0.68 * pair[1].distance:
                good_matches.append(pair[0])
        if len(good_matches) >= 12:
            pts_a = np.float32([sig_a["kps"][m.queryIdx].pt for m in good_matches])
            pts_b = np.float32([sig_b["kps"][m.trainIdx].pt for m in good_matches])
            # Filter degenerate collinear matches
            if np.std(pts_a[:, 0]) > 15 and np.std(pts_a[:, 1]) > 15:
                H, mask = cv2.findHomography(pts_a, pts_b, cv2.RANSAC, 5.0)
                if mask is not None:
                    ransac_inliers = int(mask.ravel().sum())

    if min_hamming <= 8 or ransac_inliers >= 16:
        # Render side-by-side match evidence
        evidence_dir.mkdir(parents=True, exist_ok=True)
        img_a = _load_rgb(Path(sig_a["path"]))
        img_b = _load_rgb(Path(sig_b["path"]))
        out_path = evidence_dir / f"{label}.png"
        if img_a is not None and img_b is not None and len(good_matches) >= 8:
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


def analyze_paper_images(
    image_paths: list[Path], paper_id: str, evidence_dir: Path
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Run intra-image copy-move and intra-paper pairwise duplication; return summary + signatures for cross-paper scan."""
    sigs = []
    for p in image_paths:
        s = compute_image_signature(p)
        if s is not None:
            s["paper_id"] = paper_id
            sigs.append(s)

    copymove_hits = []
    for p in image_paths:
        hit = detect_intra_image_copymove(p, evidence_dir, paper_id)
        if hit:
            copymove_hits.append(hit)

    intra_dups = []
    for i in range(len(sigs)):
        for j in range(i + 1, len(sigs)):
            res = compare_two_images(
                sigs[i],
                sigs[j],
                evidence_dir,
                f"{paper_id}_dup_{Path(sigs[i]['path']).stem}_vs_{Path(sigs[j]['path']).stem}",
            )
            if res:
                intra_dups.append(res)

    summary = {
        "images_analyzed": len(sigs),
        "intra_image_copymove_hits": copymove_hits,
        "intra_paper_duplicate_pairs": intra_dups,
    }
    return summary, sigs

