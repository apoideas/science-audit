"""Prepare clean, blinded manuscript text + Tier 0 context packets for Tier 1 parallel AI screening."""

from __future__ import annotations

import json
import re
from pathlib import Path


def strip_retraction_headers(text: str) -> str:
    """Remove publisher retraction banners/notices so positive controls are evaluated on scientific content."""
    # Remove standalone lines that are retraction watermarks or retraction notice banners
    lines = text.splitlines()
    cleaned = []
    skip_notice = False
    for line in lines:
        low = line.strip().lower()
        if re.match(r"^(retracted(\s+article)?|withdrawn)\s*[:\-–]?$", low):
            continue
        if "this article has been retracted" in low or "retraction note" in low:
            skip_notice = True
            continue
        if skip_notice and (low.startswith("--- page") or low.startswith("abstract") or low.startswith("introduction")):
            skip_notice = False
        if skip_notice:
            continue
        # Strip leading RETRACTED ARTICLE: prefix from title line
        line = re.sub(r"\bRETRACTED(\s+ARTICLE)?\s*[:\-–]\s*", "", line, flags=re.IGNORECASE)
        line = re.sub(r"\[Retracted\]\s*", "", line, flags=re.IGNORECASE)
        cleaned.append(line)
    return "\n".join(cleaned)


def main() -> None:
    t0 = json.loads(Path("reports/tier0_summary.json").read_text(encoding="utf-8"))
    cited_ret_path = Path("reports/cited_retractions_full.json")
    cited_ret = json.loads(cited_ret_path.read_text(encoding="utf-8")) if cited_ret_path.exists() else {}
    cohort = {x["paper_id"]: x for x in json.loads(Path("data/sourcing/phase0_locked_20.json").read_text(encoding="utf-8"))}

    out_dir = Path("data/tier1_inputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    index = []
    for p in t0["papers"]:
        pid = p["paper_id"]
        pdir = Path(cohort[pid]["local_dir"])
        proc = pdir / "processed"
        txt_files = sorted(f for f in proc.glob("main.txt")) or sorted(
            f for f in proc.glob("*.txt") if not f.name.endswith(".parsed.txt")
        )
        raw_text = txt_files[0].read_text(encoding="utf-8", errors="ignore") if txt_files else ""
        blinded = strip_retraction_headers(raw_text)

        # Keep up to 70k chars (plenty for full Methods + Results + Discussion + Tables; truncate giant reference tails if needed)
        if len(blinded) > 70_000:
            blinded = blinded[:62_000] + "\n\n[... TRUNCATED MIDDLE/LONG REFERENCES ...]\n\n" + blinded[-8_000:]

        txt_out = out_dir / f"{pid}_blinded.txt"
        txt_out.write_text(blinded, encoding="utf-8")

        cr = cited_ret.get(pid, {})
        # Build strictly blinded Tier 0 packet (NO cohort, NO _ground_truth_rw!)
        t0_packet = {
            "paper_id": pid,
            "doi": p["doi"],
            "publication_year": p["publication_year"],
            "journal": p["journal"],
            "title": re.sub(r"^(RETRACTED(\s+ARTICLE)?\s*[:\-–]\s*|\[Retracted\]\s*)", "", p["title"] or "", flags=re.IGNORECASE),
            "tier0_flags": p["tier0_flags"],
            "statcheck": p["stats"]["statcheck"],
            "p_clustering": p["stats"]["p_clustering"],
            "entomology_design": p["stats"]["entomology_design"],
            "images_summary": {
                "images_analyzed": p["images"]["images_analyzed"],
                "copymove_hits": p["images"]["intra_image_copymove_hits"],
                "intra_paper_dups": p["images"]["intra_paper_duplicate_pairs"],
            },
            "rawdata_summary": p["rawdata"],
            "tortured_phrases": p["tortured_phrases"],
            "cited_retractions_openalex": cr.get("retracted_refs", []),
            "bio_repro": p["bio_repro"],
            "blinded_text_path": str(txt_out.resolve()),
            "processed_dir": str(proc.resolve()),
        }
        pkt_out = out_dir / f"{pid}_tier0_packet.json"
        pkt_out.write_text(json.dumps(t0_packet, indent=2), encoding="utf-8")
        index.append({"paper_id": pid, "packet_path": str(pkt_out.resolve()), "text_path": str(txt_out.resolve())})

    (out_dir / "index.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
    print(f"Prepared {len(index)} blinded Tier 1 input packets in {out_dir}")


if __name__ == "__main__":
    main()
