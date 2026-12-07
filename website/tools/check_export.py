"""Check a downloaded case record against the site data, claims.json and the raw result files.

Usage, from the package folder: python3 website/tools/check_export.py <case-record.json>
Exit 0 when every check passes, 1 otherwise. Standard library only.
"""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TARGET = 0.10


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def site_data():
    for rel in ("website/dist/data.json", "website/public/data.json"):
        if os.path.exists(os.path.join(PKG, rel)):
            return load(rel)
    raise SystemExit("FAIL no site data.json found")


def check_case(name, case, data_cases, validation_inputs, fails):
    if not isinstance(case, dict):
        fails.append(f"{name}: not an object")
        return []
    key = case.get("key")
    if key not in data_cases:
        fails.append(f"{name}: {key!r} is not one of the 6 cohort rule sets")
        return []
    rel = f"results/extension/{key}.json"
    if case.get("evidence_file") != rel:
        fails.append(f"{name}: evidence file is not {rel}")
        return []
    path = os.path.join(PKG, rel)
    digest = sha256(path)
    if case.get("evidence_sha256") != digest or validation_inputs.get(rel) != digest:
        fails.append(f"{name}: evidence sha256 does not match the file and the validation record")
    run = load(rel)
    if case.get("config") != run["config"]:
        fails.append(f"{name}: config differs from {rel}")
    per = run["per_element"]
    q = 1 - (sum(e["c_min"] for e in per) / len(per)) / (sum(e["c_star"] for e in per) / len(per))
    got = case.get("q")
    if not isinstance(got, (int, float)) or abs(got - q) > 1e-12 * max(1.0, abs(q)):
        fails.append(f"{name}: q {got} differs from {q} recomputed from per_element")
    if case.get("q_display") != "{:#.3g}".format(q):
        fails.append(f"{name}: q display {case.get('q_display')!r} differs from the recomputed value")
    if case.get("meets_target") is not (q >= TARGET):
        fails.append(f"{name}: target flag differs from q >= {TARGET}")
    for field in ("title", "claim_ids"):
        if case.get(field) != data_cases[key].get(field):
            fails.append(f"{name}: {field} differs from the site data")
    return list(case.get("claim_ids") or [])


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip())
        return 2
    with open(argv[1]) as f:
        record = json.load(f)
    fails = []
    data = site_data()
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data.get("data_sha256"):
        fails.append("site data.json does not match its own data_sha256")
    for field, want in (("schema", 1), ("kind", "sharq-cmin-case-record"), ("package_version", data["package_version"]),
                        ("data_sha256", data["data_sha256"]), ("target_display", data["target_display"]), ("decision", data["decision"])):
        if record.get(field) != want:
            fails.append(f"{field} is {record.get(field)!r}, expected {want!r}")
    if not isinstance(record.get("exported_at"), str):
        fails.append("exported_at missing")
    claim_ids = {c["id"] for c in load("claims.json")["claims"]}
    exported_ids = record.get("claim_ids") or []
    unknown = [i for i in exported_ids if i not in claim_ids]
    if unknown:
        fails.append(f"claim ids not in claims.json: {unknown}")
    data_cases = {c["key"]: c for c in data["cases"]}
    inputs = load("results/extension-validation.json")["inputs"]
    needed = check_case("case", record.get("case"), data_cases, inputs, fails)
    if record.get("compare") is not None:
        needed += check_case("compare", record["compare"], data_cases, inputs, fails)
        if record["compare"].get("key") == (record.get("case") or {}).get("key"):
            fails.append("compare repeats the selected rule set")
    missing = sorted(set(needed) - set(exported_ids))
    if missing:
        fails.append(f"claim_ids lacks {missing}")
    for line in fails:
        print("FAIL", line)
    print("export check", "FAIL" if fails else "PASS", f"({os.path.basename(argv[1])})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
