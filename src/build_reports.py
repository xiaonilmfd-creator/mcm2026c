"""Generate traceable reports from the computed result tables."""
from pathlib import Path
import json, html, re, platform, importlib.metadata
import pandas as pd
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
ROOT=Path(__file__).resolve().parents[1]; REPORT=ROOT/'reports'; REPORT.mkdir(exist_ok=True)
S=json.loads((ROOT/'results/summary.json').read_text(encoding='utf-8'))
V=json.loads((ROOT/'results/validation.json').read_text(encoding='utf-8'))
C=S['comparison']; P=S['policy']; B=P['recommended']; N=P['baseline_test']
F=pd.read_csv(ROOT/'results/factor_coefficients.csv')
PR=pd.read_csv(ROOT/'results/prior_sensitivity.csv').groupby('alpha').mean(numeric_only=True)
CASE=pd.read_csv(ROOT/'results/controversy_cases.csv').groupby('celebrity').mean(numeric_only=True)
def pct(v): return f'{100*v:.1f}%'
def num(v): return f'{v:.3f}'
def p(t): return ('p',t)
def eq(t): return ('eq',t)
def table(rows): return ('table',rows)
def fig(name,caption): return ('fig',(name,caption))
def coef(outcome,term): return F[(F.outcome==outcome)&(F.term==term)].iloc[0]
JA=coef('judge_z','Age per 10 years (at age 40)'); FA=coef('fan_clr','Age per 10 years (at age 40)')

