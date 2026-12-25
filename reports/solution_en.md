# Summary Sheet

Data With The Stars: Partial Identification and Transparent Voting Design

2026 MCM Problem C | Research study | Team control number not supplied

Secret fan votes cannot be recovered uniquely from judge scores and eliminations. We estimate compatible shares, exact marginal support bounds where available, and prior-dependent conditional distributions. The official data reconstruct into 34 seasons, 335 scored weeks and 2,777 contestant-weeks. Missing scores, structural zeros, withdrawals and anomalous departures receive different treatments.

All 293 constrained weeks are feasible and the reported representative estimates reproduce their outcome constraints. This is calibration, not verification of secret votes. A sequential forecast from the preceding week achieves only 21.5% exact elimination-set accuracy on 246 events, below the 36.2% judge-only baseline.

On identical weekly rosters and conditional vote draws, rank and percentage rules disagree with probability 24.7%. Percentage aggregation eliminates lower fan-rank percentiles (0.073) than rank aggregation (0.117), indicating stronger audience protection under this model. Four controversy cases and three judge-save preferences are evaluated. Exhaustive enumeration proves that no strict fan ranking makes Bobby Bones the rank-rule champion on the observed S27 final roster.

First-scored-week mixed models associate ten additional years of age near age 40 with -0.289 judge standard deviations (95% interval -0.360 to -0.218), while inferred fan CLR changes by -0.004 (-0.031 to 0.022). Partner ICC is 6.2% for judges and 3.4% for inferred fans. Pairing is not randomized, so these are associations.

Among 150 candidate rules, a training-set Pareto compromise raises judge weight from 50% to 70%, soft-caps raw fan shares at 3/n before renormalization, and uses no automatic save. On 70 held-out weeks, technical loss falls from 0.308 to 0.267 and top-half judge eliminations from 20.8% to 16.1%. Fan loss rises from 0.069 to 0.089. This is a transparent trade-off for prospective testing, not a proven ratings improvement.

Keywords: partial identification; conditional Dirichlet model; fixed-roster scenarios; mixed effects; Pareto design. Substantial generative-AI assistance is disclosed in the appendix [6].

# Contents

| Page | Section |
| --- | --- |
| 1 | Summary Sheet |
| 2 | Contents |
| 3 | Research design and assumptions |
| 4 | Data reconstruction and anomalies |
| 5 | Percentage-rule partial identification |
| 6 | Rank, judge-save and sampling |
| 7 | Q1: estimates and unequal uncertainty |
| 8 | Calibration versus sequential validation |
| 9 | Q2: paired rule comparison |
| 10 | Controversial contestants and save preferences |
| 11 | Season 27: an exact impossibility result |
| 12 | Q3: characteristics and professional partners |
| 13 | Survival description and uncertainty propagation |
| 14 | Q4: rule family, objectives and selection |
| 15 | Held-out policy results |
| 16 | Sensitivity, limits and the next experiment |
| 17 | Memo to DWTS producers |
| 18 | References and reproducibility |
| 19* | Report on Use of AI Tools (*outside main page count) |

This completed computational study is not an official competition submission. No team number, authorship signature or competition entry is invented. The actual team must review the report and its AI records before any contest use.

# Research design and assumptions

Three connected layers guide the solution: constrain hidden vote shares using observed outcomes; compare scoring mechanisms on identical weekly inputs; and select an explicit compromise between technical and audience preferences. The official problem and CSV are the only competition inputs [1,2].

~~~text
q_it = J_it / sum_j J_jt;  s_it = V_it / sum_j V_jt;  sum_i s_it = 1.
~~~

Absolute vote totals are unidentified: replacing V_it by c_t V_it for any positive c_t leaves both original aggregation rules unchanged. We report normalized shares, not fabricated absolute totals. A conditional share interval is not a confidence interval for a measured secret ballot count.

