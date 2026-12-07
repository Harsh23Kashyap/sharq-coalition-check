"""Primary endpoint and decision from the six cohort outputs, as fixed in PROTOCOL.md."""
import json
import os
import statistics
import sys

from _common import COHORT, PKG, config_name, integrity

SHARE_TARGET, TIE_BAND, EXACT_TOL = 0.10, 0.05, 1e-9


def decide(records):
    shares = [1 - r["summary"]["mean_c_min"] / r["summary"]["mean_c_star"] for r in records]
    worst = max(r["summary"]["max_relative_score_difference"] for r in records)
    by_lift = {r["config"]["lift"]: s for r, s in zip(records, shares)
               if (r["config"]["bins"], r["config"]["sample"], r["config"]["support"]) == (4, 10000, 0.05)}
    if worst > EXACT_TOL:
        decision = "refuted: C_min changed at least one score"
    elif all(s >= SHARE_TARGET for s in shares):
        decision = "supported"
    elif statistics.median(shares) < TIE_BAND:
        decision = "tie: no practical reduction"
    else:
        decision = "inconclusive: some rule sets below the 0.10 share"
    return {
        "removed_share_per_rule_set": dict(zip([config_name(c) for c in COHORT], shares)),
        "median_removed_share": statistics.median(shares),
        "max_relative_score_difference": worst,
        "mechanism_check_lift_0.2_above_lift_0.05": by_lift.get(0.2, 0) > by_lift.get(0.05, 1) if len(by_lift) == 2 else None,
        "naive_above_c_star_all_elements": all(r["summary"]["elements_naive_above_c_star"] == r["summary"]["elements"] for r in records),
        "naive_to_c_star_ratio_at_least_10_where_21_plus_elements": {
            config_name(tuple(r["config"][k] for k in ("bins", "sample", "support", "lift"))): r["summary"]["ratio_naive_to_c_star"] >= 10
            for r in records if r["summary"]["elements"] >= 21},
        "decision": decision,
    }


if __name__ == "__main__":
    out = os.path.join(PKG, "results", "extension-summary.json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    recs = []
    for cfg in COHORT:
        path = os.path.join(PKG, "results", "extension", f"{config_name(cfg)}.json")
        if not os.path.exists(path):
            sys.exit(f"missing cohort output {path}: the result is inconclusive, see Failure handling")
        with open(path) as f:
            recs.append(json.load(f))
    with integrity.open_new(out) as f:
        json.dump(decide(recs), f, indent=1)