def english_pages():
    pages=[]
    def add(title,*blocks): pages.append(dict(title=title,blocks=list(blocks)))
    add('Summary Sheet',
        p('<b>Data With The Stars: Partial Identification and Transparent Voting Design</b>'),
        p('2026 MCM Problem C | Research study | Team control number not supplied'),
        p('Secret fan votes cannot be recovered uniquely from judge scores and eliminations. We estimate compatible shares, exact marginal support bounds where available, and prior-dependent conditional distributions. The official data reconstruct into 34 seasons, 335 scored weeks and 2,777 contestant-weeks. Missing scores, structural zeros, withdrawals and anomalous departures receive different treatments.'),
        p(f'All {S["constrained_weeks"]} constrained weeks are feasible and the reported representative estimates reproduce their outcome constraints. This is calibration, not verification of secret votes. A sequential forecast from the preceding week achieves only {pct(S["prequential"]["hit"])} exact elimination-set accuracy on {S["prequential_n"]} events, below the {pct(S["prequential"]["judge_only_hit"])} judge-only baseline.'),
        p(f'On identical weekly rosters and conditional vote draws, rank and percentage rules disagree with probability {pct(C["disagreement"])}. Percentage aggregation eliminates lower fan-rank percentiles ({num(C["percent_fan_loss"])}) than rank aggregation ({num(C["rank_fan_loss"])}), indicating stronger audience protection under this model. Four controversy cases and three judge-save preferences are evaluated. Exhaustive enumeration proves that no strict fan ranking makes Bobby Bones the rank-rule champion on the observed S27 final roster.'),
        p(f'First-scored-week mixed models associate ten additional years of age near age 40 with {num(JA.estimate)} judge standard deviations (95% interval {num(JA.lower)} to {num(JA.upper)}), while inferred fan CLR changes by {num(FA.estimate)} ({num(FA.lower)} to {num(FA.upper)}). Partner ICC is {pct(S["factors"]["judge_z"]["icc"])} for judges and {pct(S["factors"]["fan_clr"]["icc"])} for inferred fans. Pairing is not randomized, so these are associations.'),
        p(f'Among 150 candidate rules, a training-set Pareto compromise raises judge weight from 50% to 70%, soft-caps raw fan shares at 3/n before renormalization, and uses no automatic save. On 70 held-out weeks, technical loss falls from {num(N[0])} to {num(B["test_technical_loss"])} and top-half judge eliminations from {pct(N[2])} to {pct(B["test_upset"])}. Fan loss rises from {num(N[1])} to {num(B["test_fan_loss"])}. This is a transparent trade-off for prospective testing, not a proven ratings improvement.'),
        p('<b>Keywords:</b> partial identification; conditional Dirichlet model; fixed-roster scenarios; mixed effects; Pareto design. Substantial generative-AI assistance is disclosed in the appendix [6].'))
    contents=['Summary Sheet','Contents','Research design and assumptions','Data reconstruction and anomalies','Percentage-rule partial identification','Rank, judge-save and sampling','Q1: estimates and unequal uncertainty','Calibration versus sequential validation','Q2: paired rule comparison','Controversial contestants and save preferences','Season 27: an exact impossibility result','Q3: characteristics and professional partners','Survival description and uncertainty propagation','Q4: rule family, objectives and selection','Held-out policy results','Sensitivity, limits and the next experiment','Memo to DWTS producers','References and reproducibility']
    add('Contents',table([['Page','Section']]+[[str(i+1),t] for i,t in enumerate(contents)]+[['19*','Report on Use of AI Tools (*outside main page count)']]),p('This completed computational study is not an official competition submission. No team number, authorship signature or competition entry is invented. The actual team must review the report and its AI records before any contest use.'))
    add('Research design and assumptions',
        p('Three connected layers guide the solution: constrain hidden vote shares using observed outcomes; compare scoring mechanisms on identical weekly inputs; and select an explicit compromise between technical and audience preferences. The official problem and CSV are the only competition inputs [1,2].'),
        eq('q_it = J_it / sum_j J_jt;  s_it = V_it / sum_j V_jt;  sum_i s_it = 1.'),
        p('Absolute vote totals are unidentified: replacing V_it by c_t V_it for any positive c_t leaves both original aggregation rules unchanged. We report normalized shares, not fabricated absolute totals. A conditional share interval is not a confidence interval for a measured secret ballot count.'),
        table([['Assumption','Main treatment','Sensitivity / limitation'],['Rule eras','S1-2 rank; S3-27 percent; S28-34 rank + bottom two','Rank transition at S27 / S28 / S29'],['Judge save','Observed single loser lies in bottom two','Preference varied; historical end season unknown'],['Multiple exits','All exits lie in bottom k','Not a reconstruction of sequential save episodes'],['Ties','Average judge ranks; fewer fans loses composite ties','Convention explicit; S27 proof has a strict inequality'],['Vote prior','Dirichlet(1), conditional on outcomes','Direct conditional alpha=0.5 and alpha=2 draws'],['Policy response','Fix weekly roster, judges and fan shares','No full-season or behavioral causal claim']]),
        p('S28 is a reasonable rank-transition assumption explicitly allowed by the problem, not a verified exact date. The statement establishes when judge choice began but not when it ended; continuing it through S34 is a working model [1]. Special episodes may deviate from the simplified template.'))
    add('Data reconstruction and anomalies',
        p('The raw CSV has 421 rows and 53 columns [2]. Each row is a celebrity-season entry. A contestant-week enters the scored roster if the sum of available judge scores is strictly positive. A week is retained if at least one contestant has positive scores. N/A fourth-judge entries do not imply an extra zero-scoring judge; structural zero totals indicate nonparticipation.'),
        table([['Quantity','Count'],['Celebrity-season entries','421'],['Scored weeks','335'],['Contestant-weeks','2,777'],['Weeks with usable elimination constraints',str(S['elimination_weeks'])],['Elimination or complete final-order constrained weeks',str(S['constrained_weeks'])],['Unconstrained scored weeks',str(S['no_outcome_weeks'])],['Withdrawal-labelled entries','10'],['Unexplained roster transitions after audit',str(V['unexplained_roster_transitions'])]]),
        p('Explicit Eliminated Week k labels are preferred when that contestant is scored in week k. Roster differences recover Joey McIntyre (S1 W5) and Joey Lawrence (S3 W9), whose result labels say 3rd Place even though they leave before the last scored week. Their exit times come from adjacent scored rosters, not numerical placement.'),
        p('Diana Nyad (S18) has positive scores only in week 1 but an Eliminated Week 2 label. We flag that disappearance as a timing conflict and exclude the disputed vote-exit constraint, retaining her scored week. Withdrawals similarly impose no voting-elimination inequality. The complete observed final order is used only when all members of the last scored roster have a Place result.'),
        p('The panel retains departure_source and ambiguous_departure. input_manifest.json records official URLs, exact byte counts and SHA256. These choices make the reconstruction auditable instead of silently correcting records.'))
    add('Percentage-rule partial identification',
        eq('P_i = q_i + s_i;  s_i >= 0;  sum_i s_i = 1.\nFor eliminated e and survivor k: s_e - s_k <= q_k - q_e.'),
        p('For simultaneous exits, every eliminated contestant must have no higher combined score than every survivor. For complete observed finals, adjacent inequalities follow the recorded final order. Without an exit or a complete final order, the feasible set is the entire simplex.'),
        p('The inequalities define a convex polytope. A linear program maximizes a common slack in both outcome and nonnegative-share constraints. A negative optimum diagnoses incompatibility. Two further LPs per contestant minimize and maximize their share, yielding exact marginal support extrema up to numerical precision. Marginal extrema for different contestants generally cannot occur simultaneously.'),
        eq('L_i = min s_i over the polytope;  U_i = max s_i over the polytope.'),
        p('A symmetric Dirichlet(1) reference prior is uniform on the simplex. Conditioning on the observed outcome gives a uniform distribution over the feasible polytope. Independent Dirichlet candidates are retained only if all outcome inequalities hold. Direct rejection is efficient enough for these data and avoids MCMC mixing error.'),
        p('The point estimate is the mean of 512 retained draws. Convexity guarantees feasibility of the mean. Quantiles at 2.5% and 97.5% define a prior-dependent conditional reference interval. The LP support answers a different, prior-free question: which marginal shares are logically compatible with the assumed rule and known outcome?'),
        p('Neither a nonempty polytope nor a narrow conditional interval proves that the actual secret votes were identified. An empty polytope would reject the joint timing/rule/episode assumptions, without uniquely identifying which assumption failed.'))
    add('Rank, judge-save and sampling',
        eq('R_i = rank_desc(J_i) + rank_desc(s_i); eliminate the largest R_i.'),
        p('Judge ties use average ranks. Continuous fan shares have strict ranks almost surely. Composite ties go against the contestant with fewer fan votes. These explicit conventions are necessary because the CSV does not document every historical tie procedure.'),
        p('Rank constraints identify a union of order cones rather than the same convex set as percentage scoring. Independent Dirichlet candidates are ranked and accepted when their modeled result is compatible. In a single-exit save-era week, compatibility requires only that the actual loser lies in the bottom two; it does not presume that the judges always preferred the higher-scoring dancer.'),
        p('For multiple exits, the exit set is constrained to the bottom k and marked multi_elim_abstraction. True sequential eliminations, separate voting windows or carryovers cannot be reconstructed from this data alone. For complete finals the full observed order is required, without a judge save.'),
        p('The mean of feasible rank draws may be infeasible because the set is nonconvex. We report the feasible retained draw nearest the mean as the representative point and publish the conditional mean separately. Point calibration uses the representative; uncertainty quantiles use all retained draws.'),
        p('posterior_draws.npz stores 512 retained joint draws per scored week. Unconstrained weeks retain the symmetric prior. The worst-case Monte Carlo standard error for a single-week probability from 512 independent draws is about 0.022. The reported split-sample diagnostic is a descriptive sampling check, not an MCMC convergence claim.'),
        p('Rank and percent sets are not generally nested. Their uncertainties cannot be ordered universally. Cast size, number of exits, final standings and a save mechanism all change information content; an era-average width comparison is descriptive.'))
    add('Q1: estimates and unequal uncertainty',
        fig('q1_intervals.png','Figure 1. Bobby Bones in S27: many fan-share vectors explain the same observed outcomes.'),
        table([['Era','Mean 95% width','Median 95% width']]+[[e,num(S['uncertainty']['mean'][e]),num(S['uncertainty']['median'][e])] for e in ['percent','rank','rank_save']]),
        p('Summaries include constrained and unconstrained scored weeks. These are conditional reference widths, not exact rank support bounds. Early rank-only seasons have different roster sizes and sample composition. The modeled rank-save era does not have wider average intervals than the percent era; a blanket ordering would be false.'),
        p(f'A descriptive width regression controlling for cast size, era and elimination status gives cast-size coefficient {num(S["factors"]["width_regression"]["n_alive"])} and elimination-status coefficient {num(S["factors"]["width_regression"]["eliminated"])}. With more contestants, typical shares shrink; raw share widths need not grow. These coefficients are not causal.'),
        p('fan_estimates.csv provides every scored contestant-week: representative share, conditional mean and median, 95% interval and exact percent LP support bounds. No arbitrary total-vote multiplier is introduced.'))
    add('Calibration versus sequential validation',
        table([['Measure','Result','Meaning'],['Constrained-week feasibility',f'{S["constrained_weeks"]}/{S["constrained_weeks"]}','A compatible vector exists'],['Representative calibration',pct(S['calibration_rate']),'Fits known event constraints'],['Sequential exact-set accuracy',pct(S['prequential']['hit']),'Previous estimate + current scores'],['Judge-only baseline',pct(S['prequential']['judge_only_hit']),'Lowest current judge scores'],['Sequential events',str(S['prequential_n']),'Nonfinal exits with a previous week'],['Maximum simplex error',f'{V["max_simplex_sum_error"]:.2e}','Independent saved-draw check'],['Percent constraint violation',str(V['max_percent_inequality_violation']),'Maximum positive violation'],['Rank saved-draw failures',str(V['rank_constraint_failures']),'Full independent draw check']]),
        p('The sequential forecast renormalizes last week\'s estimates on the current scored roster, with an equal-share fallback for any new entry. It applies the modeled current-era rule. In the save era, it forecasts elimination of the lower-scoring member of the predicted bottom two. The current elimination label is never used.'),
        p('This forecast is prospective regarding the exit, but assumes current scores and the active roster are already known. It is not an unconditional week-ahead forecast. Exact elimination sets, including multiple exits, are compared on the same weeks for both methods.'),
        p('The inferred-vote forecast performs worse than the judge-only baseline. This rejects an optimistic interpretation of the independent-week reference model as a useful popularity predictor. Weak persistence, wide feasible sets and an imperfect save abstraction can contribute; this experiment cannot separate them.'),
        p('Official appendix examples are checked with their explicitly hypothetical votes. All saved samples satisfy the simplex and their modeled outcome constraints. These checks validate implementation behavior under assumptions, not the truth of hidden vote estimates.'))
    add('Q2: paired rule comparison',
        fig('q2_disagreement.png','Figure 2. Within-season conditional elimination disagreement on identical rosters and fan shares.'),
        table([['Draw-averaged metric','Percent','Rank'],['Eliminated fan-rank percentile',num(C['percent_fan_loss']),num(C['rank_fan_loss'])],['Eliminated judge-rank percentile',num(C['percent_technical_loss']),num(C['rank_technical_loss'])],['Top-half judge exit rate',pct(C['percent_upset']),pct(C['rank_upset'])]]),
        p(f'Both rules are applied to every season\'s nonfinal elimination weeks. Draws and rosters are paired, and weeks receive equal weight. Exit sets disagree with probability {pct(C["disagreement"])}. For multiple exits only set membership is compared.'),
        p('Percentile zero denotes least support and one denotes most support; judge ties use average ranks. A lower eliminated fan percentile indicates stronger audience protection. Percent scoring protects highly supported contestants more in this reference model; rank scoring sacrifices less technical standing. Percent preserves the magnitude of unusually strong support, whereas rank compresses it.'),
        p('Because the shares were fitted under historical-era assumptions, agreement with the historical rule is partly mechanical. This is a conditional mechanism comparison, not independent causal evidence of real voting behavior. season_comparison.csv reports all 34 seasons.'))
    rows=[['Contestant','Percent exit','Rank exit','Rank + technical save']]
    for name,g in CASE.iterrows(): rows.append([name,pct(g.percent_elim_probability),pct(g.rank_elim_probability),pct(g.rank_technical_save_elim_probability)])
    add('Controversial contestants and save preferences',
        table(rows),
        p('These are averages of single-week exit probabilities over each contestant\'s observed nonfinal exit episodes, not the probability of ever leaving in a simulated alternative season. Fitted percent-era survivors necessarily have zero baseline percent exit probability: a conditioning fact, not an independent result.'),
        p('For one-exit weeks, three save preferences are considered: eliminate the lower judge total; eliminate with probability 1/(1+exp((J_i-J_other)/sd(J))); or choose randomly. Tied judge totals use a deterministic tie break in the technical model and probability 1/2 in the other two. Multiple exits retain the bottom-k abstraction.'),
        fig('survival_thresholds.png','Figure 3. Conditional percent-rule survival thresholds with opponents retaining their relative fan shares.'),
        eq('Let opponent shares be (1-x)*r_j. Then\nx* = clip(min_j [(q_j-q_c+r_j)/(1+r_j)], 0, 1).'),
        p('For a single exit, contestant c survives above this threshold except for ties. Opponents\' relative shares vary over compatible draws, so the threshold is a distribution, not a measured popularity requirement. controversy_cases.csv and survival_thresholds.csv publish full weekly results.'))
    add('Season 27: an exact impossibility result',
        table([['Observed finalist','Judge total','Average judge rank'],['Evanna Lynch','30.0','1.5'],['Milo Manheim','30.0','1.5'],['Alexis Ren','28.5','3.0'],['Bobby Bones','27.0','4.0']]),
        p('The percent model conditions on the observed full final order, giving Bobby a fitted percent champion probability of 100%. Applying rank scoring to those same draws gives him 0%. The stronger result below requires no vote prior.'),
        p('<b>Proof.</b> Give Bobby the best possible fan rank, 1. His combined rank is 4+1=5. The remaining fan ranks are 2, 3 and 4. The two judge leaders cannot both have fan rank 4; at least one therefore has fan rank at most 3 and combined rank at most 1.5+3=4.5. That contestant strictly outranks Bobby. Any worse fan rank cannot help Bobby. Hence no strict fan ordering lets him win this final roster under average judge ranks.'),
        p('Independent exhaustive enumeration confirms zero feasible Bobby champion rankings out of all 24 fan permutations. This identified statement concerns the supplied final roster. It does not identify an alternative season champion or assume that the same dancers would have reached the final under rank aggregation.'),
        p('A transition to rank in S27 is incompatible with the full observed S27 final order. transition_sensitivity.csv flags the incompatible event instead of inventing a posterior on an empty set; validation.json supplies the enumeration certificate. S28 and S29 transitions are checked separately.'),
        p('Different judge-tie handling would require separate enumeration. Our convention is explicit and the strict inequality makes the stated result auditable. No unobserved performances for earlier-eliminated contestants are reconstructed.'))
    add('Q3: characteristics and professional partners',
        eq('y_i = X_i beta + u_partner(i) + error_i;\nu ~ Normal(0,tau^2); error ~ Normal(0,sigma^2).'),
        p('To avoid giving finalists extra regression weight, the primary analysis uses the first scored week per celebrity-season: 421 equally weighted entries. Judge outcomes are standardized within week. Fan outcomes use the centered logarithm of the conditional mean share. The two response scales differ.'),
        fig('q3_coefficients.png','Figure 4. Selected fixed effects and model-based intervals from separate first-week mixed models.'),
        p('Covariates: age centered at 40 in decades, age squared, season in decades, U.S. origin and industry. Lowercased industry groups with fewer than 12 entries are pooled as Other. Actor/Actress is the baseline. Partner random intercepts are fitted by restricted maximum likelihood [5].'),
        p(f'Age association near 40 is {num(JA.estimate)} judge SD per decade (95% interval {num(JA.lower)} to {num(JA.upper)}), compared with {num(FA.estimate)} inferred fan CLR ({num(FA.lower)} to {num(FA.upper)}; p={FA.pvalue:.3f}. This does not establish that audiences lack age preferences.'),
        p(f'Partner ICC is {pct(S["factors"]["judge_z"]["icc"])} for judges and {pct(S["factors"]["fan_clr"]["icc"])} for fans. Because pairings are nonrandom, these quantify residual clustering rather than causal contribution by professionals.'))
    add('Survival description and uncertainty propagation',
        p('partner_effects.csv gives professional-partner BLUPs with entry counts. Shrinkage estimates based on few entries should not be interpreted as precise rankings. factor_coefficients.csv gives all fixed effects and model-based intervals. The largest fixed-effect VIF is '+num(pd.read_csv(ROOT/'results/vif.csv').vif.max())+'.'),
        p('For generated-outcome sensitivity, we replace first-week fan responses with joint conditional vote draws and refit fixed-effect regressions for 32 completed datasets. Every coefficient is saved. This exposes vote uncertainty but is not a fully Bayesian hierarchical posterior or a formal multiple-imputation confidence interval.'),
        eq('logit Pr(exit_it=1 | still scored) = X_i beta +\nb_week*week/10 + b_J*judge_z_it + b_F*fan_CLR_it.'),
        p('A complementary pooled discrete-time hazard description uses nonfinal scored observations. Withdrawals and finals are censored. A small ridge penalty stabilizes the fit; celebrity-season clustered sandwich covariance handles repeated weekly rows. This model describes exit association rather than eliminating all survivor or pairing bias.'),
        p('Current fan shares were inferred partly from these same exits. Their large protective hazard association is therefore partly mechanical. It must not be advertised as independent fan-vote validation or a causal audience effect. The complete descriptive_hazard.csv is provided so that this circularity is visible.'),
        p('First-week restriction reduces unequal exposure but estimates early-performance associations, not whole-season causal effects. Prior fame, dance experience, partner assignment, S15\'s all-star cast and repeated appearances remain possible confounders. Better identification would require pre-show popularity, dance-background measures and a richer longitudinal design.'))
    add('Q4: rule family, objectives and selection',
        eq('w(t)=w0+(w1-w0)*(t-1)/(T-1);\nf_i=min(s_i,c/n)/sum_j min(s_j,c/n);\nA_i(t)=w(t)*q_i+(1-w(t))*f_i.'),
        p('Eliminate the smallest A_i. This is a soft cap: raw shares are clipped before renormalization, so the final f_i can exceed c/n. It is not a hard post-normalization ceiling. The rule may reduce marginal voting incentives for extreme favorites and requires audience testing.'),
        table([['Parameter','Values'],['Initial judge weight w0','0.3, 0.4, 0.5, 0.6, 0.7'],['Final judge weight w1','0.3, 0.4, 0.5, 0.6, 0.7'],['Soft-cap concentration c','2, 3, infinity'],['Automatic technical save','Absent or present'],['Candidates','150']]),
        p('Minimize eliminated judge-rank percentile (technical loss) and eliminated fan-rank percentile (fan loss). Additional metrics are top-half judge exits and n times the gap between the two lowest aggregate scores. A smaller gap is only a suspense proxy; no engagement or viewership outcome is observed.'),
        p(f'Training uses {P["n_train_weeks"]} S1-24 weeks; evaluation uses {P["n_test_weeks"]} S25-34 weeks. Finals and withdrawal weeks are excluded. Candidates share the same draws. The Pareto frontier contains candidates not dominated on both primary losses.'),
        p('Choose the training Pareto candidate nearest the coordinatewise ideal after range-normalizing both losses across the grid. Equal objective importance is an explicit value judgment, not a discovered universal definition of fairness. Held-out results do not determine the parameters.'))
    add('Held-out policy results',
        fig('q4_pareto.png','Figure 5. Training Pareto frontier and selected equal-priority compromise.'),
        table([['S25-34 held-out metric','50/50 percent','Selected rule'],['Technical loss',num(N[0]),num(B['test_technical_loss'])],['Fan loss',num(N[1]),num(B['test_fan_loss'])],['Top-half judge exits',pct(N[2]),pct(B['test_upset'])],['Scaled bottom gap',num(N[3]),num(B['test_scaled_margin'])]]),
        p('Selected parameters: w0=0.5, w1=0.7, c=3, no automatic judge save. Judge weight rises transparently over the scheduled season. It preserves percentage information without adding a second judge intervention.'),
        p(f'Technical-loss change is {num(B["test_technical_loss"]-N[0])}, paired season-bootstrap 95% interval [{num(P["test_change_ci"][0][0])}, {num(P["test_change_ci"][1][0])}]. Fan-loss change is +{num(B["test_fan_loss"]-N[1])}, interval [{num(P["test_change_ci"][0][1])}, {num(P["test_change_ci"][1][1])}]. The technical gain has an audience-protection cost.'),
        p('Bootstrap resamples seasons 1,000 times, keeping all weeks within sampled seasons. The interval reflects between-season variation for the selected fixed model; it does not cover all vote-identification, era, normative-objective or selection uncertainty.'))
    add('Sensitivity, limits and the next experiment',
        table([['Dirichlet alpha','Rule disagreement','Percent minus rank fan loss']]+[[str(a),pct(g.disagreement),num(g.percent_minus_rank_fan_loss)] for a,g in PR.iterrows()]),
        p('Alternative priors alpha=0.5 and alpha=2 are sampled directly under the same constraints, with 512 independent retained draws each. The direction of audience protection and the selected-rule technical/fan trade-off persist. This does not prove robustness to all priors, especially temporal or covariate-informed popularity models.'),
        p('Transitions at S27, S28 and S29 are assessed on affected data. S27 rank is incompatible with its full final order, with an exact champion impossibility certificate. Three save preferences are checked in the controversy cases. The historical save end season remains unknown from the supplied material.'),
        p('The key limit is identification: many vote vectors explain outcomes, and performances after an early exit are not observed. We avoid full-season champion counterfactuals. The sequential forecast\'s failure to beat a judge-only baseline limits claims about learned temporal popularity.'),
        p('Recommendation: retain percentage information, announce the formula before voting, and prospectively pilot progressive judge weights against an uncapped 50/50 control. Collect anonymized actual vote shares, concentration, satisfaction and explicit save decisions. Test whether clipping harms perceived audience agency before permanent adoption.'),
        p('Scoring changes are technically implementable but communication, auditing and viewer trust have real costs. We do not claim zero implementation cost, improved ratings, contest-award prospects or known alternative-season champions. Numerical checks verify implementation under assumptions; they do not verify those assumptions about DWTS.'))
    add('Memo to DWTS producers',
        p('<b>To:</b> DWTS production team<br/><b>From:</b> Modeling study<br/><b>Subject:</b> Make the technical-audience trade-off explicit'),
        p('The aggregation rule can change who leaves even when dancers, scores and fan support are fixed. In our historical calibrated scenarios, rank and percentage rules disagree about one quarter of eligible weeks. Percentage more strongly protects highly supported contestants; rank more strongly protects technical standing. Fairness requires stating which objective you prioritize.'),
        p('We recommend keeping percentage information and testing an announced judge-weight schedule rising from 50% to 70%. A soft concentration cap belongs in the pilot candidate, rather than immediate adoption without audience testing. Explain that clipping occurs before renormalization, since otherwise viewers may misunderstand how extra votes affect the result.'),
        p(f'Across 70 held-out weeks, the candidate reduced top-half judge eliminations from {pct(N[2])} to {pct(B["test_upset"])}. It also increased the fan standing of eliminated contestants: a real audience-agency cost. These are fixed-roster scenarios, not guaranteed changes to actual seasons, ratings or revenue.'),
        p('An automatic judge save was not selected by the equal-priority compromise. If retained for production reasons, announce its criteria and publish individual decisions. Technical, probabilistic and random save preferences affect controversy cases differently; the presence of a bottom-two mechanism alone does not identify the eventual loser.'),
        p('The observed S27 final is a useful stress test. Under average judge ranks, no strict fan ranking could let Bobby Bones win that final roster using rank aggregation. This demonstrates a scoring constraint, not who would win an entirely different season.'),
        p('Before permanent adoption, use anonymized vote shares for independent audit and measure viewer understanding, satisfaction and concentration in a prospective pilot. Announce weights, ties, voting windows and special-episode exceptions. Our uncertain hidden-vote estimates should not replace an audit of actual ballots.'))
    add('References and reproducibility',
        p('[1] COMAP. 2026 MCM Problem C: Data With The Stars. Official PDF, accessed 25 December 2026. https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf'),
        p('[2] COMAP. 2026_MCM_Problem_C_Data.csv. Official data, accessed 25 December 2026. https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C_Data.csv'),
        p('[3] COMAP. Use of AI Tools in COMAP Contests, v102025. https://www.contest.comap.com/undergraduate/contests/mcm/flyer/Contest_AI_Policy.pdf'),
        p('[4] Aitchison, J. (1982). The Statistical Analysis of Compositional Data. Journal of the Royal Statistical Society, Series B, 44(2), 139-177. Background for CLR analysis.'),
        p('[5] Patterson, H. D. and Thompson, R. (1971). Recovery of inter-block information when block sizes are unequal. Biometrika, 58(3), 545-554. Background for REML.'),
        p('[6] OpenAI Codex. Generative-AI assistance in research, modeling, code, checks, interpretation and drafting during this session. Exact backend model identifier was not independently exposed. See appended disclosure.'),
        p('Primary-source details and hashes: references/official_sources.md and input_manifest.json. The live general instructions page already describes 2027, so it is not used as evidence of all 2026 requirements. Original materials retain their rights.'),
        eq('pip install -r requirements.txt\npython src/download_data.py\npython src/analyze.py\npython src/verify.py\npython src/build_reports.py'),
        p('Seeds: 20260201 for baseline estimates, 20260202 for transition scenarios, 20260203 for policy bootstrap and alternative priors. The archive includes all estimates, conditional draws, season comparisons, controversy thresholds, regression tables, 150 policy candidates and independent validation.'),
        p('This main report has 18 pages including the one-page memo and references. The next page is AI disclosure outside that count. No official submission or complete contest interaction-log certification is represented.'))
    add('Report on Use of AI Tools',
        p('<b>Tool:</b> OpenAI Codex, a GPT-6-based assistant session as identified by the environment. Exact deployed backend model identifier and version were not independently exposed. Date: 25 December 2026.'),
        p('<b>Scope:</b> The assistant substantially assisted with official-source research, modeling assumptions, code generation and revision, computations, result checks, interpretation and English/Chinese drafting. An assistant research subtask checked primary sources. This was not limited to translation or grammar.'),
        p('<b>Exact principal request:</b> Help search for 2026 MCM C, improve the supplied outline, complete all results and publish on GitHub. The verbatim Chinese request is retained in AI_USE_REPORT.md.'),
        p('<b>Outputs:</b> Full generated analysis scripts, report sources, result tables and documentation accompany this study. The original supplied outline is preserved separately as an unverified input.'),
        p('<b>Checks:</b> Numerical claims derive from saved tables. Official worked examples, panel transitions, all saved outcome constraints and all S27 fan permutations are independently checked in src/verify.py. These checks are not human verification of secret votes.'),
        p('<b>Record limitation:</b> This is a truthful use summary, not a certified verbatim transcript of every query and public tool output. A contest team must preserve the original full interaction record and append required exact queries and outputs under COMAP policy [3] before contest use. No human-authorship verification, signature, team number or completed submission is represented.'),
        p('This page is outside the 18-page main solution. See AI_USE_REPORT.md for the exact principal request and disclosure boundaries.'))
    return pages

