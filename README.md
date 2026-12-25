# 2026 MCM C · Data With The Stars

基于 COMAP 官方 S1–34 数据完成的可复现研究：**票份额部分识别 → 同周规则情景比较 → 特征关联 → 赛制 Pareto 折中**。

先读 [中文结果说明](reports/解题与结果说明.md) 或 [英文论文 PDF](reports/solution_en.pdf)。英文论文主体 18 页，另附 1 页 AI 说明，包含摘要、目录、完整解答、1 页制作方 memo 和参考文献。中文 PDF 为 6 页。

## 主要结果

| 项目 | 结果 |
|---|---|
| 数据覆盖 | 34 季，421 条参赛记录，335 周，2,777 条选手周 |
| 反演约束 | 293 个结果约束周全部可行，点估计全部复现拟合约束 |
| 顺序预测 | 246 次事件准确率 21.5%，低于评委分基线 36.2% |
| 同输入规则分歧 | Rank 与 Percent 约 24.7% 的周次情景不同 |
| S27 决赛 | 24 种粉丝严格排序中，无一种能让 Bobby Bones 在平均评委名次的 Rank 规则下夺冠 |
| 年龄关联 | 40 岁附近每增加 10 岁，评委分关联下降约 0.289 个周内标准差；估计粉丝 CLR 区间跨 0 |
| 赛制候选 | 150 个，S1–24 选择，S25–34 留出评价 |
| 推荐试点 | 评委权重 50% → 70%，原始份额软上限 3/n 后归一化，不自动救人 |
| 留出上半区淘汰率 | 20.8% → 16.1%，同时付出更高粉丝损失 |

**这些不是实测粉丝票。** 隐藏票数不能唯一恢复。100% 历史拟合来自结果约束，不能替代真实票数验证。规则比较固定实际周名单，不声称重建出另一整个赛季。推荐机制有观众选择权代价，适合前瞻试点。

## 复现

需要 Python 3.10+。在项目根目录执行：

~~~bash
python -m venv .venv
# 激活虚拟环境后：
pip install -r requirements.txt
python src/download_data.py
python src/analyze.py
python src/verify.py
python src/build_reports.py
~~~

主采样、年代敏感性、赛制 bootstrap 分别固定种子 20260201、20260202、20260203。每周主模型保留 512 个独立条件样本。不同 SciPy/NumPy 版本可能产生轻微浮点差异，运行环境见 results/environment.json。Windows 报告使用系统 Arial 与微软雅黑；其他平台使用 ReportLab 内置字体。

## 目录

~~~text
reports/        英文论文、中英文可编辑文本、中文指南
results/        全量结果与独立校验
figures/        六张论文图
src/            下载、分析、验证、报告生成代码
references/     官方来源核验、用户原思路、方法修正
input_manifest.json   官方输入原字节校验与来源
AI_USE_REPORT.md      AI 用途及交互记录边界
publish_github.ps1    GitHub 创建/推送/远程 commit 校验
~~~

关键结果文件：

- [fan_estimates.csv](results/fan_estimates.csv)：全部选手周点估计、条件均值、95% 区间、Percent 精确 LP 边界。
- [posterior_draws.npz](results/posterior_draws.npz)：键 s{season}_w{week}，每个数组形状为 512 × 当周人数；列顺序见 panel_estimated.csv。
- [week_diagnostics.csv](results/week_diagnostics.csv)：规则、约束、可行性、拟合、多人淘汰抽象标记。
- [season_comparison.csv](results/season_comparison.csv)、[controversy_cases.csv](results/controversy_cases.csv)：34 季规则比较与四个个案。
- [factor_coefficients.csv](results/factor_coefficients.csv)、[partner_effects.csv](results/partner_effects.csv)：关联模型与舞伴收缩效应。
- [policy_grid.csv](results/policy_grid.csv)：全部 150 个候选及训练/留出指标。
- [summary.json](results/summary.json)、[validation.json](results/validation.json)：机器可读摘要和校验。
- [DATA_DICTIONARY.md](results/DATA_DICTIONARY.md)：全部字段解释。

## 已修正的数据与方法问题

相邻名单恢复 S1 W5 Joey McIntyre、S3 W9 Joey Lawrence 两次未写作 Eliminated 的离场；Diana Nyad 的 S18 标签/评分时间冲突明确标记并排除该投票约束。S28 是 Rank 恢复的工作假设；题面没有确认救人机制的结束季。Rank 区间不保证普遍宽于 Percent；人数增加也不保证原始份额区间变宽。

主模型用直接拒绝采样而非 MCMC；Rank 点估计取可行样本，避免非凸可行域中均值不满足规则。独立校验复现官方示例、全部样本约束、名单变化和 S27 精确枚举。没有隐藏预测不如基线的结果。

## GitHub 发布

已登录 GitHub 且 Git 凭据可用时，在 PowerShell 运行：

~~~powershell
.\publish_github.ps1
# 如希望私有仓库：
.\publish_github.ps1 -Private
~~~

脚本默认创建当前登录用户下的公开仓库 mcm2026c-data-with-the-stars，不覆盖已有不同 origin，不强推；成功后验证远程 main 与本地 commit 一致，再写 publication_receipt.json。若没有可用登录，在自己的终端先运行 git credential-manager github login --device；不要将 token 发到聊天或提交到仓库。

## 来源、权利与 AI

官方原文件见 [来源核验](references/official_sources.md) 与 [下载器](src/download_data.py)。本地交付包含原文件，公共 Git 仓库忽略官方 PDF/CSV 与下载网页，以免对它们误作开源许可。COMAP 保留官方题面、数据与政策的原权利。项目不改变原始资料的授权条件。

本项目的原创程序代码按 MIT 许可；报告、派生结果及第三方材料不适用该代码许可。AI 实质参与了建模、代码、计算检查和写作。当前是研究报告，不是已完成的官方参赛提交；实际参赛团队仍需审阅结论、填写真实队号并按政策保留和补齐完整 AI 查询/输出记录。
