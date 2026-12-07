"""Coalition sets and exact SHARQ scores for association rule sets.

Reimplemented from the equations of arXiv 2412.18522v1 (Sections 2.2 and 3.1); no released code is copied.
An element is the string "<attribute>_<value>"; the attribute is the text before the first underscore.
"""
import math
import os
from collections import Counter
from itertools import product

import pandas as pd
from efficient_apriori import apriori

ADULT_COLUMNS = [
    "age", "workclass", "fnlwgt", "education", "education-num", "marital-status", "occupation",
    "relationship", "race", "sex", "capital-gain", "capital-loss", "hours-per-week", "native-country", "income",
]
DISTINCT_LIMIT = 10


def attr(element):
    return element.split("_", 1)[0]


def load_adult(directory):
    """UCI Adult train and test files concatenated: 48,842 rows."""
    frames = []
    for name, skip in (("adult.data", 0), ("adult.test", 1)):
        frames.append(pd.read_csv(os.path.join(directory, name), header=None, names=ADULT_COLUMNS,
                                  skipinitialspace=True, skiprows=skip))
    df = pd.concat(frames, ignore_index=True)
    df["income"] = df["income"].str.rstrip(".")
    return df


def columns_over_budget(df, bins, max_total):
    """Columns dropped once the running element budget is exceeded (paper setup: at most 40 elements)."""
    total, dropped = 0, []
    for col in df.columns:
        width = min(df[col].nunique(), bins)
        if total + width > max_total:
            dropped.append(col)
        else:
            total += width
    return dropped


def prepare_adult(df, bins, sample, seed=1, max_total=40):
    df = df.fillna(0)
    if sample is not None and sample <= len(df):
        df = df.sample(sample, random_state=seed).reset_index(drop=True)
    df = df[(df["occupation"] != "?") & (df["workclass"] != "?")]
    df = df.drop(columns=["education", "marital-status", "fnlwgt"])
    if max_total is not None:
        df = df.drop(columns=columns_over_budget(df, bins, max_total))
    binned = pd.DataFrame(index=df.index)
    for col in df.columns:
        if df[col].nunique() > DISTINCT_LIMIT and pd.api.types.is_numeric_dtype(df[col]):
            binned[col] = pd.cut(df[col], bins, duplicates="drop").astype(str)
        else:
            binned[col] = df[col].astype(str)
    return binned.dropna()


def mine_rules(binned, min_support, lift_threshold):
    """Apriori (efficient-apriori defaults: confidence 0.5, length 8), lift >= 1 + threshold, IS score."""
    transactions = [tuple(f"{c}_{v}" for c, v in zip(binned.columns, row)) for row in binned.itertuples(index=False)]
    _, rules = apriori(transactions, min_support=min_support)
    kept = []
    for r in rules:
        if r.lift >= 1 + lift_threshold:
            kept.append((frozenset(r.lhs + r.rhs), math.sqrt(r.support * r.lift)))
    return kept


def utilities(rules):
    """I(R_S) with max aggregation over the rules whose element set is exactly S, in units of 1e-2."""
    best = {}
    for elements, score in rules:
        value = score * 100
        if value > best.get(elements, float("-inf")):
            best[elements] = value
    return best


def elements_of(itemsets):
    return sorted(set().union(*itemsets)) if itemsets else []


def naive_count(element, elements):
    """Valid coalitions for the element: product over the other attributes of (values + 1)."""
    per_attr = Counter(attr(x) for x in elements)
    return math.prod(n + 1 for a, n in per_attr.items() if a != attr(element))


def c_star(attribute, itemsets):
    """C*(e, E) of Section 3.1: rule sets and rule sets minus one element, without the attribute."""
    out = set()
    for s in itemsets:
        if attribute not in {attr(x) for x in s}:
            out.add(s)
            out.update(s - {x} for x in s)
        else:
            out.add(frozenset(x for x in s if attr(x) != attribute))
    return out


def c_min(attribute, itemsets):
    """Rule sets without the attribute, plus rule sets with their element of that attribute removed."""
    out = set()
    for s in itemsets:
        if attribute not in {attr(x) for x in s}:
            out.add(s)
        else:
            out.add(frozenset(x for x in s if attr(x) != attribute))
    return out


def weight(size, n):
    return math.factorial(size) * math.factorial(n - size - 1) / math.factorial(n)


def sharq(element, coalitions, util, n):
    """Exact Shapley weights |S|!(|E|-|S|-1)!/|E|! over the given coalitions."""
    total = 0.0
    for s in coalitions:
        gain = util.get(s | {element}, 0.0) - util.get(s, 0.0)
        if gain:
            total += weight(len(s), n) * gain
    return total


def naive_coalitions(element, elements):
    """Every valid coalition: at most one value per attribute other than attr(element)."""
    a = attr(element)
    groups = {}
    for x in elements:
        if attr(x) != a:
            groups.setdefault(attr(x), []).append(x)
    for pick in product(*[[None] + vals for vals in groups.values()]):
        yield frozenset(x for x in pick if x is not None)


def coalition_table(util):
    """Per element: naive count, |C*|, |C_min| and the SHARQ scores over C* and C_min."""
    itemsets = list(util)
    elements = elements_of(itemsets)
    n = len(elements)
    star_by_attr, min_by_attr = {}, {}
    rows = []
    for e in elements:
        a = attr(e)
        if a not in star_by_attr:
            star_by_attr[a] = c_star(a, itemsets)
            min_by_attr[a] = c_min(a, itemsets)
        rows.append({
            "element": e,
            "naive": naive_count(e, elements),
            "c_star": len(star_by_attr[a]),
            "c_min": len(min_by_attr[a]),
            "sharq_star": sharq(e, star_by_attr[a], util, n),
            "sharq_min": sharq(e, min_by_attr[a], util, n),
        })
    return rows


def summarize(rows):
    mean = lambda key: sum(r[key] for r in rows) / len(rows)
    diffs = [abs(r["sharq_star"] - r["sharq_min"]) / max(1.0, abs(r["sharq_star"])) for r in rows]
    return {
        "elements": len(rows),
        "mean_naive": mean("naive"),
        "mean_c_star": mean("c_star"),
        "mean_c_min": mean("c_min"),
        "ratio_naive_to_c_star": mean("naive") / mean("c_star"),
        "ratio_c_star_to_c_min": mean("c_star") / mean("c_min"),
        "elements_naive_above_c_star": sum(r["naive"] > r["c_star"] for r in rows),
        "max_relative_score_difference": max(diffs),
    }
