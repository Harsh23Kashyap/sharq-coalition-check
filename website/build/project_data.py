"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
TARGET = 0.10

# Cohort order and titles follow PROTOCOL.md; the q display strings are claim C2's.
CASES = [
    ("bins4-sample10000-support0.15-lift0.05", "Support 0.15", ["C8", "C10"]),
    ("bins4-sample10000-support0.1-lift0.05", "Support 0.1", []),
    ("bins4-sample2000-support0.05-lift0.05", "Sample 2,000", []),
    ("bins3-sample10000-support0.05-lift0.05", "Bins 3", ["C8", "C4"]),
    ("bins4-sample10000-support0.05-lift0.2", "Lift 0.2", ["C7"]),
    ("bins4-sample10000-support0.05-lift0.05", "Bins 4, support 0.05, lift 0.05", ["C7"]),
]
COMMON_CLAIMS = ["C2", "C3", "C5", "C19", "C20"]


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def q_display(q):
    return "{:#.3g}".format(q)


def public_evidence(evidence):
    return [e for e in evidence if not e.startswith("private/")]


def build_cases(summary, inputs, claims_by_id):
    shares = summary["removed_share_per_rule_set"]
    assert list(shares) == [key for key, _, _ in CASES], "cohort order differs from the summary"
    cases = []
    for key, title, extra in CASES:
        rel = f"results/extension/{key}.json"
        run = load(rel)
        q = shares[key]
        shown = q_display(q)
        assert shown in claims_by_id["C2"]["display_values"], f"{key}: q {shown} is not a C2 display value"
        rows_claim = "C17"
        assert run["rows_after_prep"] in (9422, 1879), f"{key}: rows after preparation not covered by C17"
        cases.append({
            "key": key, "title": title, "config": run["config"], "q": q, "q_display": shown,
            "meets_target": q >= TARGET, "claim_ids": COMMON_CLAIMS + extra + [rows_claim],
            "evidence_file": rel, "evidence_sha256": inputs[rel],
        })
    return cases


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    inputs = {}
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
        inputs.update(rec["inputs"])
    claims = load("claims.json")["claims"]
    claims_by_id = {c["id"]: c for c in claims}
    summary = load("results/extension-summary.json")
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{"id": c["id"], "text": c["text"], "display_values": c["display_values"], "label": c["label"],
                    "evidence": public_evidence(c["evidence"])} for c in claims],
        "cases": build_cases(summary, inputs, claims_by_id),
        "target_display": "0.10",
        "median_display": q_display(summary["median_removed_share"]),
        "decision": summary["decision"],
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
