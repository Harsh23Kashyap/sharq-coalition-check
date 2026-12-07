"""Independent validator for the SHARQ C_min extension on UCI Adult.

Written from the raw outputs, PROTOCOL.md and the paper's definitions (arXiv 2412.18522v1,
Section 3.1 eq. optcoal1 and optcoal2, Section 5.2 naive count). Standard library only; it does
not import anything from src/ or scripts/.

Usage: python3 validate/validate_extension.py [output name, default extension-validation.json]
The record is written with exclusive create, so an existing record is never overwritten.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import re
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
ADULT = os.path.join(ROOT, "cache", "datasets", "uci-adult")
SCORE_TOL = 1e-9
TARGET_Q = 0.10
TIE_MEDIAN = 0.05
RATIO_FLOOR = 10
RATIO_MIN_ELEMENTS = 21


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(path):
    return os.path.relpath(path, PKG)


def parse_protocol(text):
    section = text.split("## Evaluation cohort", 1)[1].split("\n## ", 1)[0]
    cohort = []
    for b, s, sup, lift in re.findall(r"^\d+\.\s+(\d+),\s+([\d,]+),\s+([\d.]+),\s+([\d.]+)\s*$", section, re.M):
        cohort.append({"name": f"bins{b}-sample{s.replace(',', '')}-support{sup}-lift{lift}",
                       "config": {"bins": int(b), "sample": int(s.replace(",", "")), "support": float(sup), "lift": float(lift)}})
    dev = re.search(r"development slice \(bins (\d+), sample ([\d,]+), support ([\d.]+), lift ([\d.]+)\)", section)
    dev_name = f"bins{dev.group(1)}-sample{dev.group(2).replace(',', '')}-support{dev.group(3)}-lift{dev.group(4)}"
    held = re.search(r"The other \d+ \(([^)]*)\) stay held out", section).group(1)
    held_tokens = []
    for part in held.split(";"):
        key, value = part.strip().split(" ", 1)
        held_tokens.append(f"{key}{value.replace(',', '')}-" if key != "lift" else f"lift{value}")
    return cohort, dev_name, held_tokens


def load_bundle():
    inputs = {}

    def read_json(path):
        inputs[rel(path)] = sha256(path)
        with open(path) as f:
            return json.load(f)

    with open(os.path.join(PKG, "PROTOCOL.md"), encoding="utf-8") as f:
        protocol = f.read()
    inputs["PROTOCOL.md"] = sha256(os.path.join(PKG, "PROTOCOL.md"))
    cohort, dev_name, held_tokens = parse_protocol(protocol)
    ext = os.path.join(PKG, "results", "extension")
    files = {c["name"]: read_json(os.path.join(ext, c["name"] + ".json")) for c in cohort}
    summary = read_json(os.path.join(PKG, "results", "extension-summary.json"))
    progress_path = os.path.join(ext, "progress.jsonl")
    inputs[rel(progress_path)] = sha256(progress_path)
    with open(progress_path) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    receipts = {}
    for i in range(len(cohort)):
        path = os.path.join(ext, f"receipt-{i}.json.gz")
        inputs[rel(path)] = sha256(path)
        with gzip.open(path, "rt") as f:
            r = json.load(f)
        receipts[i] = {"returncode": r.get("returncode"), "timed_out": r.get("timed_out"),
                       "input_sha256": {os.path.basename(k): v for k, v in r.get("input_sha256", {}).items()}}
    with open(os.path.join(PKG, "FEASIBILITY.md"), encoding="utf-8") as f:
        feas = f.read()
    inputs["FEASIBILITY.md"] = sha256(os.path.join(PKG, "FEASIBILITY.md"))
    stated = {name: re.search(rf"{re.escape(name)} ([0-9a-f]{{64}})", feas).group(1) for name in ("adult.data", "adult.test")}
    actual = {name: sha256(os.path.join(ADULT, name)) for name in ("adult.data", "adult.test")}
    freeze = read_json(os.path.join(PKG, "results", "freeze.json"))
    sealed_now = {f: sha256(os.path.join(PKG, f)) for f in freeze["files"]}
    listing = sorted(f for f in os.listdir(ext) if f.endswith(".json"))
    return {"cohort": cohort, "dev_name": dev_name, "held_tokens": held_tokens, "files": files, "summary": summary,
            "progress": progress, "receipts": receipts, "stated_sha": stated, "actual_sha": actual,
            "freeze": freeze["files"], "sealed_now": sealed_now, "listing": listing}, inputs


def close(a, b, tol=1e-12):
    return isinstance(a, (int, float)) and isinstance(b, (int, float)) and math.isclose(a, b, rel_tol=tol, abs_tol=1e-300)


def attr_of(element):
    return element.split("_", 1)[0]


def check_rule_set(name, spec, data, out):
    def add(check, ok, detail=""):
        out.append({"name": f"{name}: {check}", "ok": bool(ok), "detail": detail})

    add("config matches PROTOCOL cohort", data.get("config") == spec["config"], json.dumps(data.get("config")))
    per = data.get("per_element", [])
    s = data.get("summary", {})
    names = [p["element"] for p in per]
    add("element names unique", len(names) == len(set(names)), f"{len(set(names))} of {len(names)}")
    add("elements count equals per_element length", s.get("elements") == len(per), f"{s.get('elements')} vs {len(per)}")
    values = {}
    for n in names:
        values.setdefault(attr_of(n), set()).add(n)
    total = math.prod(len(v) + 1 for v in values.values())
    bad_naive = [p["element"] for p in per if p["naive"] != total // (len(values[attr_of(p["element"])]) + 1)]
    add("naive equals prod over other attributes of (|E_a| + 1)", not bad_naive, f"{len(per) - len(bad_naive)} of {len(per)} match; {len(values)} attributes")
    bad_attr = []
    for a in values:
        rows = [(p["naive"], p["c_star"], p["c_min"]) for p in per if attr_of(p["element"]) == a]
        if len(set(rows)) != 1:
            bad_attr.append(a)
    add("counts equal within an attribute (sets built once per attribute)", not bad_attr, ",".join(bad_attr))
    sub = [p["element"] for p in per if not (0 < p["c_min"] <= p["c_star"] <= p["naive"])]
    add("0 < |C_min| <= |C*| <= naive for every element (C_min is a subset of C*)", not sub, ",".join(sub))
    finite = all(math.isfinite(p["sharq_star"]) and math.isfinite(p["sharq_min"]) for p in per)
    add("scores finite", finite)
    n = len(per) or 1
    mean_naive = math.fsum(p["naive"] for p in per) / n
    mean_star = math.fsum(p["c_star"] for p in per) / n
    mean_min = math.fsum(p["c_min"] for p in per) / n
    add("mean_naive recomputed", close(s.get("mean_naive"), mean_naive), f"{mean_naive}")
    add("mean_c_star recomputed", close(s.get("mean_c_star"), mean_star), f"{mean_star}")
    add("mean_c_min recomputed", close(s.get("mean_c_min"), mean_min), f"{mean_min}")
    add("ratio_naive_to_c_star recomputed", close(s.get("ratio_naive_to_c_star"), mean_naive / mean_star))
    add("ratio_c_star_to_c_min recomputed", close(s.get("ratio_c_star_to_c_min"), mean_star / mean_min))
    above = sum(p["naive"] > p["c_star"] for p in per)
    add("elements_naive_above_c_star recomputed", s.get("elements_naive_above_c_star") == above, f"{above} of {len(per)}")
    sealed_diff = max((abs(p["sharq_star"] - p["sharq_min"]) / max(1.0, abs(p["sharq_star"])) for p in per), default=0.0)
    add("max_relative_score_difference recomputed", close(s.get("max_relative_score_difference"), sealed_diff, 1e-6) or s.get("max_relative_score_difference") == sealed_diff, f"{sealed_diff:.3e}")
    zero = [p["element"] for p in per if p["sharq_star"] == 0]
    plain = max((abs(p["sharq_star"] - p["sharq_min"]) / abs(p["sharq_star"]) for p in per if p["sharq_star"] != 0), default=0.0)
    add("no zero C* score, so plain relative difference is defined", not zero, ",".join(zero))
    add("plain relative difference |star-min|/|star| within 1e-9", plain <= SCORE_TOL, f"{plain:.3e}")
    q = 1 - mean_min / mean_star
    return {"q": q, "elements": len(per), "mean_naive": mean_naive, "mean_c_star": mean_star, "sealed_diff": sealed_diff,
            "above_all": above == len(per), "rules": data.get("rules")}


def run_checks(b):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    cohort = b["cohort"]
    names = [c["name"] for c in cohort]
    add("PROTOCOL lists 6 cohort rule sets", len(cohort) == 6, ", ".join(names))
    add("split: development slice is not in the cohort", b["dev_name"] not in names, b["dev_name"])
    expected_listing = sorted(n + ".json" for n in names)
    add("split: results/extension holds exactly the 6 cohort files", b["listing"] == expected_listing, ", ".join(b["listing"]))
    held_hits = [f for f in b["listing"] for t in b["held_tokens"] if t in f]
    add("split: no held-out configuration was run", not held_hits, ", ".join(b["held_tokens"]))
    per_set = {}
    for spec in cohort:
        per_set[spec["name"]] = check_rule_set(spec["name"], spec, b["files"][spec["name"]], checks)
    order = [p["config"] for p in b["progress"] if p.get("step") == "mined"]
    add("progress order matches PROTOCOL run order", order == names, " > ".join(order))
    done = [p["config"] for p in b["progress"] if p.get("step") == "done"]
    add("progress has one done line per rule set, in order", done == names and len(b["progress"]) == 2 * len(names), f"{len(b['progress'])} lines")
    mined = {p["config"]: p.get("rules") for p in b["progress"] if p.get("step") == "mined"}
    bad_rules = [n for n in names if mined.get(n) != per_set[n]["rules"]]
    add("rule counts agree between progress log and outputs", not bad_rules, ",".join(bad_rules))
    s = b["summary"]
    q = {n: per_set[n]["q"] for n in names}
    rep_q = s.get("removed_share_per_rule_set", {})
    add("summary lists the same 6 rule sets", sorted(rep_q) == sorted(names))
    bad_q = [n for n in names if not (n in rep_q and abs(rep_q[n] - q[n]) <= 1e-12)]
    add("primary endpoint q = 1 - mean|C_min|/mean|C*| recomputed per rule set", not bad_q, "; ".join(f"{n} {q[n]:.6f}" for n in names))
    median = statistics.median(q.values())
    add("median q recomputed", isinstance(s.get("median_removed_share"), (int, float)) and abs(s["median_removed_share"] - median) <= 1e-12, f"{median:.6f}")
    max_diff = max(per_set[n]["sealed_diff"] for n in names)
    add("overall max relative score difference recomputed", close(s.get("max_relative_score_difference"), max_diff, 1e-6) or s.get("max_relative_score_difference") == max_diff, f"{max_diff:.3e}")
    lift_hi = next(n for n in names if n.endswith("support0.05-lift0.2") and n.startswith("bins4-sample10000"))
    lift_lo = next(n for n in names if n.endswith("support0.05-lift0.05") and n.startswith("bins4-sample10000"))
    mech = q[lift_hi] > q[lift_lo]
    add("mechanism check recomputed (q at lift 0.2 above q at lift 0.05)", s.get("mechanism_check_lift_0.2_above_lift_0.05") is mech, f"{q[lift_hi]:.6f} vs {q[lift_lo]:.6f}")
    above_all = all(per_set[n]["above_all"] for n in names)
    add("naive above |C*| for every element recomputed", s.get("naive_above_c_star_all_elements") is above_all)
    ratio = {n: per_set[n]["mean_naive"] / per_set[n]["mean_c_star"] >= RATIO_FLOOR for n in names if per_set[n]["elements"] >= RATIO_MIN_ELEMENTS}
    add("ratio >= 10 on rule sets with 21+ elements recomputed", s.get("naive_to_c_star_ratio_at_least_10_where_21_plus_elements") == ratio, f"{sum(ratio.values())} of {len(ratio)}")
    if max_diff > SCORE_TOL:
        decision = "refuted"
    elif all(v >= TARGET_Q for v in q.values()):
        decision = "supported"
    elif median < TIE_MEDIAN:
        decision = "tie"
    else:
        decision = "inconclusive"
    reported = str(s.get("decision", "")).split(":", 1)[0].strip()
    add("decision recomputed with the PROTOCOL rule order", reported == decision, f"recomputed {decision}, reported {reported}")
    for i, r in b["receipts"].items():
        add(f"receipt-{i}: exit 0, no timeout", r["returncode"] == 0 and r["timed_out"] is False)
        add(f"receipt-{i}: input hashes equal FEASIBILITY.md", all(r["input_sha256"].get(k) == v for k, v in b["stated_sha"].items()))
    add("hash: cached adult.data and adult.test equal FEASIBILITY.md", b["actual_sha"] == b["stated_sha"])
    changed = [f for f, h in b["freeze"].items() if b["sealed_now"].get(f) != h]
    add("hash: every sealed file still matches results/freeze.json", not changed, f"{len(b['freeze']) - len(changed)} of {len(b['freeze'])}")
    recomputed = {"primary_endpoint": {"removed_share_per_rule_set": q, "rule_sets_at_or_above_0.10": sum(v >= TARGET_Q for v in q.values()),
                                       "rule_sets": len(q), "median_removed_share": median},
                  "max_relative_score_difference": max_diff, "elements_total": sum(per_set[n]["elements"] for n in names),
                  "mechanism_check": mech, "decision": decision}
    return checks, recomputed


def corruptions():
    def first(b):
        return b["files"][b["cohort"][0]["name"]]

    def reorder_progress(b):
        mined = [i for i, p in enumerate(b["progress"]) if p.get("step") == "mined"]
        p = b["progress"]
        p[mined[0]], p[mined[1]] = p[mined[1]], p[mined[0]]

    def reorder_column(b):
        per = first(b)["per_element"]
        stars = [p["c_star"] for p in per][::-1]
        for p, v in zip(per, stars):
            p["c_star"] = v

    def swap_q(b):
        rq = b["summary"]["removed_share_per_rule_set"]
        k = list(rq)
        rq[k[0]], rq[k[3]] = rq[k[3]], rq[k[0]]

    def score_change(b):
        p = first(b)["per_element"][0]
        p["sharq_min"] = p["sharq_star"] * (1 + 1e-6)

    def count_change(b):
        first(b)["per_element"][2]["c_min"] += 1

    def q_change(b):
        k = list(b["summary"]["removed_share_per_rule_set"])[3]
        b["summary"]["removed_share_per_rule_set"][k] = 0.1001

    def drop_element(b):
        first(b)["per_element"].pop(2)

    def add_held_out(b):
        b["listing"] = sorted(b["listing"] + ["bins5-sample10000-support0.05-lift0.05.json"])

    def drop_rule_set(b):
        k = list(b["summary"]["removed_share_per_rule_set"])[3]
        del b["summary"]["removed_share_per_rule_set"][k]

    def flip_decision(b):
        b["summary"]["decision"] = "supported: q at least 0.10 on all 6"

    def flip_mechanism(b):
        b["summary"]["mechanism_check_lift_0.2_above_lift_0.05"] = False

    def flip_element_attr(b):
        p = first(b)["per_element"][-1]
        p["element"] = "race_" + p["element"].split("_", 1)[1]

    def flip_config_label(b):
        first(b)["config"]["lift"] = 0.2

    def hash_change(b):
        b["actual_sha"]["adult.data"] = "0" * 64

    def seal_change(b):
        k = next(iter(b["sealed_now"]))
        b["sealed_now"][k] = "f" * 64

    return [("reorder: swap two rule sets in the progress log", reorder_progress),
            ("reorder: reverse the c_star column against its elements", reorder_column),
            ("reorder: swap two rule sets' q values in the summary", swap_q),
            ("score change: one C_min score moved by 1e-6 relative", score_change),
            ("score change: one |C_min| count plus 1", count_change),
            ("score change: one reported q set to 0.1001", q_change),
            ("membership change: drop one element from a rule set", drop_element),
            ("membership change: add a held-out configuration file", add_held_out),
            ("membership change: drop a rule set from the summary", drop_rule_set),
            ("label flip: decision relabelled supported", flip_decision),
            ("label flip: mechanism check relabelled false", flip_mechanism),
            ("label flip: one element relabelled to another attribute", flip_element_attr),
            ("label flip: config lift relabelled 0.2", flip_config_label),
            ("hash change: adult.data digest altered", hash_change),
            ("hash change: one sealed file digest altered", seal_change)]


def main():
    out_name = sys.argv[1] if len(sys.argv) > 1 else "extension-validation.json"
    bundle, inputs = load_bundle()
    checks, recomputed = run_checks(bundle)
    tests = []
    for label, mutate in corruptions():
        planted = copy.deepcopy(bundle)
        mutate(planted)
        try:
            failed = [c["name"] for c in run_checks(planted)[0] if not c["ok"]]
        except Exception as exc:  # a crash on corrupted input also counts as a rejection
            failed = [f"raised {type(exc).__name__}"]
        tests.append({"name": label, "rejected": bool(failed), "failed_checks": failed[:4]})
    record = {"validator": "validate/validate_extension.py", "inputs": inputs,
              "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
              "checks": checks, "corruption_tests": tests, "recomputed": recomputed,
              "scope": "recomputes from the per-element arrays; |C*|, |C_min| and the scores are not re-derived from mined rules here (the clean rerun covers that path)"}
    path = os.path.join(PKG, "results", out_name)
    with open(path, "x") as f:
        json.dump(record, f, indent=1)
    print(f"passed={record['passed']} checks={sum(c['ok'] for c in checks)}/{len(checks)} "
          f"corruptions_rejected={sum(t['rejected'] for t in tests)}/{len(tests)} decision={recomputed['decision']}")
    for c in checks:
        if not c["ok"]:
            print("FAILED", c["name"], c["detail"])
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
