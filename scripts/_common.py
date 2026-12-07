"""Shared paths and the toolkit import for the runners."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit"))
ADULT_DIR = os.environ.get("ADULT_DIR", os.path.join(PKG, "..", "..", "cache", "datasets", "uci-adult"))
sys.path.insert(0, os.path.abspath(TOOLKIT))
sys.path.insert(0, os.path.join(PKG, "src"))

from prt import integrity  # noqa: E402

# Configurations of the Adult evaluation-set generator: one parameter varied around (bins 4, sample 10000,
# support 0.05, lift 0.05). Keys are (bins, sample, support, lift).
DEV_SLICE = (4, 10000, 0.2, 0.05)
COHORT = [
    (4, 10000, 0.15, 0.05),
    (4, 10000, 0.1, 0.05),
    (4, 2000, 0.05, 0.05),
    (3, 10000, 0.05, 0.05),
    (4, 10000, 0.05, 0.2),
    (4, 10000, 0.05, 0.05),
]


def config_name(cfg):
    bins, sample, support, lift = cfg
    return f"bins{bins}-sample{sample}-support{support}-lift{lift}"
