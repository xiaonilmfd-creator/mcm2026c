# 结果文件与字段

所有 share 为 0–1 份额。entry_id 是官方 CSV 的 0 起始行号，标识 celebrity-season，而非永久明星 ID。season、week 为官方季与周。结果按周等权，不按票数或选手数加权。

| 文件 | 粒度 / 字段 |
|---|---|
| panel.csv | scored contestant-week；judge_total 为可用评委分之和；eliminated 为可建模投票离场；withdrawn 为末正分周退赛；departure_source 标出标签、名单恢复或 timing_conflict_excluded；ambiguous_departure 记录争议时间；era 为工作规则；final 是最后正分周 |
| fan_estimates.csv | fan_share：规则兼容代表点；posterior_mean/median：条件样本统计；ci_low/high/width：2.5%–97.5% 条件参考区间；identified_low/high：Percent 的精确 LP 支持边界，Rank 留空；interval_type 说明差别 |
| panel_estimated.csv | 上两者的一对一合并；同周行顺序即 NPZ 的列顺序 |
| posterior_draws.npz | s{season}_w{week}：512×n 联合份额样本，不可把各人边界任意拼接 |
| week_diagnostics.csv | constrained：使用淘汰或完整决赛顺序；feasible：模型可行；point_consistent：代表点满足拟合；rank_acceptance：历史命名，当前为相应拒绝采样接受率；split_rhat_max：独立半样本的描述诊断，不是 MCMC 证明；percent_margin：最安全淘汰者与最危险幸存者的总分间隔；multi_elim_abstraction：末 k 简化 |
| prequential_validation.csv | 仅用之前估计与本周评分/名单的预测；hit/judge_only_hit 为精确淘汰集合命中；predicted/actual 为 entry_id 列表 |
| rule_comparison.csv | 单周 Rank/Percent 配对情景；disagreement 为淘汰集合不同的样本比例；fan_loss 为淘汰者粉丝名次百分位；technical_loss 为评委名次百分位；upset 为评委百分位 >0.5 的比例 |
| season_comparison.csv | 单周比较的各季等周均值；部分数字列的均值仅用于汇总，n_eliminated 的均值不是赛季总数 |
| finals_scenarios.csv | 固定实际决赛名单；actual_champion_probability 为历史冠军在新规则的条件胜率；modal_champion 为样本众数，不是整季反事实冠军 |
| controversy_cases.csv | 四个争议选手的单周淘汰概率；technical_save 为淘汰末二中低评委分者；logit_save 按分差；random_save 随机；多人淘汰无单次救人模型 |
| survival_thresholds.csv | 单次淘汰、Percent 条件下选手自身份额阈值的中位数与区间；对手保持每个样本内相对份额 |
| transition_sensitivity.csv | Rank 切换点 27/28/29；status 对无接受样本事件作保守标记；S27 的精确不可行证明另见 validation.json |
| first_week_analysis.csv | 每个 entry 首次正分周，421 行；judge_z 周内标准化；fan_clr 是条件均值份额的 CLR |
| factor_coefficients.csv | 首周独立因变量混合模型；estimate/se、模型 95% 区间与近似 p；Age per 10 years 是 40 岁附近局部线性项，另含平方 |
| partner_effects.csv | 舞伴随机截距 BLUP 与参赛次数；非因果排行榜 |
| factor_posterior_sensitivity.csv | 32 个完成数据集的粉丝固定效应回归系数；不是完整层级贝叶斯后验 |
| descriptive_hazard.csv | pooled logit 风险描述，按 entry 聚类 sandwich；odds_ratio 不是 Cox hazard ratio；当前反演票与淘汰响应存在循环解释 |
| vif.csv | 首周固定效应设计的共线性诊断 |
| policy_grid.csv | w0/w1/cap/save 参数；训练与留出技术损失、粉丝损失、upset、scaled_margin；pareto 与 selection_distance 只用训练集；cap=inf 为无上限 |
| prior_sensitivity.csv | alpha=0.5/1/2，各周直接条件样本512；effective_draws 代表保留独立样本数，不是重要性加权 ESS；selected_minus_baseline 列含全部比较周，并非仅留出评价 |
| validation.json | 官方示例、全部样本约束、浮点误差、名单完整性与 S27 排序穷举 |
| roster_audit.json | 未解释名单转移；空数组表示排除标记之后无未解释项，不代表原始数据从无冲突 |
| data_anomalies.csv | 人工规则明确识别的名单恢复和标签时间冲突 |
| summary.json | 主结果、混合模型 ICC、赛制基线与所选点、留出配对 bootstrap 区间；low_importance_ess 为旧诊断字段，当前直接采样故为0 |
| environment.json | 实际运行依赖版本 |

所有条件区间依赖规则、先验和结果约束；95% 不是对真实隐藏票数已得到独立验证的覆盖保证。无结果周保留对称先验。