| Assumption | Main treatment | Sensitivity / limitation |
| --- | --- | --- |
| Rule eras | S1-2 rank; S3-27 percent; S28-34 rank + bottom two | Rank transition at S27 / S28 / S29 |
| Judge save | Observed single loser lies in bottom two | Preference varied; historical end season unknown |
| Multiple exits | All exits lie in bottom k | Not a reconstruction of sequential save episodes |
| Ties | Average judge ranks; fewer fans loses composite ties | Convention explicit; S27 proof has a strict inequality |
| Vote prior | Dirichlet(1), conditional on outcomes | Direct conditional alpha=0.5 and alpha=2 draws |
| Policy response | Fix weekly roster, judges and fan shares | No full-season or behavioral causal claim |

S28 is a reasonable rank-transition assumption explicitly allowed by the problem, not a verified exact date. The statement establishes when judge choice began but not when it ended; continuing it through S34 is a working model [1]. Special episodes may deviate from the simplified template.

# Data reconstruction and anomalies

The raw CSV has 421 rows and 53 columns [2]. Each row is a celebrity-season entry. A contestant-week enters the scored roster if the sum of available judge scores is strictly positive. A week is retained if at least one contestant has positive scores. N/A fourth-judge entries do not imply an extra zero-scoring judge; structural zero totals indicate nonparticipation.

| Quantity | Count |
| --- | --- |
| Celebrity-season entries | 421 |
| Scored weeks | 335 |
| Contestant-weeks | 2,777 |
| Weeks with usable elimination constraints | 266 |
| Elimination or complete final-order constrained weeks | 293 |
| Unconstrained scored weeks | 42 |
| Withdrawal-labelled entries | 10 |
| Unexplained roster transitions after audit | 0 |

Explicit Eliminated Week k labels are preferred when that contestant is scored in week k. Roster differences recover Joey McIntyre (S1 W5) and Joey Lawrence (S3 W9), whose result labels say 3rd Place even though they leave before the last scored week. Their exit times come from adjacent scored rosters, not numerical placement.

Diana Nyad (S18) has positive scores only in week 1 but an Eliminated Week 2 label. We flag that disappearance as a timing conflict and exclude the disputed vote-exit constraint, retaining her scored week. Withdrawals similarly impose no voting-elimination inequality. The complete observed final order is used only when all members of the last scored roster have a Place result.

The panel retains departure_source and ambiguous_departure. input_manifest.json records official URLs, exact byte counts and SHA256. These choices make the reconstruction auditable instead of silently correcting records.

# Percentage-rule partial identification

~~~text
P_i = q_i + s_i;  s_i >= 0;  sum_i s_i = 1.
For eliminated e and survivor k: s_e - s_k <= q_k - q_e.
~~~

For simultaneous exits, every eliminated contestant must have no higher combined score than every survivor. For complete observed finals, adjacent inequalities follow the recorded final order. Without an exit or a complete final order, the feasible set is the entire simplex.

The inequalities define a convex polytope. A linear program maximizes a common slack in both outcome and nonnegative-share constraints. A negative optimum diagnoses incompatibility. Two further LPs per contestant minimize and maximize their share, yielding exact marginal support extrema up to numerical precision. Marginal extrema for different contestants generally cannot occur simultaneously.

~~~text
L_i = min s_i over the polytope;  U_i = max s_i over the polytope.
~~~

A symmetric Dirichlet(1) reference prior is uniform on the simplex. Conditioning on the observed outcome gives a uniform distribution over the feasible polytope. Independent Dirichlet candidates are retained only if all outcome inequalities hold. Direct rejection is efficient enough for these data and avoids MCMC mixing error.

The point estimate is the mean of 512 retained draws. Convexity guarantees feasibility of the mean. Quantiles at 2.5% and 97.5% define a prior-dependent conditional reference interval. The LP support answers a different, prior-free question: which marginal shares are logically compatible with the assumed rule and known outcome?

Neither a nonempty polytope nor a narrow conditional interval proves that the actual secret votes were identified. An empty polytope would reject the joint timing/rule/episode assumptions, without uniquely identifying which assumption failed.

# Rank, judge-save and sampling

~~~text
R_i = rank_desc(J_i) + rank_desc(s_i); eliminate the largest R_i.
~~~

