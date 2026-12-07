"""The extension runner checks the seal and never overwrites an output."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import run_extension
from analyze_extension import decide
from _common import integrity


def fake_package(tmp_path):
    (tmp_path / "PROTOCOL.md").write_text("sealed\n")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    return tmp_path


def test_missing_seal_refuses(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        run_extension.guard(str(tmp_path), str(tmp_path / "out.json"))


def test_changed_file_refuses(tmp_path):
    pkg = fake_package(tmp_path)
    (pkg / "PROTOCOL.md").write_text("edited after the seal\n")
    with pytest.raises(SystemExit, match="seal broken"):
        run_extension.guard(str(pkg), str(pkg / "out.json"))


def test_existing_output_refuses(tmp_path):
    pkg = fake_package(tmp_path)
    (pkg / "out.json").write_text("{}")
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        run_extension.guard(str(pkg), str(pkg / "out.json"))


def test_intact_seal_passes(tmp_path):
    pkg = fake_package(tmp_path)
    run_extension.guard(str(pkg), str(pkg / "out.json"))


def test_open_new_never_overwrites(tmp_path):
    path = tmp_path / "r.json"
    path.write_text("first")
    with pytest.raises(FileExistsError):
        integrity.open_new(str(path))


def record(bins, sample, support, lift, star, mini, diff=0.0):
    return {"config": {"bins": bins, "sample": sample, "support": support, "lift": lift},
            "summary": {"mean_c_star": star, "mean_c_min": mini, "max_relative_score_difference": diff,
                        "elements_naive_above_c_star": 20, "elements": 20,
                        "ratio_naive_to_c_star": 50.0}}


def test_decision_rules():
    base = [record(4, 10000, 0.05, 0.05, 100, 80), record(4, 10000, 0.05, 0.2, 100, 70)]
    assert decide(base)["decision"] == "supported"
    assert decide(base)["mechanism_check_lift_0.2_above_lift_0.05"] is True
    assert decide([record(4, 10000, 0.05, 0.05, 100, 99)] * 2)["decision"].startswith("tie")
    assert decide(base + [record(4, 2000, 0.05, 0.05, 100, 95)])["decision"].startswith("inconclusive")
    assert decide([record(4, 10000, 0.05, 0.05, 100, 80, diff=1e-6)])["decision"].startswith("refuted")
