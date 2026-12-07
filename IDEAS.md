# Ideas

## Candidates

1. C_min (chosen): drop the one-element-removed subsets of rules that lack attr(e) from C*. Exact by the same zero-utility argument as the paper's proposition, and it keeps C*'s property of depending only on attr(e). Development slice: 25.6% fewer coalitions per element, scores unchanged.
2. Exact against Stirling weights: measure how often the released code's approximate weights reorder elements across rule sets. Not chosen: on the first 2,000 released rules Kendall tau is 0.9964 over 34 elements with the same top 5, so the likely outcome is a tie.
3. Two-sided lift filter: the paper's footnote inverts lifts of 1 or less before thresholding, while the released code keeps only lift at least 1 + threshold. Count the rules each filter keeps and the change in the top 5 elements. Not chosen: it changes the rule set, not the scoring method.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is SHARQ itself: Section 3.1 defines C* and proves SHARQ* = SHARQ, and Algorithm 1 builds C* per attribute. The closest earlier work it cites is Livshits et al., arXiv 1904.08679 (Shapley values of tuples in query answering). Whether a later paper already prunes C* this way is unknown.

## Chosen hypothesis

For every element e of an Adult rule set, SHARQ computed over C_min(attr(e)) equals SHARQ over C*(attr(e)) within 1e-9 relative, and C_min holds at least 10% fewer coalitions per element than C* on each of the 6 cohort rule sets.

Mechanism: a one-element-removed subset S of a rule without attr(e) has nonzero marginal only if S is itself a rule element set or S plus e is one; both are already in C_min. Apriori itemsets are closed under subsets, but the confidence filter (0.5) and the lift filter remove many sub-rules, so many of those subsets carry no rule. The removed share therefore tracks how many sub-rules the filters drop.

Mechanism check: at bins 4, 10,000 rows and support 0.05, the removed share is larger at lift threshold 0.2 than at 0.05, because the stricter filter keeps fewer sub-rules.

Outcomes that can be told apart:
- supported: no score moves beyond 1e-9 and every rule set loses at least 10%;
- tie: median removed share below 5%;
- refuted: any score moves beyond 1e-9;
- inconclusive: scores hold but some rule set loses less than 10% while the median is at least 5%, or a configuration fails.
