# Paper selection: Susan B. Davidson, University of Pennsylvania

Checked 2026-12-02. Speed-first rule: at most two candidates, the feasibility gate is applied in order, and the first paper that passes is chosen. Both candidates come from her 2024 to 2025 papers listed by OpenAlex (author A5081006850). Scores are my judgments, not measurements.

<!-- slopscan-ignore: ai-vocab -->
## Candidate 1: Holistic Query Approximation via RL Modeling (HARLM)

- Venue and year: Proceedings of the VLDB Endowment 18(6), pages 1635 to 1648, February 2025. DOI https://doi.org/10.14778/3725688.3725695. An earlier version by the same four authors is arXiv 2401.17059v1, "Learning Approximation Sets for Exploratory Queries".
- Authors (Crossref): Susan B. Davidson (University of Pennsylvania), Tova Milo, Kathy Razmadze, Gal Zeevi (Tel Aviv University). Davidson is first of four; the list is alphabetical.
- Open access: https://www.vldb.org/pvldb/vol18/p1635-razmadze.pdf, under CC BY-NC-ND 4.0 (PVLDB footer).
- Code: https://github.com/GalZeevi/HARLM at commit a5814570878d2c9728b16428846deb2a997b24e0. The repository has no LICENSE file (shallow clone checked).
- Data: Flights (IDEBench), IMDB-JOB (join-order-benchmark) and MAS. The README points MAS to http://academic.research.microsoft.com/. I did not check the data licenses because the gate failed on compute first.

### Feasibility gate (Candidate 1)
- Authorship: pass.
- Access: pass.
- Artifact: code exists but has no license, so it could run only in private/.
- Data: Flights and IMDB-JOB are public downloads; MAS access not checked.
- Compute fit: fail. Training uses Ray reinforcement learning (PPO, A3C or APEX_DQN per the README) against a live PostgreSQL or MySQL database (data_access_v3.py). The paper reports computations of "up to an hour", and up to 30 minutes for HARLM-light, on a 24-core Xeon server with 96 GB RAM and 2 RTX 3090 GPUs. One run plus a clean rerun cannot fit in 30 CPU minutes on the laptop.
- Scale: answer quality depends on the training budget and the workload, so a cut-down run may not show the paper's gap (judgment).
- Result: fail (compute fit).

### Substance scores (Candidate 1)
Scientific value 22/30, centrality 22/25, headroom 12/20, scale invariance 6/15, application and fit 4/10. Total 66/100.

## Candidate 2: SHARQ: Explainability Framework for Association Rules on Relational Data

- Venue and year: Proceedings of the ACM on Management of Data (SIGMOD 2025), DOI https://doi.org/10.1145/3709726. Open version arXiv 2412.18522v1 (24 Dec 2024), comment "Accepted to SIGMOD, 2025".
- Authors (arXiv source author block): Hadar Ben-Efraim (Bar-Ilan University), Susan B. Davidson (University of Pennsylvania), Amit Somech (Bar-Ilan University). Davidson is second of three.
- Open access: https://arxiv.org/abs/2412.18522v1, under CC BY 4.0.
- Code: https://github.com/analysis-bots/SHARQ at commit 3b454880473a0a39a412e961e72f143d13afc0db. No LICENSE file, so the released code stays in private/ and public files use a reimplementation of the paper's equations. Its dependencies are pip packages: efficient-apriori 2.0.6 (MIT), pandas, numpy, scipy.
- Data: UCI Adult, 48,842 instances, CC BY 4.0, DOI https://doi.org/10.24432/C5XW20. The paper's other five datasets (Spotify, Flight Delays, Isolet, Covid-19, Adult-ACS) are not needed for an Adult-only run.

### Feasibility gate (Candidate 2)
- Authorship: pass.
- Access: pass.
- Artifact: pass, on the condition above (unlicensed code used privately, mechanism reimplemented for public files).
- Data: pass (Adult, CC BY 4.0).
- Compute fit: pass, estimated and not yet measured. The reproduced result counts coalitions per element. The naive count is a product over attributes of (values + 1), and the optimized count enumerates at most |r| + 1 subsets per rule, so neither needs a timer. Apriori on a 10,000-row Adult sample at support 0.1 to 0.2 is the slowest step. I estimate under 15 minutes per run, including SHARQ* scores for every element.
- Scale: pass. On Adult the paper reports 2.6M naive coalitions against 13.2K optimized per element on average (Figure 4a), about 197 times. The count is a deterministic function of the rule set, so a few Adult rule sets should show the gap.
- Timing: Section 5.2 compares coalition counts, not wall-clock times, because the naive runs did not finish within 8 hours.
- Result: pass.

### Substance scores (Candidate 2)
Scientific value 20/30, centrality 17/25, headroom 15/20, scale invariance 13/15, application and fit 9/10. Total 74/100.

## Chosen paper

Chosen paper: SHARQ (arXiv 2412.18522v1, SIGMOD 2025). It is the first candidate that passes the gate; Candidate 1 fails on compute fit.

Target result: Section 5.2 and Figure 4a for Adult, the per-element coalition counts of the naive formula against SHARQ*. A second check is exactness (SHARQ* equals SHARQ) on rule sets small enough to enumerate.

Possible headroom, from reading only (unrun):
- The released code computes the Shapley weight for coalitions of size 3 or more with a Stirling approximation that uses e = 2.71 and pi = 3.14 (`sterling` in src/SharqUtils.py). The paper says SHARQ* returns the exact SHARQ value.
- The released code keeps only rules with lift at least 1 + threshold (the two-sided filter is commented out). The paper's footnote says lifts of 1 or less are inverted before the threshold.
- The paper's own counts disagree: 45, 66 and 67 rule-set instances in different sections, and Adult-ACS naive coalitions are 6.7M in the text but 6.7K on the Figure 4a bar.
