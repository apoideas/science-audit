"""Score Table 2 under the retrospective patterns reported in the E944 archive."""

from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
import hashlib
import json
from pathlib import Path
import re
import sys

import pymupdf

PDF_HASH = "e50780da3014c430897066abe391cb48c7fdf49f4c9e287ca46c6ec643eceae7"
PATTERNS = [
    [3, 2, 6, 7, 5, 8, 10, 2, 8, 3],
    [1, 1, 3, 5, 3, 5, 8, 10, 2, 5],
    [2, 3, 5, 6, 4, 6, 9, 8, 4, 2],
]


def score(row, pattern):
    hits = 0
    for i, ((mean, sd), rate) in enumerate(zip(row, pattern, strict=True)):
        if mean:
            value = Decimal(mean) * rate / 100
            rounding = ROUND_DOWN if i == 0 else ROUND_HALF_UP
            hits += value.quantize(Decimal(sd), rounding=rounding) == Decimal(sd)
    return hits


def evaluate(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PDF_HASH:
        raise ValueError("Publisher PDF revision mismatch")
    with pymupdf.open(path) as doc:
        table = doc[4].get_text().split("\nTotal\n")[0].replace(",", "")
    cells = re.findall(r"^(?:nd$|([\d.]+) ± ([\d.]+))", table, re.M)
    if len(cells) != 230 or sum(bool(c[0]) for c in cells) != 154:
        raise ValueError("Review Table 2 layout before scoring")
    rows = []
    for start in range(0, len(cells), 10):
        row = cells[start : start + 10]
        scores = [score(row, p) for p in PATTERNS]
        rows.append(
            dict(
                row=start // 10 + 1,
                detected=sum(bool(c[0]) for c in row),
                pattern_hits=scores,
            )
        )
    return dict(pdf_sha256=PDF_HASH, patterns=PATTERNS, rows=rows)


if __name__ == "__main__":
    print(json.dumps(evaluate(Path(sys.argv[1])), indent=2))
