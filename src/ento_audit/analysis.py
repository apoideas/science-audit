"""Descriptive, record-level comparisons for the two Lean v3 releases."""

from collections import Counter

# Preserve the order used to pair donors with perturbations in the original pipeline.
EXPECTED_LEVEL = {
    "grim_impossible_pct": 3,
    "shuffled_identical_table": 3,
    "synthetic_step_table": 3,
    "tortured_and_impossible_bio": 3,
    "invalid_yates_chi2_reversal": 2,
}
TIERS = {
    "clean": 0,
    "minor_hygiene": 1,
    "L2_minor": 2,
    "L2_serious": 2,
    "L3_misconduct": 3,
}
ROUTES = ("Tier1_SingleTurn_Flash", "Tier2A_Flash", "Tier2B_Pro")


def split_control(identifier):
    parts = identifier.split("/", 2)
    if (
        len(parts) != 3
        or parts[0] != "SYNTH"
        or parts[1] not in EXPECTED_LEVEL
        or not parts[2].startswith("10.")
        or "/" not in parts[2]
    ):
        raise ValueError("Unrecognized synthetic identifier")
    return parts[1], parts[2].strip().lower()


def cross_tab(rows, key):
    table = {}
    for row in rows:
        table.setdefault(str(row[key]), Counter())[row["final_triage_tier"]] += 1
    return {k: dict(counts) for k, counts in table.items()}


def rank_profile(papers):
    """Count flags in fixed rank blocks and mark boundaries that split ties."""
    blocks = []
    for start in range(0, len(papers), 100):
        group = papers[start : start + 100]
        end = start + len(group)
        blocks.append(
            {
                "first": start + 1,
                "last": end,
                "cutoff": group[-1]["cited_by_count"],
                "split_tie": end < len(papers)
                and group[-1]["cited_by_count"] == papers[end]["cited_by_count"],
                "serious": sum(r["final_triage_tier"] == "L2_serious" for r in group),
                "l3": sum(r["final_triage_tier"] == "L3_misconduct" for r in group),
            }
        )
    return blocks


def describe(papers, rows):
    controls = [r for r in rows if r["cohort"] == "synthetic_control"]
    challenges = {}
    for row in controls:
        kind, donor = split_control(row["doi"])
        outcomes = challenges.setdefault(kind, [])
        outcomes.append(
            {
                "donor": donor,
                "tier": row["final_triage_tier"],
                "level": row["final_evidence_level"],
            }
        )
    profile = rank_profile(papers)
    stages = cross_tab(papers, "adjudicated_by")
    years = [r["publication_year"] for r in papers]
    return {
        "year_range": [min(years), max(years)],
        "citation_range": [papers[-1]["cited_by_count"], papers[0]["cited_by_count"]],
        "by_level": cross_tab(papers, "final_evidence_level"),
        "by_stage": stages,
        "stage_totals": {key: sum(values.values()) for key, values in stages.items()},
        "level_three_by_stage": cross_tab(
            [r for r in papers if r["final_evidence_level"] == 3], "adjudicated_by"
        ),
        "challenges": challenges,
        "rank_blocks": profile,
        "l3_by_decile": [block["l3"] for block in profile],
        "split_boundaries": sum(b["split_tie"] for b in profile),
    }


def combine(groups, identifiers):
    def pool(key):
        result = {}
        for g in groups.values():
            for category, counts in g[key].items():
                result.setdefault(category, Counter()).update(counts)
        return {k: dict(counts) for k, counts in result.items()}

    challenges = {}
    donors = set()
    for kind, expected in EXPECTED_LEVEL.items():
        runs = [r for g in groups.values() for r in g["challenges"].get(kind, [])]
        donors.update(r["donor"] for r in runs)
        challenges[kind] = {
            "target": expected,
            "runs": len(runs),
            "triage_matches": sum(TIERS[r["tier"]] == expected for r in runs),
            "level_matches": sum(r["level"] == expected for r in runs),
        }
    by_stage = pool("by_stage")
    return {
        "rows": sum(
            g["empirical"] + sum(sum(c.values()) for c in g["controls"].values())
            for g in groups.values()
        ),
        "empirical": sum(g["empirical"] for g in groups.values()),
        "controls": sum(
            sum(sum(c.values()) for c in g["controls"].values())
            for g in groups.values()
        ),
        "by_level": pool("by_level"),
        "by_stage": by_stage,
        "stage_totals": {k: sum(c.values()) for k, c in by_stage.items()},
        "level_three_by_stage": pool("level_three_by_stage"),
        "challenges": challenges,
        "templates": len(challenges),
        "distinct_donors": len(donors),
        "donors_in_empirical": len(donors & identifiers),
        "triage_matches": sum(c["triage_matches"] for c in challenges.values()),
        "level_matches": sum(c["level_matches"] for c in challenges.values()),
        "tier_totals": dict(
            sum((Counter(g["tiers"]) for g in groups.values()), Counter())
        ),
    }
