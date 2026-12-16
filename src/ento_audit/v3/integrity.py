"""Identity checks shared by the v3 queue, adjudication and publication stages."""

import hashlib
import json
from pathlib import Path
from ento_audit.release import TIERS


def index(rows, stage, tier_key=None):
    result = {}
    for row in rows:
        oid = row["opaque_id"]
        if not oid or Path(oid).name != oid or oid == ".." or oid in result:
            raise ValueError(f"{stage} invalid or duplicate opaque ID {oid!r}")
        if tier_key and row.get(tier_key) not in TIERS:
            raise ValueError(f"{stage} missing or invalid tier for {oid}")
        result[oid] = row
    return result


def require_ids(actual, expected, stage):
    if set(actual) != set(expected):
        raise ValueError(
            f"{stage} missing {len(set(expected) - set(actual))}, unexpected {len(set(actual) - set(expected))} IDs"
        )


def route(tier, paper):
    hard = {
        "excel_digit_splicing",
        "non_psd_excel_matrix",
        "llm_template_leak",
        "flat_cv_sd_template",
        "subpanel_photo_dup",
        "subpanel_photo_duplicate",
    }
    if tier == "L3_misconduct" or any(
        flag.partition(":")[0] in hard for flag in paper.get("tier0_flags", [])
    ):
        return "pro"
    if tier == "L2_serious" or paper.get("high_precision_trigger"):
        return "flash"
    return "sample"


def validate_queues(queue, first, flash, pro, screening):
    qa = index(queue["queue_2a_flash"], "2A queue")
    qb = index(queue["queue_2b_pro"], "2B queue")
    if (
        queue["total_papers"] != len(first)
        or qa.keys() & qb.keys()
        or (qa.keys() | qb.keys()) - first.keys()
    ):
        raise ValueError("Tier 2 queue inconsistent with Tier 1")
    for oid, decision in first.items():
        target = route(decision["triage_tier"], screening[oid])
        if (target == "pro" and oid not in qb) or (target == "flash" and oid not in qa):
            raise ValueError(f"Missing mandatory {target} review for {oid}")
    for oid, row in {**qa, **qb}.items():
        if row["tier1_triage"] != first[oid]["triage_tier"]:
            raise ValueError(f"Stale Tier 2 queue for {oid}")
    require_ids(flash, qa, "Tier 2A")
    escalated = {
        oid
        for oid, r in flash.items()
        if r.get("escalate_to_pro_l3") or r["final_triage_tier"] == "L3_misconduct"
    }
    require_ids(pro, qb.keys() | escalated, "Tier 2B")


def require_locked(locked, audited, size=1000):
    keys = {r["doi"].strip().lower() for r in locked}
    if (
        len(locked) != size
        or len(keys) != size
        or not all(keys)
        or not keys.issubset(audited)
    ):
        raise ValueError(
            f"Expected {size} distinct locked DOIs with complete audit coverage"
        )


def checkpoint_path(directory, item, prompt, schema, model):
    """Bind a response to the actual model inputs, including files read on demand."""
    digest = hashlib.sha256(
        json.dumps([item, prompt, schema, model], sort_keys=True).encode()
    )
    for name in ("packet_path", "trimmed_text_path", "text_path"):
        if item.get(name):
            digest.update(hashlib.sha256(Path(item[name]).read_bytes()).digest())
    for path in item.get("selective_figures", []):
        digest.update(hashlib.sha256(Path(path).read_bytes()).digest())
    return directory / (digest.hexdigest() + ".json")


def checked_result(result, oid):
    if result.get("opaque_id") != oid:
        raise ValueError(f"Response ID mismatch for {oid}")
    return result