def chinese_pages():
    pages=[]
    def add(title,*blocks): pages.append(dict(title=title,blocks=list(blocks)))
    add('2026 美赛 C 题：完整结果说明',
        p('<b>核心判断：</b>保留你原先“隐变量反演、规则比较、机制设计”的主线，但把识别、拟合、预测和因果反事实分开。最有价值的改进是诚实说明哪些结论由数据确定，哪些取决于先验和节目规则假设。'),
        p('官方题为 Data With The Stars。已整理 34 季、421 条参赛记录，得到 335 个有效周、2,777 条选手周，完成四问的计算与报告。英文主体 18 页，另附 1 页 AI 说明；没有虚构队号或比赛提交。'),
        table([['结果','数值'],['可用约束周 / 可行率 / 点估计一致率',f'{S["constrained_weeks"]} / 100% / 100%'],['顺序淘汰预测准确率',pct(S['prequential']['hit'])],['仅评委分预测基线',pct(S['prequential']['judge_only_hit'])],['Rank 与 Percent 的情景分歧率',pct(C['disagreement'])],['推荐折中规则','评委 50% → 70%；软上限 3/n；不自动救人']]),
        p('真实粉丝票未公布，因此输出为条件份额和区间，不是恢复出的真实绝对票数。用淘汰结果约束出的 100% 拟合率也不能作为独立预测能力。读取所有数字时都需要保留这两个边界。'),
        p('原方案中“Rank 必然更不确定”“人数越多份额区间越宽”“固定历史票即可判断整个新赛季冠军”“原始票熵能衡量换规则后的参与提升”均不是普遍成立的结论，本研究已经修正。'))
    add('数据与第一问：估计的是可行集合',
        p('N/A 第四位评委与未播周不同于淘汰后的 0 分。只有周总分为正的选手进入 scored roster。显式淘汰标签与相邻名单联合核对，恢复 S1 W5 Joey McIntyre 与 S3 W9 Joey Lawrence 的离场。Diana Nyad 的 S18 淘汰标签与正分周冲突，标记并排除该条投票约束。退赛不施加投票淘汰约束。'),
        eq('Percent: q_i=J_i/sum J; s_e-s_k <= q_k-q_e; s_i>=0; sum s_i=1.'),
        p('Percent 可行集合是凸多面体；LP 给出每个选手份额的精确边际支持界。Rank 使用评委名次与粉丝名次之和，集合通常非凸；末二机制只要求实际淘汰者落在末二，多淘汰周以末 k 抽象并标记。'),
        p('主参考先验 Dirichlet(1)，每周独立拒绝采样保留 512 个联合份额向量。Percent 的点估计用均值；Rank 用最接近均值的可行样本，避免非凸集合中均值不满足约束。另公开均值、分位数和联合抽样。'),
        table([['时代','平均 95% 份额区间宽度']]+[[e,num(S['uncertainty']['mean'][e])] for e in ['percent','rank','rank_save']]),
        p('这些是依赖先验的条件区间，不是已测量真实票数的频率学置信区间。不同年代名单规模、决赛信息、淘汰人数都不同，不可仅凭时代均值推断因果。结果 fan_estimates.csv 共 2,777 条；identified_low/high 只为 Percent 提供精确 LP 支持界。'))
    add('验证与第二问：有差异，也有负结果',
        p(f'293 个可用约束周全部可行，42 周没有可用结果约束。对 246 次可顺序评估事件，上一周估计票份额结合本周分数的准确率为 {pct(S["prequential"]["hit"])}，低于评委分基线 {pct(S["prequential"]["judge_only_hit"])}。模型没有学到可靠的跨周预测人气，应保留这一负结果。'),
        p('独立检查复现官方附录两个示例，所有保留样本通过非负、份额和与淘汰约束检查；Rank 样本失败数为 0，Percent 最大正向约束违反为 0，名单变化中未解释离场为 0。它们证明实现符合假设，不能证明隐藏票就是真值。'),
        p(f'同周同名单同票份额比较，Rank 与 Percent 的平均分歧概率为 {pct(C["disagreement"])}。淘汰者粉丝名次百分位：Percent {num(C["percent_fan_loss"])}，Rank {num(C["rank_fan_loss"])}；越低越保护高人气。该参考模型下 Percent 更偏向观众支持，Rank 更保护技术排名。'),
        table([['指标','Percent','Rank'],['被淘汰者评委排名百分位',num(C['percent_technical_loss']),num(C['rank_technical_loss'])],['评委上半区被淘汰比例',pct(C['percent_upset']),pct(C['rank_upset'])]]),
        p('四位争议选手逐周检验技术优先、分差 logit、随机救人三类偏好。生存阈值以固定对手相对份额为条件，本身也有不确定分布。全部 34 季的比较和个案表均公开；这些不是独立于历史拟合的因果估计。'))
    add('S27 的确定性结论与第三问',
        p('<b>S27 决赛：</b>Evanna、Milo 的评委分均为 30，平均名次 1.5；Alexis 为 28.5、名次 3；Bobby 为 27、名次 4。即使 Bobby 粉丝第一，总名次仍为 5。两位评委领先者至少一位粉丝名次不超过 3，总名次不超过 4.5，必排在 Bobby 前。'),
        p('枚举全部 24 种严格粉丝排序，没有一种可让 Bobby 在该决赛名单、平均评委名次约定下用 Rank 夺冠。这个结论不依赖粉丝先验，但不能推断换规则整季由谁夺冠：早淘汰者之后的表现未观测。'),
        p('第三问主分析只用每条参赛记录首次正分周，避免走得远的人获得更多回归权重。双因变量是周内标准化评委分、估计份额 CLR；控制年龄及平方、行业、赛季、是否美国来源，舞伴作随机截距，以 REML 拟合。'),
        p(f'40 岁附近年龄每增加 10 岁，评委得分关联为 {num(JA.estimate)} 个标准差，95% 区间 [{num(JA.lower)}, {num(JA.upper)}]；粉丝 CLR 为 {num(FA.estimate)}，区间 [{num(FA.lower)}, {num(FA.upper)}]，跨 0。不能写成“观众没有年龄偏好”。'),
        p(f'舞伴 ICC：评委 {pct(S["factors"]["judge_z"]["icc"])}，估计粉丝 {pct(S["factors"]["fan_clr"]["icc"])}。配对不随机，所以不是舞伴因果贡献。另有按选手赛季聚类的离散淘汰风险描述与 32 组后验抽样回归敏感性。当前票由同一淘汰结果反演，风险回归含循环解释，不能用来再次验证票数。'))
    add('第四问：推荐方案、收益与代价',
        eq('w(t)=0.5+0.2*(t-1)/(T-1);\nf_i=min(s_i,3/n)/sum_j min(s_j,3/n);\nA_i=w(t)*q_i+(1-w(t))*f_i，最小者淘汰。'),
        p('先截断再归一化的是软上限，最终 f_i 仍可能大于 3/n。推荐方案不自动评委救人。150 个候选在 S1–24 的 180 个周次上选技术损失与粉丝损失的 Pareto 折中；S25–34 的 70 周留作评估。决赛与含退赛周不参与选择。'),
        table([['留出周指标','50/50 Percent','推荐规则'],['技术损失',num(N[0]),num(B['test_technical_loss'])],['粉丝损失',num(N[1]),num(B['test_fan_loss'])],['评委上半区被淘汰',pct(N[2]),pct(B['test_upset'])],['标准化末两名分差',num(N[3]),num(B['test_scaled_margin'])]]),
        p(f'技术损失变化为 {num(B["test_technical_loss"]-N[0])}，配对赛季 bootstrap 95% 区间 [{num(P["test_change_ci"][0][0])}, {num(P["test_change_ci"][1][0])}]；粉丝损失增加 {num(B["test_fan_loss"]-N[1])}。这是用部分观众选择权换技术保护，不能只呈现收益。分差只是悬念代理，没有收视证据。'),
        p('Dirichlet(0.5)、(1)、(2) 三种独立条件先验下，Percent 更保护粉丝、所选方案更保护技术且付出粉丝代价的方向一致。它们不代表全部先验。S28 恢复 Rank 与后续救人持续均须按题面边界作假设，不能引用 2027 实时规则追认 2026。'),
        p('最高价值的下一步是获取匿名真实份额或独立审计汇总，再前瞻试点，记录观众理解度、满意度、投票集中度和救人决定。规则更改有沟通与信任成本，不能承诺制作成本为零或节目收入提高。'))
    add('交付与复现',
        table([['文件 / 目录','内容'],['solution_en.pdf / .md','英文论文：18 页主体 + AI 附录；含摘要、目录、memo、参考文献'],['解题与结果说明.pdf / .md','中文结论与模型边界'],['results/','全部估计、联合样本、比较、回归、赛制与校验'],['figures/','六张论文图'],['src/','下载、建模、独立校验、报告生成'],['references/official_sources.md','一手来源与题面要求'],['input_manifest.json','官方原文件 URL 和 SHA256'],['publish_github.ps1','登录可用后创建仓库、推送并核对远程 commit']]),
        p('复现顺序：安装 requirements.txt；运行 src/download_data.py、src/analyze.py、src/verify.py、src/build_reports.py。Windows 报告使用微软雅黑与 Arial，非 Windows 使用 ReportLab 内置字体。原始官方文件本地保留，公共仓库通过忽略规则排除官方 PDF/CSV 与下载网页，保留下载器与来源校验。'),
        p('AI 实质参与资料、模型、代码、计算检查和中英文写作，不能只声明翻译。AI_USE_REPORT.md 诚实记录用途与日志边界；若用于比赛，团队需保留原始完整交互并按政策补齐准确 Query/Output。当前不是已核证完整交互日志或正式参赛提交。'),
        p('只有 GitHub 远程 commit 校对通过后才生成 publication_receipt.json；不把本地 commit、登录页面或一次推送尝试冒称发布成功。官方题面与数据版权归 COMAP。'))
    return pages

