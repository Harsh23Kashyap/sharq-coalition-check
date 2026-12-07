"""Sealed extension run for one cohort configuration: C* against C_min. Usage: run_extension.py <index>"""
import json
import os
import sys
import time

from _common import ADULT_DIR, COHORT, PKG, config_name, integrity
import sharq_coalitions as sc


def guard(pkg, out_path):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        sys.exit("no seal: results/freeze.json is missing")
    changed = integrity.check_seal(pkg)
    if changed:
        sys.exit("seal broken: " + "; ".join(changed))
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")


def timed_scores(rows, util, itemsets, key):
    build = sc.c_star if key == "c_star" else sc.c_min
    n = len(rows)
    t0 = time.perf_counter()
    cache = {}
    for r in rows:
        a = sc.attr(r["element"])
        if a not in cache:
            cache[a] = build(a, itemsets)
        sc.sharq(r["element"], cache[a], util, n)
    return time.perf_counter() - t0


def main(index):
    cfg = COHORT[index]
    out_dir = os.path.join(PKG, "results", "extension")
    out_path = os.path.join(out_dir, f"{config_name(cfg)}.json")
    guard(PKG, out_path)
    bins, sample, support, lift = cfg
    t0 = time.time()
    binned = sc.prepare_adult(sc.load_adult(ADULT_DIR), bins, sample)
    rules = sc.mine_rules(binned, support, lift)
    integrity.append_progress(os.path.join(out_dir, "progress.jsonl"),
                              {"config": config_name(cfg), "step": "mined", "rules": len(rules), "seconds": round(time.time() - t0, 2)})
    util = sc.utilities(rules)
    rows = sc.coalition_table(util)
    itemsets = list(util)
    record = {
        "label": "actual local execution",
        "config": dict(zip(("bins", "sample", "support", "lift"), cfg)),
        "rows_after_prep": len(binned),
        "rules": len(rules),
        "itemsets": len(util),
        "mean_rule_length": sum(len(s) for s, _ in rules) / len(rules) if rules else None,
        "summary": sc.summarize(rows) if rows else None,
        "seconds_scoring_c_star": timed_scores(rows, util, itemsets, "c_star"),
        "seconds_scoring_c_min": timed_scores(rows, util, itemsets, "c_min"),
        "per_element": rows,
        "seconds_total": round(time.time() - t0, 2),
    }
    with integrity.open_new(out_path) as f:
        json.dump(record, f, indent=1)
    integrity.append_progress(os.path.join(out_dir, "progress.jsonl"), {"config": config_name(cfg), "step": "done"})


if __name__ == "__main__":
    main(int(sys.argv[1]))