Judge ties use average ranks. Continuous fan shares have strict ranks almost surely. Composite ties go against the contestant with fewer fan votes. These explicit conventions are necessary because the CSV does not document every historical tie procedure.

Rank constraints identify a union of order cones rather than the same convex set as percentage scoring. Independent Dirichlet candidates are ranked and accepted when their modeled result is compatible. In a single-exit save-era week, compatibility requires only that the actual loser lies in the bottom two; it does not presume that the judges always preferred the higher-scoring dancer.

For multiple exits, the exit set is constrained to the bottom k and marked multi_elim_abstraction. True sequential eliminations, separate voting windows or carryovers cannot be reconstructed from this data alone. For complete finals the full observed order is required, without a judge save.

The mean of feasible rank draws may be infeasible because the set is nonconvex. We report the feasible retained draw nearest the mean as the representative point and publish the conditional mean separately. Point calibration uses the representative; uncertainty quantiles use all retained draws.

posterior_draws.npz stores 512 retained joint draws per scored week. Unconstrained weeks retain the symmetric prior. The worst-case Monte Carlo standard error for a single-week probability from 512 independent draws is about 0.022. The reported split-sample diagnostic is a descriptive sampling check, not an MCMC convergence claim.

Rank and percent sets are not generally nested. Their uncertainties cannot be ordered universally. Cast size, number of exits, final standings and a save mechanism all change information content; an era-average width comparison is descriptive.

# Q1: estimates and unequal uncertainty

![Figure 1. Bobby Bones in S27: many fan-share vectors explain the same observed outcomes.](../figures/q1_intervals.png)

Figure 1. Bobby Bones in S27: many fan-share vectors explain the same observed outcomes.

| Era | Mean 95% width | Median 95% width |
| --- | --- | --- |
| percent | 0.343 | 0.331 |
| rank | 0.445 | 0.463 |
| rank_save | 0.304 | 0.284 |

Summaries include constrained and unconstrained scored weeks. These are conditional reference widths, not exact rank support bounds. Early rank-only seasons have different roster sizes and sample composition. The modeled rank-save era does not have wider average intervals than the percent era; a blanket ordering would be false.

A descriptive width regression controlling for cast size, era and elimination status gives cast-size coefficient -0.030 and elimination-status coefficient -0.309. With more contestants, typical shares shrink; raw share widths need not grow. These coefficients are not causal.

fan_estimates.csv provides every scored contestant-week: representative share, conditional mean and median, 95% interval and exact percent LP support bounds. No arbitrary total-vote multiplier is introduced.

# Calibration versus sequential validation

| Measure | Result | Meaning |
| --- | --- | --- |
| Constrained-week feasibility | 293/293 | A compatible vector exists |
| Representative calibration | 100.0% | Fits known event constraints |
| Sequential exact-set accuracy | 21.5% | Previous estimate + current scores |
| Judge-only baseline | 36.2% | Lowest current judge scores |
| Sequential events | 246 | Nonfinal exits with a previous week |
| Maximum simplex error | 6.66e-16 | Independent saved-draw check |
| Percent constraint violation | 0.0 | Maximum positive violation |
| Rank saved-draw failures | 0 | Full independent draw check |

The sequential forecast renormalizes last week's estimates on the current scored roster, with an equal-share fallback for any new entry. It applies the modeled current-era rule. In the save era, it forecasts elimination of the lower-scoring member of the predicted bottom two. The current elimination label is never used.

This forecast is prospective regarding the exit, but assumes current scores and the active roster are already known. It is not an unconditional week-ahead forecast. Exact elimination sets, including multiple exits, are compared on the same weeks for both methods.

The inferred-vote forecast performs worse than the judge-only baseline. This rejects an optimistic interpretation of the independent-week reference model as a useful popularity predictor. Weak persistence, wide feasible sets and an imperfect save abstraction can contribute; this experiment cannot separate them.

Official appendix examples are checked with their explicitly hypothetical votes. All saved samples satisfy the simplex and their modeled outcome constraints. These checks validate implementation behavior under assumptions, not the truth of hidden vote estimates.

