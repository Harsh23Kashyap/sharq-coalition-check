"""Running example of arXiv 2412.18522v1 (Tables 2 and 3) and the C_min exactness argument."""
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import sharq_coalitions as sc

E1, E2, E3 = "relationship_unmarried", "hours-per-week_40-50", "age_44-53"
E4, E5, E6 = "income_>=50K", "age_31-44", "income_<50K"
# Table 3 IS column, already in units of 1e-2.
UTIL = {
    frozenset({E3, E2, E1, E4}): 105.0,
    frozenset({E3, E2, E4}): 102.0,
    frozenset({E6, E5}): 105.0,
    frozenset({E6, E5, E1}): 70.0,
}
ELEMENTS = [E1, E2, E3, E4, E5, E6]


def full(e):
    return sc.sharq(e, set(sc.naive_coalitions(e, ELEMENTS)), UTIL, len(ELEMENTS))


def test_weights_sum_to_one_over_sizes():
    n = 6
    assert sum(math.comb(n - 1, s) * sc.weight(s, n) for s in range(n)) == pytest.approx(1.0)


def test_hand_values_under_stated_definition():
    assert full(E5) == pytest.approx(105 / 30 + 70 / 60)
    assert full(E6) == pytest.approx(105 / 30 + 70 / 60)
    assert full(E1) == pytest.approx((105 - 102) / 60 + (70 - 105) / 60)
    assert full(E2) == pytest.approx((105 + 102 - 105 - 70) / 60)
    assert full(E3) == pytest.approx((105 + 102) / 60)
    assert full(E4) == pytest.approx((105 + 102) / 60)


@pytest.mark.parametrize("e", ELEMENTS)
def test_c_star_and_c_min_match_full_enumeration(e):
    itemsets = list(UTIL)
    a = sc.attr(e)
    assert sc.sharq(e, sc.c_star(a, itemsets), UTIL, 6) == pytest.approx(full(e))
    assert sc.sharq(e, sc.c_min(a, itemsets), UTIL, 6) == pytest.approx(full(e))
    assert sc.c_min(a, itemsets) <= sc.c_star(a, itemsets)
    assert len(sc.c_min(a, itemsets)) <= len(itemsets)


def test_naive_count_formula():
    assert sc.naive_count(E1, ELEMENTS) == 3 * 3 * 2
    assert sc.naive_count(E5, ELEMENTS) == 2 * 2 * 3
    assert sc.naive_count(E5, ELEMENTS) == sum(1 for _ in sc.naive_coalitions(E5, ELEMENTS))


def test_mined_rules_small_table():
    import pandas as pd
    df = pd.DataFrame({"a": ["x", "x", "x", "y"] * 25, "b": ["p", "p", "q", "q"] * 25, "c": ["u", "u", "u", "v"] * 25})
    rules = sc.mine_rules(df, 0.2, 0.05)
    util = sc.utilities(rules)
    for row in sc.coalition_table(util):
        assert row["sharq_star"] == pytest.approx(row["sharq_min"])
        assert row["c_min"] <= row["c_star"]
