"""Recalculate E267 Table S2 from the exact workbook specified in the ledger."""

from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
import openpyxl
from ento_audit.fulltext import referrals


def compare(path):
    source = referrals()["E267"]["issues"][0]["additional_source"]
    if sha256(path.read_bytes()).hexdigest() != source["sha256"]:
        raise ValueError("Unexpected E267 workbook")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    counts = Counter()
    try:
        for row in book["data"].iter_rows(min_row=3, max_col=25, values_only=True):
            for j, value in enumerate(row[17:25]):
                if value is None:
                    continue
                inputs = row[2 + j * 2 : min(4 + j * 2, 17)]
                mean = sum(inputs) / len(inputs)
                counts["populated"] += 1
                if not math.isclose(mean, value, rel_tol=1e-9, abs_tol=1e-12):
                    counts["outside_tolerance"] += 1
                if min(mean, value) > 0 and max(mean / value, value / mean) >= 2:
                    counts["twofold"] += 1
    finally:
        book.close()
    return counts


if __name__ == "__main__":
    print(json.dumps(compare(Path(sys.argv[1])), indent=2))