# Q2: paired rule comparison

![Figure 2. Within-season conditional elimination disagreement on identical rosters and fan shares.](../figures/q2_disagreement.png)

Figure 2. Within-season conditional elimination disagreement on identical rosters and fan shares.

| Draw-averaged metric | Percent | Rank |
| --- | --- | --- |
| Eliminated fan-rank percentile | 0.073 | 0.117 |
| Eliminated judge-rank percentile | 0.249 | 0.152 |
| Top-half judge exit rate | 14.5% | 2.4% |

Both rules are applied to every season's nonfinal elimination weeks. Draws and rosters are paired, and weeks receive equal weight. Exit sets disagree with probability 24.7%. For multiple exits only set membership is compared.

Percentile zero denotes least support and one denotes most support; judge ties use average ranks. A lower eliminated fan percentile indicates stronger audience protection. Percent scoring protects highly supported contestants more in this reference model; rank scoring sacrifices less technical standing. Percent preserves the magnitude of unusually strong support, whereas rank compresses it.

Because the shares were fitted under historical-era assumptions, agreement with the historical rule is partly mechanical. This is a conditional mechanism comparison, not independent causal evidence of real voting behavior. season_comparison.csv reports all 34 seasons.

# Controversial contestants and save preferences

| Contestant | Percent exit | Rank exit | Rank + technical save |
| --- | --- | --- | --- |
| Billy Ray Cyrus | 14.3% | 14.1% | 27.8% |
| Bobby Bones | 0.0% | 15.7% | 18.1% |
| Bristol Palin | 0.0% | 7.9% | 29.7% |
| Jerry Rice | 2.9% | 0.0% | 15.7% |

These are averages of single-week exit probabilities over each contestant's observed nonfinal exit episodes, not the probability of ever leaving in a simulated alternative season. Fitted percent-era survivors necessarily have zero baseline percent exit probability: a conditioning fact, not an independent result.

For one-exit weeks, three save preferences are considered: eliminate the lower judge total; eliminate with probability 1/(1+exp((J_i-J_other)/sd(J))); or choose randomly. Tied judge totals use a deterministic tie break in the technical model and probability 1/2 in the other two. Multiple exits retain the bottom-k abstraction.

![Figure 3. Conditional percent-rule survival thresholds with opponents retaining their relative fan shares.](../figures/survival_thresholds.png)

Figure 3. Conditional percent-rule survival thresholds with opponents retaining their relative fan shares.

~~~text
Let opponent shares be (1-x)*r_j. Then
x* = clip(min_j [(q_j-q_c+r_j)/(1+r_j)], 0, 1).
~~~

For a single exit, contestant c survives above this threshold except for ties. Opponents' relative shares vary over compatible draws, so the threshold is a distribution, not a measured popularity requirement. controversy_cases.csv and survival_thresholds.csv publish full weekly results.

# Season 27: an exact impossibility result

| Observed finalist | Judge total | Average judge rank |
| --- | --- | --- |
| Evanna Lynch | 30.0 | 1.5 |
| Milo Manheim | 30.0 | 1.5 |
| Alexis Ren | 28.5 | 3.0 |
| Bobby Bones | 27.0 | 4.0 |

The percent model conditions on the observed full final order, giving Bobby a fitted percent champion probability of 100%. Applying rank scoring to those same draws gives him 0%. The stronger result below requires no vote prior.

Proof. Give Bobby the best possible fan rank, 1. His combined rank is 4+1=5. The remaining fan ranks are 2, 3 and 4. The two judge leaders cannot both have fan rank 4; at least one therefore has fan rank at most 3 and combined rank at most 1.5+3=4.5. That contestant strictly outranks Bobby. Any worse fan rank cannot help Bobby. Hence no strict fan ordering lets him win this final roster under average judge ranks.

Independent exhaustive enumeration confirms zero feasible Bobby champion rankings out of all 24 fan permutations. This identified statement concerns the supplied final roster. It does not identify an alternative season champion or assume that the same dancers would have reached the final under rank aggregation.

