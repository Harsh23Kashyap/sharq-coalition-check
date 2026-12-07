"""Baseline on the development slice only: naive coalition counts against C* (Figure 4a ordering)."""
import json
import os
import sys
import time

from _common import ADULT_DIR, DEV_SLICE, PKG, config_name, integrity
import sharq_coalitions as sc


def main(out_dir):
    out_path = os.path.join(out_dir, f"{config_name(DEV_SLICE)}.json")
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    progress = os.path.join(out_dir, "progress.jsonl")
    bins, sample, support, lift = DEV_SLICE
    t0 = time.time()
    binned = sc.prepare_adult(sc.load_adult(ADULT_DIR), bins, sample)
    rules = sc.mine_rules(binned, support, lift)
    integrity.append_progress(progress, {"step": "mined", "rules": len(rules), "seconds": round(time.time() - t0, 2)})
    util = sc.utilities(rules)
    rows = sc.coalition_table(util)
    exact = []
    for r in rows:
        if r["naive"] <= 200000:
            full = sc.sharq(r["element"], set(sc.naive_coalitions(r["element"], [x["element"] for x in rows])), util, len(rows))
            exact.append(abs(full - r["sharq_star"]) / max(1.0, abs(full)))
    record = {
        "label": "actual local execution",
        "config": dict(zip(("bins", "sample", "support", "lift"), DEV_SLICE)),
        "rows_after_prep": len(binned),
        "columns": list(binned.columns),
        "rules": len(rules),
        "itemsets": len(util),
        "mean_rule_length": sum(len(s) for s, _ in rules) / len(rules),
        "summary": sc.summarize(rows),
        "full_enumeration_checked_elements": len(exact),
        "full_enumeration_max_relative_difference": max(exact) if exact else None,
        "per_element": rows,
        "seconds": round(time.time() - t0, 2),
    }
    with integrity.open_new(out_path) as f:
        json.dump(record, f, indent=1)
    integrity.append_progress(progress, {"step": "done", "out": os.path.relpath(out_path, PKG), "seconds": record["seconds"]})
    print(json.dumps({k: record[k] for k in ("rules", "itemsets", "mean_rule_length", "summary", "full_enumeration_checked_elements",
                                             "full_enumeration_max_relative_difference", "seconds")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "baseline"))
