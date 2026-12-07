"""Discriminating-power check on the development slice (one calculation, run before the seal)."""
import json
import os
import sys

from _common import DEV_SLICE, PKG, config_name, integrity

FLOOR = 0.6

if __name__ == "__main__":
    out = os.path.join(PKG, "results", "discriminating-power.json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    with open(os.path.join(PKG, "results", "baseline", f"{config_name(DEV_SLICE)}.json")) as f:
        dev = json.load(f)
    s = dev["summary"]
    per_element = [1 - r["c_min"] / r["c_star"] for r in dev["per_element"]]
    lower = {n: 0.05 ** (1 / n) for n in range(3, 11)}
    record = {
        "label": "authored diagnostic",
        "dev_slice": config_name(DEV_SLICE),
        "dev_removed_share": 1 - s["mean_c_min"] / s["mean_c_star"],
        "dev_removed_share_per_element_min_max": [min(per_element), max(per_element)],
        "dev_naive_above_c_star": f'{s["elements_naive_above_c_star"]} of {s["elements"]}',
        "dev_ratio_naive_to_c_star": s["ratio_naive_to_c_star"],
        "one_sided_95_lower_bound_if_all_n_pass": lower,
        "precision_floor": FLOOR,
        "smallest_cohort_clearing_floor": min(n for n, b in lower.items() if b >= FLOOR),
    }
    with integrity.open_new(out) as f:
        json.dump(record, f, indent=1)
    print(json.dumps(record, indent=1))