A transition to rank in S27 is incompatible with the full observed S27 final order. transition_sensitivity.csv flags the incompatible event instead of inventing a posterior on an empty set; validation.json supplies the enumeration certificate. S28 and S29 transitions are checked separately.

Different judge-tie handling would require separate enumeration. Our convention is explicit and the strict inequality makes the stated result auditable. No unobserved performances for earlier-eliminated contestants are reconstructed.

# Q3: characteristics and professional partners

~~~text
y_i = X_i beta + u_partner(i) + error_i;
u ~ Normal(0,tau^2); error ~ Normal(0,sigma^2).
~~~

To avoid giving finalists extra regression weight, the primary analysis uses the first scored week per celebrity-season: 421 equally weighted entries. Judge outcomes are standardized within week. Fan outcomes use the centered logarithm of the conditional mean share. The two response scales differ.

![Figure 4. Selected fixed effects and model-based intervals from separate first-week mixed models.](../figures/q3_coefficients.png)

Figure 4. Selected fixed effects and model-based intervals from separate first-week mixed models.

Covariates: age centered at 40 in decades, age squared, season in decades, U.S. origin and industry. Lowercased industry groups with fewer than 12 entries are pooled as Other. Actor/Actress is the baseline. Partner random intercepts are fitted by restricted maximum likelihood [5].