def make_pdf(pages,target,chinese=False):
    wind=Path('C:/Windows/Fonts')
    if wind.exists():
        for name,path in [('Body','arial.ttf'),('Bold','arialbd.ttf'),('CJK','msyh.ttc')]: pdfmetrics.registerFont(TTFont(name,str(wind/path),subfontIndex=0))
        pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Body',boldItalic='Bold')
        pdfmetrics.registerFontFamily('CJK',normal='CJK',bold='CJK',italic='CJK',boldItalic='CJK')
    else:
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
    font=('CJK' if wind.exists() else 'STSong-Light') if chinese else ('Body' if wind.exists() else 'Helvetica')
    bold=font if chinese else ('Bold' if wind.exists() else 'Helvetica-Bold')
    body=ParagraphStyle('body',fontName=font,fontSize=9.7 if chinese else 10.2,leading=15 if chinese else 14.2,spaceAfter=9,textColor=colors.HexColor('#243746'),wordWrap='CJK' if chinese else None)
    heading=ParagraphStyle('heading',fontName=bold,fontSize=19,leading=26,spaceAfter=18,textColor=colors.HexColor('#123b53'))
    caption=ParagraphStyle('caption',parent=body,fontSize=8.3,leading=11,textColor=colors.HexColor('#557181'))
    mono=ParagraphStyle('eq',parent=body,fontSize=9.3,leading=14,backColor=colors.HexColor('#edf5f8'),borderPadding=7,spaceBefore=4,spaceAfter=12)
    cell=ParagraphStyle('cell',parent=body,fontSize=8.4,leading=11,spaceAfter=0)
    doc=SimpleDocTemplate(str(target),pagesize=(595.28,841.89),rightMargin=47,leftMargin=47,topMargin=58,bottomMargin=48,title='2026 MCM C - Data With The Stars',author='Modeling study; AI assistance disclosed')
    story=[]
    for i,page in enumerate(pages):
        story.append(Paragraph(page['title'],heading))
        for kind,value in page['blocks']:
            if kind=='p': story.append(Paragraph(value,body))
            elif kind=='eq': story.append(Paragraph(html.escape(value).replace('\\n','<br/>'),mono))
            elif kind=='table':
                rows=[[Paragraph(html.escape(str(c)),cell) for c in row] for row in value]; n=len(rows[0]); widths=[doc.width/n]*n
                if n==2: widths=[doc.width*.55,doc.width*.45]
                t=Table(rows,colWidths=widths,hAlign='LEFT',repeatRows=1)
                t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e4eef4')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f6f8fa')]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#a8becb'))]))
                story.extend([t,Spacer(1,12)])
            elif kind=='fig':
                name,cap=value; im=Image(str(ROOT/'figures'/name)); factor=min(doc.width/im.imageWidth,222/im.imageHeight); im.drawWidth=im.imageWidth*factor; im.drawHeight=im.imageHeight*factor
                story.extend([im,Spacer(1,4),Paragraph(cap,caption),Spacer(1,8)])
        if i<len(pages)-1: story.append(PageBreak())
    def footer(canvas,doc):
        canvas.saveState(); canvas.setStrokeColor(colors.HexColor('#c3d4de')); canvas.line(47,804,548,804); canvas.setFont(font,8); canvas.setFillColor(colors.HexColor('#557181'))
        canvas.drawString(47,816,'2026 MCM C | Data With The Stars | Research study')
        label=f'{doc.page} / {len(pages)}' if chinese else (f'{doc.page} / 18' if doc.page<=18 else 'AI disclosure | outside main page count')
        canvas.drawRightString(548,29,label); canvas.restoreState()
    doc.build(story,onFirstPage=footer,onLaterPages=footer)

