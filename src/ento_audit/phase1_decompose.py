"""Decompose all newly downloaded locked Phase 1 papers synchronously via Scientific Literature paper-processing."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

PROCESS_SCRIPT = "/Users/tuckerchambers/.gemini/config/plugins/scientific-literature/skills/paper_processing/scripts/process_paper.py"


def main() -> None:
    manifest_path = Path("data/phase1/blind_manifest.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    # Deduplicate by unique local_dir (synthetic controls reuse a donor paper's local_dir!)
    unique_dirs: list[tuple[str, Path]] = []
    seen: set[str] = set()
    for item in manifest:
        ld = str(Path(item["local_dir"]).resolve())
        if ld not in seen:
            seen.add(ld)
            unique_dirs.append((item["opaque_id"], Path(item["local_dir"])))

    already = 0
    done = 0
    warned = 0
    for idx, (oid, pdir) in enumerate(unique_dirs, 1):
        out_dir = pdir / "processed"
        if (out_dir / "paper_manifest.json").exists():
            already += 1
            continue
        print(f"[{idx:03d}/{len(unique_dirs)}] Decomposing {oid} ({pdir.name})...", flush=True)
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
            warned += 1
            print(f"  WARN {oid} exit={res.returncode}: {res.stderr[-250:]}")
        else:
            done += 1
            if done % 10 == 0:
                print(f"  Progress: {done} newly decomposed, {already} pre-existing, {warned} warnings", flush=True)

    print(f"\nPhase 1 decomposition complete: total_unique={len(unique_dirs)}, newly_processed={done}, pre_existing={already}, warnings={warned}")


if __name__ == "__main__":
    main()