Age association near 40 is -0.289 judge SD per decade (95% interval -0.360 to -0.218), compared with -0.004 inferred fan CLR (-0.031 to 0.022; p=0.740. This does not establish that audiences lack age preferences.

Partner ICC is 6.2% for judges and 3.4% for fans. Because pairings are nonrandom, these quantify residual clustering rather than causal contribution by professionals.

# Survival description and uncertainty propagation

partner_effects.csv gives professional-partner BLUPs with entry counts. Shrinkage estimates based on few entries should not be interpreted as precise rankings. factor_coefficients.csv gives all fixed effects and model-based intervals. The largest fixed-effect VIF is 1.420.

For generated-outcome sensitivity, we replace first-week fan responses with joint conditional vote draws and refit fixed-effect regressions for 32 completed datasets. Every coefficient is saved. This exposes vote uncertainty but is not a fully Bayesian hierarchical posterior or a formal multiple-imputation confidence interval.

~~~text
logit Pr(exit_it=1 | still scored) = X_i beta +
b_week*week/10 + b_J*judge_z_it + b_F*fan_CLR_it.
~~~

A complementary pooled discrete-time hazard description uses nonfinal scored observations. Withdrawals and finals are censored. A small ridge penalty stabilizes the fit; celebrity-season clustered sandwich covariance handles repeated weekly rows. This model describes exit association rather than eliminating all survivor or pairing bias.

Current fan shares were inferred partly from these same exits. Their large protective hazard association is therefore partly mechanical. It must not be advertised as independent fan-vote validation or a causal audience effect. The complete descriptive_hazard.csv is provided so that this circularity is visible.

First-week restriction reduces unequal exposure but estimates early-performance associations, not whole-season causal effects. Prior fame, dance experience, partner assignment, S15's all-star cast and repeated appearances remain possible confounders. Better identification would require pre-show popularity, dance-background measures and a richer longitudinal design.

# Q4: rule family, objectives and selection

~~~text
w(t)=w0+(w1-w0)*(t-1)/(T-1);
f_i=min(s_i,c/n)/sum_j min(s_j,c/n);
A_i(t)=w(t)*q_i+(1-w(t))*f_i.
~~~

Eliminate the smallest A_i. This is a soft cap: raw shares are clipped before renormalization, so the final f_i can exceed c/n. It is not a hard post-normalization ceiling. The rule may reduce marginal voting incentives for extreme favorites and requires audience testing.

| Parameter | Values |
| --- | --- |
| Initial judge weight w0 | 0.3, 0.4, 0.5, 0.6, 0.7 |
| Final judge weight w1 | 0.3, 0.4, 0.5, 0.6, 0.7 |
| Soft-cap concentration c | 2, 3, infinity |
| Automatic technical save | Absent or present |
| Candidates | 150 |

Minimize eliminated judge-rank percentile (technical loss) and eliminated fan-rank percentile (fan loss). Additional metrics are top-half judge exits and n times the gap between the two lowest aggregate scores. A smaller gap is only a suspense proxy; no engagement or viewership outcome is observed.

Training uses 180 S1-24 weeks; evaluation uses 70 S25-34 weeks. Finals and withdrawal weeks are excluded. Candidates share the same draws. The Pareto frontier contains candidates not dominated on both primary losses.

Choose the training Pareto candidate nearest the coordinatewise ideal after range-normalizing both losses across the grid. Equal objective importance is an explicit value judgment, not a discovered universal definition of fairness. Held-out results do not determine the parameters.

# Held-out policy results

![Figure 5. Training Pareto frontier and selected equal-priority compromise.](../figures/q4_pareto.png)

Figure 5. Training Pareto frontier and selected equal-priority compromise.

| S25-34 held-out metric | 50/50 percent | Selected rule |
| --- | --- | --- |
| Technical loss | 0.308 | 0.267 |
| Fan loss | 0.069 | 0.089 |
| Top-half judge exits | 20.8% | 16.1% |
| Scaled bottom gap | 0.083 | 0.078 |

Selected parameters: w0=0.5, w1=0.7, c=3, no automatic judge save. Judge weight rises transparently over the scheduled season. It preserves percentage information without adding a second judge intervention.

Technical-loss change is -0.041, paired season-bootstrap 95% interval [-0.050, -0.032]. Fan-loss change is +0.020, interval [0.016, 0.025]. The technical gain has an audience-protection cost.

Bootstrap resamples seasons 1,000 times, keeping all weeks within sampled seasons. The interval reflects between-season variation for the selected fixed model; it does not cover all vote-identification, era, normative-objective or selection uncertainty.

# Sensitivity, limits and the next experiment

| Dirichlet alpha | Rule disagreement | Percent minus rank fan loss |
| --- | --- | --- |
| 0.5 | 24.4% | -0.028 |
| 1.0 | 24.7% | -0.044 |
| 2.0 | 25.4% | -0.046 |

Alternative priors alpha=0.5 and alpha=2 are sampled directly under the same constraints, with 512 independent retained draws each. The direction of audience protection and the selected-rule technical/fan trade-off persist. This does not prove robustness to all priors, especially temporal or covariate-informed popularity models.

Transitions at S27, S28 and S29 are assessed on affected data. S27 rank is incompatible with its full final order, with an exact champion impossibility certificate. Three save preferences are checked in the controversy cases. The historical save end season remains unknown from the supplied material.

The key limit is identification: many vote vectors explain outcomes, and performances after an early exit are not observed. We avoid full-season champion counterfactuals. The sequential forecast's failure to beat a judge-only baseline limits claims about learned temporal popularity.

Recommendation: retain percentage information, announce the formula before voting, and prospectively pilot progressive judge weights against an uncapped 50/50 control. Collect anonymized actual vote shares, concentration, satisfaction and explicit save decisions. Test whether clipping harms perceived audience agency before permanent adoption.

Scoring changes are technically implementable but communication, auditing and viewer trust have real costs. We do not claim zero implementation cost, improved ratings, contest-award prospects or known alternative-season champions. Numerical checks verify implementation under assumptions; they do not verify those assumptions about DWTS.

# Memo to DWTS producers

To: DWTS production team
From: Modeling study
Subject: Make the technical-audience trade-off explicit

The aggregation rule can change who leaves even when dancers, scores and fan support are fixed. In our historical calibrated scenarios, rank and percentage rules disagree about one quarter of eligible weeks. Percentage more strongly protects highly supported contestants; rank more strongly protects technical standing. Fairness requires stating which objective you prioritize.

We recommend keeping percentage information and testing an announced judge-weight schedule rising from 50% to 70%. A soft concentration cap belongs in the pilot candidate, rather than immediate adoption without audience testing. Explain that clipping occurs before renormalization, since otherwise viewers may misunderstand how extra votes affect the result.

Across 70 held-out weeks, the candidate reduced top-half judge eliminations from 20.8% to 16.1%. It also increased the fan standing of eliminated contestants: a real audience-agency cost. These are fixed-roster scenarios, not guaranteed changes to actual seasons, ratings or revenue.

An automatic judge save was not selected by the equal-priority compromise. If retained for production reasons, announce its criteria and publish individual decisions. Technical, probabilistic and random save preferences affect controversy cases differently; the presence of a bottom-two mechanism alone does not identify the eventual loser.

The observed S27 final is a useful stress test. Under average judge ranks, no strict fan ranking could let Bobby Bones win that final roster using rank aggregation. This demonstrates a scoring constraint, not who would win an entirely different season.

Before permanent adoption, use anonymized vote shares for independent audit and measure viewer understanding, satisfaction and concentration in a prospective pilot. Announce weights, ties, voting windows and special-episode exceptions. Our uncertain hidden-vote estimates should not replace an audit of actual ballots.

# References and reproducibility

[1] COMAP. 2026 MCM Problem C: Data With The Stars. Official PDF, accessed 25 December 2026. https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf

[2] COMAP. 2026_MCM_Problem_C_Data.csv. Official data, accessed 25 December 2026. https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C_Data.csv

[3] COMAP. Use of AI Tools in COMAP Contests, v102025. https://www.contest.comap.com/undergraduate/contests/mcm/flyer/Contest_AI_Policy.pdf

[4] Aitchison, J. (1982). The Statistical Analysis of Compositional Data. Journal of the Royal Statistical Society, Series B, 44(2), 139-177. Background for CLR analysis.

[5] Patterson, H. D. and Thompson, R. (1971). Recovery of inter-block information when block sizes are unequal. Biometrika, 58(3), 545-554. Background for REML.

[6] OpenAI Codex. Generative-AI assistance in research, modeling, code, checks, interpretation and drafting during this session. Exact backend model identifier was not independently exposed. See appended disclosure.

Primary-source details and hashes: references/official_sources.md and input_manifest.json. The live general instructions page already describes 2027, so it is not used as evidence of all 2026 requirements. Original materials retain their rights.

~~~text
pip install -r requirements.txt
python src/download_data.py
python src/analyze.py
python src/verify.py
python src/build_reports.py
~~~

Seeds: 20260201 for baseline estimates, 20260202 for transition scenarios, 20260203 for policy bootstrap and alternative priors. The archive includes all estimates, conditional draws, season comparisons, controversy thresholds, regression tables, 150 policy candidates and independent validation.

This main report has 18 pages including the one-page memo and references. The next page is AI disclosure outside that count. No official submission or complete contest interaction-log certification is represented.

# Report on Use of AI Tools

Tool: OpenAI Codex, a GPT-6-based assistant session as identified by the environment. Exact deployed backend model identifier and version were not independently exposed. Date: 25 December 2026.

Scope: The assistant substantially assisted with official-source research, modeling assumptions, code generation and revision, computations, result checks, interpretation and English/Chinese drafting. An assistant research subtask checked primary sources. This was not limited to translation or grammar.

Exact principal request: Help search for 2026 MCM C, improve the supplied outline, complete all results and publish on GitHub. The verbatim Chinese request is retained in AI_USE_REPORT.md.

Outputs: Full generated analysis scripts, report sources, result tables and documentation accompany this study. The original supplied outline is preserved separately as an unverified input.

Checks: Numerical claims derive from saved tables. Official worked examples, panel transitions, all saved outcome constraints and all S27 fan permutations are independently checked in src/verify.py. These checks are not human verification of secret votes.

Record limitation: This is a truthful use summary, not a certified verbatim transcript of every query and public tool output. A contest team must preserve the original full interaction record and append required exact queries and outputs under COMAP policy [3] before contest use. No human-authorship verification, signature, team number or completed submission is represented.

This page is outside the 18-page main solution. See AI_USE_REPORT.md for the exact principal request and disclosure boundaries.
