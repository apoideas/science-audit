"""Run Scientific Literature paper-processing (process_paper.py) on all 20 locked Phase 0 papers."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

PROCESS_SCRIPT = "/Users/tuckerchambers/.gemini/config/plugins/scientific-literature/skills/paper_processing/scripts/process_paper.py"


def main() -> None:
    cohort = json.loads(Path("data/sourcing/phase0_locked_20.json").read_text(encoding="utf-8"))
    for idx, p in enumerate(cohort, 1):
        pdir = Path(p["local_dir"])
        out_dir = pdir / "processed"
        manifest = out_dir / "paper_manifest.json"
        if manifest.exists():
            print(f"[{idx:02d}/20] {p['paper_id']} already processed.")
            continue
        print(f"[{idx:02d}/20] Decomposing {p['paper_id']} ({p['doi']})...", flush=True)
        cmd = [
            "uv",
            "run",
            PROCESS_SCRIPT,
            "--paper_dir",
            str(pdir.resolve()),
            "--output_dir",
            str(out_dir.resolve()),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print(f"  WARN {p['paper_id']} exit={res.returncode}: {res.stderr[-300:]}")
        else:
            print(f"  OK {p['paper_id']}")


if __name__ == "__main__":
    main()
