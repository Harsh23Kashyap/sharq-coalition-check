"""Compare the clean rerun in private/rerun-1 with the first run, by the PROTOCOL.md rerun tolerance.

Counts, labels and every non-score field must match exactly; SHARQ scores within 1e-9 relative;
timings are excluded. Standard library only. Writes results/rerun.json with exclusive create.
"""
import gzip
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = os.path.join(PKG, "private", "rerun-1")
TIMING = {"seconds", "seconds_total", "seconds_scoring_c_star", "seconds_scoring_c_min"}
SCORES = {"sharq_star", "sharq_min"}
DIFF_FIELDS = {"max_relative_score_difference"}
REL_TOL = 1e-9


def walk(a, b, path, out, stats):
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            out.append({"path": path, "first": sorted(a), "rerun": sorted(b)})
        for k in sorted(set(a) & set(b)):
            if k in TIMING:
                stats["excluded"] += 1
                continue
            walk(a[k], b[k], f"{path}.{k}", out, stats)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append({"path": path, "first": len(a), "rerun": len(b)})
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", out, stats)
    else:
        key = path.rsplit(".", 1)[-1]
        stats["fields"] += 1
        if key in SCORES and isinstance(a, float) and isinstance(b, float):
            stats["scores"] += 1
            stats["scores_bit_identical"] += a == b
            if not math.isclose(a, b, rel_tol=REL_TOL, abs_tol=0.0):
                out.append({"path": path, "first": a, "rerun": b})
        elif key in DIFF_FIELDS and isinstance(a, float) and isinstance(b, float):
            if abs(a - b) > REL_TOL:
                out.append({"path": path, "first": a, "rerun": b})
        elif a != b or type(a) is not type(b):
            out.append({"path": path, "first": a, "rerun": b})


def load(base, rel):
    with open(os.path.join(base, rel)) as f:
        return json.load(f) if rel.endswith(".json") else [json.loads(x) for x in f if x.strip()]


def main():
    out_path = os.path.join(PKG, "results", "rerun.json")
    first_dir = PKG
    names = sorted(f for f in os.listdir(os.path.join(PKG, "results", "extension")) if f.endswith(".json"))
    rels = [f"results/extension/{n}" for n in names] + ["results/extension/progress.jsonl", "results/extension-summary.json"]
    diffs, stats = [], {"fields": 0, "scores": 0, "scores_bit_identical": 0, "excluded": 0}
    for rel in rels:
        if not os.path.exists(os.path.join(NEW, rel)):
            diffs.append({"path": rel, "first": "present", "rerun": "missing"})
            continue
        walk(load(first_dir, rel), load(NEW, rel), rel, diffs, stats)
    receipts = []
    for i in range(len(names)):
        rel = f"results/extension/receipt-{i}.json.gz"
        with gzip.open(os.path.join(NEW, rel), "rt") as f:
            r = json.load(f)
        with gzip.open(os.path.join(PKG, rel), "rt") as f:
            o = json.load(f)
        same_inputs = sorted(r["input_sha256"].values()) == sorted(o["input_sha256"].values())
        receipts.append(r["returncode"] == 0 and r["timed_out"] is False and same_inputs)
        if not receipts[-1]:
            diffs.append({"path": rel, "first": "exit 0, same input hashes", "rerun": "different"})
    record = {
        "label": "clean rerun",
        "environment": "the locked environment/.venv built from environment/uv.lock (no new build); python -B -s with PYTHONDONTWRITEBYTECODE=1 and PYTHONPYCACHEPREFIX set to an empty directory, so no bytecode was read from or written to __pycache__; sealed files copied unchanged into private/rerun-1 (prt check-seal PASS there before the run)",
        "directory": "private/rerun-1",
        "commands": [
            "for i in 0 1 2 3 4 5: cd <repo>/toolkit && python3 -B -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=<new>/nopyc PRT_TOOLKIT=<repo>/toolkit ADULT_DIR=<adult> <pkg>/environment/.venv/bin/python -B -s <new>/scripts/with_receipt.py <new>/results/extension/receipt-$i.json.gz <adult>/adult.data <adult>/adult.test -- <pkg>/environment/.venv/bin/python -B -s <new>/scripts/run_extension.py $i",
            "cd <repo>/toolkit && python3 -B -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=<new>/nopyc PRT_TOOLKIT=<repo>/toolkit ADULT_DIR=<adult> <pkg>/environment/.venv/bin/python -B -s <new>/scripts/analyze_extension.py",
            "python3 -B validate/compare_rerun.py",
        ],
        "paths": {"<repo>": "professor-research root", "<pkg>": "this package directory", "<new>": "<pkg>/private/rerun-1", "<adult>": "<repo>/cache/datasets/uci-adult"},
        "methods_and_controls": "C_min scoring (method) and SHARQ* over C* (control) for all 6 cohort rule sets, then the summary and decision",
        "compared": rels + [f"results/extension/receipt-{i}.json.gz (exit code, input hashes)" for i in range(len(names))],
        "excluded_fields": sorted(TIMING),
        "tolerances": {"counts, labels, config, element names, means, ratios, q, decision": "exact",
                       "sharq_star, sharq_min": "relative 1e-9", "max_relative_score_difference": "absolute 1e-9"},
        "fields_compared": stats["fields"],
        "scores_compared": stats["scores"],
        "scores_bit_identical": stats["scores_bit_identical"],
        "timing_fields_excluded": stats["excluded"],
        "matched": not diffs,
        "differences": diffs[:50],
        "not_rerun": ["the baseline development slice (scripts/run_baseline.py, outside the seal)", "the 4 held-out configurations (unrun by PROTOCOL.md)"],
    }
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(f"matched={record['matched']} fields={stats['fields']} scores={stats['scores']} "
          f"bit_identical={stats['scores_bit_identical']} differences={len(diffs)}")
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