def markdown(pages,target):
    lines=[]
    def clean(t): return re.sub('<[^>]+>','',t.replace('<br/>','\n'))
    for page in pages:
        lines.extend(['# '+page['title'],''])
        for kind,value in page['blocks']:
            if kind=='p': lines.extend([clean(value),''])
            elif kind=='eq': lines.extend(['~~~text',value.replace('\\n','\n'),'~~~',''])
            elif kind=='table':
                lines.extend(['| '+' | '.join(map(str,value[0]))+' |','| '+' | '.join(['---']*len(value[0]))+' |'])
                lines.extend('| '+' | '.join(map(str,row))+' |' for row in value[1:]); lines.append('')
            elif kind=='fig': lines.extend([f'![{value[1]}](../figures/{value[0]})','',value[1],''])
    target.write_text('\n'.join(lines),encoding='utf-8')

def main():
    en=english_pages(); zh=chinese_pages(); assert len(en)==19
    make_pdf(en,REPORT/'solution_en.pdf'); make_pdf(zh,REPORT/'解题与结果说明.pdf',True)
    markdown(en,REPORT/'solution_en.md'); markdown(zh,REPORT/'解题与结果说明.md')
    versions={'python':platform.python_version()}
    for name in ['numpy','pandas','scipy','matplotlib','reportlab','pypdf','PyMuPDF']:
        try: versions[name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError: versions[name]='not available'
    (ROOT/'results/environment.json').write_text(json.dumps(versions,indent=2),encoding='utf-8')
    print('Built English report and Chinese guide.')
if __name__=='__main__': main()
