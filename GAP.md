# Gap: SHARQ (arXiv 2412.18522v1, SIGMOD 2025)

## Demonstrated

- SHARQ scores each data element (an attribute and value pair) by its Shapley contribution to the interestingness of a rule set. Utility of a coalition S is I(R_S), the maximum IS score sqrt(support * lift) over the rules whose element set is exactly S, and 0 when there is none.
- SHARQ* keeps only coalitions that are a rule's element set or that set minus one element, without attr(e). The Section 3.1 proposition proves SHARQ* equals SHARQ, because every pruned coalition has zero utility with and without e.
- Figure 4a: on Adult, 2.6M naive coalitions against 13.2K SHARQ* coalitions per element on average, over 14 rule sets (563 to 471,474 rules, 21 to 34 elements, Table 5). Over all six datasets there are 1,531 executions.
- Assumptions: rows are sampled (2K to 10K) and numeric columns binned (3 to 5 bins) before Apriori; configurations that ran over 8 hours were dropped; naive running times were never measured, so the comparison is in coalition counts.

## Reproducible here

- Coalition counts are deterministic functions of a rule set, so no timing study is needed. On this laptop one Adult configuration (bins 4, 10,000 rows, support 0.2) mines 2,690 rules in about 1 second (`results/baseline/`).
- The authors released one Adult rule set (71,390 rules). Its first 2,000 rules replay through the released code and through our reimplementation with identical C* sets on every attribute (private replay, numbers in BASELINE_FIDELITY.md).
- Not reproducible here: the exact 14 rule sets (per-instance configurations beyond the generator are not released, and the official UCI files sample different rows), the five other datasets (not needed), and wall-clock times for the naive method (the paper did not measure them either).

## Weakness

- C* holds coalitions that cannot change any score. For a rule whose element set lacks attr(e), its one-element-removed subsets matter only when they are themselves rule element sets or complete another rule into a rule that contains e. Both cases are already covered by the rule element sets without attr(e) and by the rules with their attr(e) element removed. Call that smaller set C_min. On our development slice C_min holds 259.6 coalitions per element against 349.1 for C*, 25.6% fewer, with scores equal to 8.7e-16 relative. On the first 2,000 released rules the reduction is 23.9% (703.6 against 924.3).
- The running example does not follow from the stated definition. With R_S holding the rules whose element set is exactly S and weight |S|!(|E|-|S|-1)!/|E|!, the six elements score e1 = -0.53, e2 = 0.53, e3 = e4 = 3.45 and e5 = e6 = 4.67 (asserted in `tests/test_coalitions.py`); the paper prints -0.6, -0.05, -0.05, -0.05, 4.6 and 4.6. The Table 3 IS column equals support times lift without the square root (r1: 0.2 * 5.25 = 1.05), and the displayed formula divides by |E| where the example divides by 6!.
- The released code weights coalitions of size 3 or more with a Stirling approximation (e = 2.71, pi = 3.14, rounded down). On the first 2,000 released rules, the exact and released scores of 34 elements have Kendall tau 0.9964 and the same top 5, so the ranking effect is small on that slice.
- Reported counts disagree with each other: 45, 66 and 67 rule-set instances in different sections, and Adult-ACS at 6.7M naive coalitions in the text against 6.7K on the Figure 4a bar.

## Prior work

- Search: not searched (quick depth).
- The paper itself is the nearest work: C* in Section 3.1 is the published pruning, and C_min reuses its zero-utility argument. In the sections read, the paper does not drop the one-element-removed subsets of rules that lack attr(e); Section 3.3 (multi-element SHARQ*) was only skimmed, so a related step there is not ruled out.
- Closest earlier work met in the reading: Livshits, Bertossi, Kimelfeld and Sebag, "The Shapley value of tuples in query answering", arXiv 1904.08679, where tuples rather than elements are the players.

## Outcomes

- Useful: on all 6 cohort rule sets C_min changes no score by more than 1e-9 relative and removes at least 10% of the C* coalitions per element.
- Tie: the median removed share is below 5%, so the extra coalitions do not matter in practice.
- Failure: any score moves by more than 1e-9 relative (the argument or the code is wrong), or a cohort configuration cannot finish, which makes the result inconclusive.
