"""v2 Parallel Paper Decomposition (4 local workers running synchronous process_paper.py subprocesses)."""

from __future__ import annotations

import argparse
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

PROCESS_SCRIPT = "/Users/tuckerchambers/.gemini/config/plugins/scientific-literature/skills/paper_processing/scripts/process_paper.py"


def _process_one(item: tuple[str, Path]) -> tuple[str, str, str]:
    oid, pdir = item
    out_dir = pdir / "processed"
    if (out_dir / "paper_manifest.json").exists():
        return oid, "skip", ""
    cmd = [
        "uv", "run", PROCESS_SCRIPT,
        "--paper_dir", str(pdir.resolve()),
        "--output_dir", str(out_dir.resolve()),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return oid, "warn", res.stderr[-220:]
    return oid, "ok", ""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wave", type=int, default=1)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    manifest = json.loads(Path(f"data/v2/wave{args.wave}/blind_manifest.json").read_text(encoding="utf-8"))
    unique_dirs: list[tuple[str, Path]] = []
    seen: set[str] = set()
    for item in manifest:
        ld = str(Path(item["local_dir"]).resolve())
        if ld not in seen:
            seen.add(ld)
            unique_dirs.append((item["opaque_id"], Path(item["local_dir"])))

    ok = skip = warn = 0
    print(f"Decomposing {len(unique_dirs)} unique Wave {args.wave} papers across {args.workers} local workers...", flush=True)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(_process_one, it) for it in unique_dirs]
        for idx, fut in enumerate(as_completed(futs), 1):
            oid, status, msg = fut.result()
            if status == "ok":
                ok += 1
            elif status == "skip":
                skip += 1
            else:
                warn += 1
                print(f"  WARN {oid}: {msg}", flush=True)
            if idx % 25 == 0 or idx == len(unique_dirs):
                print(f"  [{idx:03d}/{len(unique_dirs)}] newly_processed={ok}, pre_existing={skip}, warnings={warn}", flush=True)

    print(f"\nWave {args.wave} decomposition DONE: total={len(unique_dirs)}, ok={ok}, pre_existing={skip}, warnings={warn}")


if __name__ == "__main__":
    main()
