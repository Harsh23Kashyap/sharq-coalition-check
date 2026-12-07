"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def check_claims(data, problems):
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    if [c["id"] for c in data["claims"]] != list(claims):
        problems.append("claim ids or their order differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
            continue
        public = [e for e in src["evidence"] if not e.startswith("private/")]
        if (src["text"], src["display_values"], src["label"], public) != (c["text"], c["display_values"], c["label"], c["evidence"]):
            problems.append(f"claim {c['id']} differs from claims.json")
    return claims


def check_cases(data, claims, problems):
    summary = load("results/extension-summary.json")
    shares = summary["removed_share_per_rule_set"]
    inputs = load("results/extension-validation.json")["inputs"]
    if [c["key"] for c in data["cases"]] != list(shares):
        problems.append("cases differ from the summary's rule sets")
    for case in data["cases"]:
        key = case["key"]
        run = load(case["evidence_file"])
        if case["evidence_file"] != f"results/extension/{key}.json":
            problems.append(f"{key}: evidence file path differs")
        if case["config"] != run["config"]:
            problems.append(f"{key}: config differs from its result file")
        if case["q"] != shares.get(key):
            problems.append(f"{key}: q differs from extension-summary.json")
        if case["q_display"] != "{:#.3g}".format(shares.get(key, -1)) or case["q_display"] not in claims["C2"]["display_values"]:
            problems.append(f"{key}: q display differs from claim C2")
        if case["meets_target"] != (shares.get(key, -1) >= 0.10):
            problems.append(f"{key}: target flag differs")
        if case["evidence_sha256"] != inputs.get(case["evidence_file"]) or case["evidence_sha256"] != sha256(os.path.join(PKG, case["evidence_file"])):
            problems.append(f"{key}: evidence sha256 differs from the validation record or the file")
        missing = [cid for cid in case["claim_ids"] if cid not in claims]
        if missing:
            problems.append(f"{key}: unknown claim ids {missing}")
    if data["median_display"] != "{:#.3g}".format(summary["median_removed_share"]) or data["decision"] != summary["decision"]:
        problems.append("median or decision differs from extension-summary.json")
    if data["target_display"] not in claims["C1"]["display_values"]:
        problems.append("target display is not a C1 display value")


def main():
    with open(DIST) as f:
        data = json.load(f)
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data.get("data_sha256"):
        problems.append("data_sha256 does not match the data body")
    claims = check_claims(data, problems)
    check_cases(data, claims, problems)
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
