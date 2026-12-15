"""Expand shared OpenAlex v2 sourcing pool (pages 2-4 across 2020-2026 subfield 1109 + 16 entomology ISSNs).

Produces ~3,000 fresh open-access post-2020 entomology candidates in data/v2/sourcing/oa_*.json
for Waves 2, 3, and 4 at <$0.01 total OpenAlex metadata cost.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from ento_audit.phase1_source import ENTO_ISSNS, OPENALEX_CLI, SELECT_FIELDS

OUT_DIR = Path("data/v2/sourcing")


def fetch_page(filter_expr: str, out_file: Path, page: int, per_page: int = 100) -> int:
    if out_file.exists() and out_file.stat().st_size > 200:
        try:
            n = len(json.loads(out_file.read_text(encoding="utf-8")).get("results", []))
            print(f"  [cached] {out_file.name}: {n} works")
            return n
        except Exception:
            pass
    cmd = [
        "uv", "run", OPENALEX_CLI, "filter", "works",
        "--filter", filter_expr,
        "--sort", "cited_by_count:desc",
        "--per-page", str(per_page),
        "--page", str(page),
        "--select", SELECT_FIELDS,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"  [WARN] failed {out_file.name}: {res.stderr[:240]}")
        return 0
    try:
        data = json.loads(res.stdout)
        results = data.get("results", [])
        out_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
        print(f"  [fetched] {out_file.name}: {len(results)} works")
        return len(results)
    except Exception as exc:
        print(f"  [WARN] parse failed {out_file.name}: {exc}")
        return 0


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    total = 0

    # 1. Subfield 1109 (Insect Science) pages 2-4 for every year 2020-2026
    for yr in range(2020, 2027):
        flt = f"primary_topic.subfield.id:subfields/1109,is_oa:true,type:article,is_retracted:false,publication_year:{yr}"
        for page in (2, 3, 4):
            total += fetch_page(flt, OUT_DIR / f"oa_1109_{yr}_p{page}.json", page=page)

    # 2. Curated dedicated entomology journals pages 2-4 across 3 year brackets
    issn_filter = "|".join(ENTO_ISSNS)
    for tag, yspan in [("2020-2022", "2020-2022"), ("2023-2024", "2023-2024"), ("2025-2026", "2025-2026")]:
        flt = f"primary_location.source.issn:{issn_filter},is_oa:true,type:article,is_retracted:false,publication_year:{yspan}"
        for page in (2, 3, 4):
            total += fetch_page(flt, OUT_DIR / f"oa_entojournals_{tag}_p{page}.json", page=page)

    # 3. Retracted controls page 2 (subfield 1109, 2020-2026)
    flt_ret = "primary_topic.subfield.id:subfields/1109,is_retracted:true,publication_year:2020-2026"
    total += fetch_page(flt_ret, OUT_DIR / "oa_retracted_1109_p2.json", page=2)

    print(f"\nDONE expanding OpenAlex v2 pool: {total} total raw work records across {len(list(OUT_DIR.glob('oa_*.json')))} files.")


if __name__ == "__main__":
    main()
