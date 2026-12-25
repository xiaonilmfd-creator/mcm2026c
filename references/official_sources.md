# 2026 MCM C 官方来源核验记录

核验日期：2026-12-25。本记录依据 COMAP 原始题面、原始 CSV、题面直接链接的 AI 政策及官方题目索引，不以解题博客或非官方赛制整理作为事实依据。原始文件的字节数、SHA256 与来源 URL 见项目根目录的 `input_manifest.json`。

## 1. 一手来源与可复核文件

| 编号 | 官方来源 | 本地副本 | 用途 |
|---|---|---|---|
| P | [2026 MCM Problem C: Data With The Stars](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf) | `data/raw/2026_MCM_Problem_C.pdf` | 本题问题、规则描述、任务、数据说明和页数要求的最高优先级来源 |
| D | [2026_MCM_Problem_C_Data.csv](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C_Data.csv) | `data/raw/2026_MCM_Problem_C_Data.csv` | 建模唯一官方原始数据 |
| I | [2026 官方题目索引](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/) | `references/2026_problem_index.html` | 核实 C 题名称及 PDF/CSV 下载链接由官方同时提供 |
| A | [Use of AI Tools in COMAP Contests](https://www.contest.comap.com/undergraduate/contests/mcm/flyer/Contest_AI_Policy.pdf) | `references/Contest_AI_Policy.pdf` | 题面 PDF 超链接指向的 AI 政策，下载版本标记为 `v102025`，版权年份 2025，共 2 页 |
| R | [Contest Rules, Registration and Instructions](https://www.contest.comap.com/undergraduate/contests/mcm/instructions.php) | `references/contest_instructions.html` | 仅用于检查实时网页年代；当前页面明确是 2027 年规则，不能据此认定 2026 年所有细节 |

P 与 D 的 SHA256 分别为：

```text
2026_MCM_Problem_C.pdf
f3c31a1128b5571f392046cea0cd64320a8b6e2617c1857114fa55f6966ce681
2026_MCM_Problem_C_Data.csv
ea99caec6ea243bdb450a1971a95ba8a95701a93be7ff29f0ba3c57d72ddff52
```

## 2. 全部实质任务

以下均来自 [P，第 2 页](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf)。

1. 逐选手、逐参赛周估计未知且保密的观众投票；检查估计是否能产生与每周真实淘汰结果一致的结果，给出一致性度量；给出估计的不确定性度量，并检查不确定性是否随选手、周次变化。
2. 使用估计观众票与其他数据，对每个赛季同时应用 rank 与 percentage 两种合成方法，比较差异，判断是否有一种方法更偏向观众投票。
3. 对评委与观众意见有分歧的争议选手比较两种方法是否改变结局，并分析增加“末位两组由评委决定淘汰”的影响。题目建议但不限于：S2 Jerry Rice、S4 Billy Ray Cyrus、S11 Bristol Palin、S27 Bobby Bones。随后建议未来采用哪种方法及是否保留评委选择。
4. 用包含估计观众票的数据，分析职业舞伴和明星特征（年龄、行业等）对表现的影响；比较这些因素对评委分与观众票的影响是否相同。
5. 提出一个每周同时使用观众票与评委分的新制度，解释为何它更公平或在其他明确目标上更好，并向节目制作方提供支持证据。
6. 完成不超过 25 页的报告，并在其中附 1–2 页给 DWTS 制作方的备忘录，概括结果并提供未来制度建议。

题目允许酌情补充额外信息或数据，但必须完整记录来源；这不是必须抓取额外数据的要求。[P，第 2 页](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf)

## 3. 赛制：可核实事实与必须标明的假设

| 事项 | 官方题面能够支持的陈述 | 建模与写作边界 |
|---|---|---|
| S1–2 合成法 | 最初两季用评委名次和观众票名次合成 | 可以将 S1–2 rank 写为题面事实 |
| S3 后变化 | S2 Jerry Rice 争议后改为百分比；附录列 S3–27 为 percent，并带有回归年份不确定的脚注 | 以 S3–27 percent 作为题面建议分期，同时保留边界不确定性说明 |
| 回归 rank 的季数 | 正文说在 S28 附近回归 rank，精确季数未知，但假定 S28 是合理的；附录写 S28–34 rank，并以脚注重申不确定性 | **“S28 恢复 rank”是题面认可的工作假设，不是已查证的节目历史精确事实** |
| 评委末二选择开始 | 正文明确从 S28 开始，先按合成结果确定末位两组，再由评委选择淘汰其中一组 | 可以把 S28 起点写为题面事实 |
| 评委末二选择终止 | 题面没有给出终止季或逐季开关表 | **不能仅据题面断言 S28–34 一直实行；也不能据题面断言 S32 取消。** 如采用 S28–31 救人、S32–34 直接淘汰，必须注明外部假设并做敏感性分析，或另行补入官方节目来源 |
| 末二内评委决策 | 题面说评委现场投票选择淘汰谁 | “总分较低者必被淘汰”只是简化决策模型，题面没有规定；它不是已观测的评委投票记录 |
| 平票规则 | 附录给合成示例，但没有穷尽所有平票破除规则 | rank 并列处理、相同合成值的淘汰等必须作为算法假设明示 |
| 决赛 | 题面说明决赛以合成分排名，通常三组，有时四或五组 | 不能把普通单人淘汰的约束机械施加到全部决赛 |

来源：[P，第 1 页及第 4–5 页附录与脚注](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf)。本记录没有从非官方报道补齐实际节目赛制年代。

两种合成法的方向应正确处理：rank 法将评委名次与观众名次相加，数值越大越差；percentage 法将选手评委总分占当周所有在赛选手总分的比例与观众票比例相加，数值越小越差。把百分比和除以 2 不改变当周排序。[P，第 4–5 页](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf)

## 4. 数据内容与清洗上的事实边界

- 官方 CSV 覆盖 S1–34；本次直接读取下载文件核验为 **421 行、53 列、34 个不同赛季**，赛季范围 1–34。9 列为选手/赛季信息，44 列是 week1–week11、judge1–judge4 的评分。421 是选手参赛赛季记录数，不等于去重后的独立明星人数。[D](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C_Data.csv)
- 字段包含 `celebrity_name`、`ballroom_partner`、`celebrity_industry`、`celebrity_homestate`、`celebrity_homecountry/region`、`celebrity_age_during_season`、`season`、`results`、`placement` 和评分字段；没有真实观众票、观众总票数、末二名单或逐评委救人票。[P，第 3 页表 1；D](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf)
- 常规单支舞分为 1–10；多个舞蹈平均、bonus 平摊、团体舞平均可导致小数。不能把小数一律判为脏数据。[P，第 3 页数据注释 1](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf)
- `judgeY` 只表示该场评分顺序，不代表跨周、跨季同一位评委。不能用该列序号直接估计某位实名评委的固定效应。[P，第 3 页数据注释 2](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf)
- `N/A` 可能表示该周无第 4 位评委，或该赛季根本没有对应周；二者都不能统一当作 0 分。0 分是选手淘汰后剩余周的结构性填充值，不是实际舞蹈零分。[P，第 4 页数据注释 6–7](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf)
- 各季人数、周数不同；存在无淘汰周和多人淘汰周；S15 是唯一全明星回归季。需要逐周识别在赛集与事件，不能预设所有赛季每周恰好淘汰一人。[P，第 4 页数据注释 3–5](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf)
- 表 1 的 season 示例写到 32，只是示例文字；题面正文、数据文件说明及 CSV 实际均为 S1–34，不应误读为数据只到 S32。[P，第 1、3 页；D](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf)
- 附录的观众票为人工构造的演示值，题面明确说不能当作真实票数。不得把例表里的 110 万、370 万等用作真实投票训练标签。[P，第 4–5 页](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf)

**可识别性判断（研究判断，并非官方声称）：** 仅由淘汰结果、评委分和名次约束无法识别观众绝对票数尺度，通常也不能唯一识别票份额。因此应将输出称为在明确先验和赛制假设下的估计票份额/支持度及其区间；若报告“票数”，需要写明人为设定的当周总票数尺度。对训练期淘汰结果的一致性也不是对隐藏真实观众票的独立验证。

## 5. 25 页、备忘录及 AI 报告要求

[P，第 3 页](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf)直接规定：

1. PDF 主体不超过 **25 总页**，包含一页 Summary Sheet、目录、完整解答、**1–2 页 memo**、参考文献；绘图、表格、计算及附加材料也纳入总页数。
2. 没有最低页数；接受部分解答。
3. 如果使用生成式 AI，必须遵守 COMAP AI 政策，把 AI Use Report 附在 PDF 末尾；该部分**不计入 25 页**。不能把参考文献、memo 或普通附录也算作豁免。

题面直接链接的 [A，第 1–2 页](https://www.contest.comap.com/undergraduate/contests/mcm/flyer/Contest_AI_Policy.pdf)为 `v102025`：

- 政策覆盖建模、代码、报告、翻译等全部学生工作，也包括嵌入式 AI、code-copilot 和自动补全。允许负责任使用，但要求公开诚实披露。
- 报告中应说明使用的模型和用途，使用文内引用，并在参考文献列出 AI 工具。仅在末尾写一句“使用 AI 润色”不足以披露实际大量建模、编码和写作协助。
- 使用者需核验 AI 生成内容及引用的准确性、有效性和适用性，并检查潜在抄袭。
- 25 页解答结束后增加题为 **Report on Use of AI Tools** 的部分；该部分没有页数限制，不计入主体 25 页。
- 政策的 ChatGPT 示例要求填入输入的准确措辞及完整输出；翻译示例允许只列翻译行为陈述，不必附完整翻译输入。示例不是本项目真实交互记录，不能直接复制或伪造为自己的使用日志。

本项目如果使用 Codex/ChatGPT 执行资料核验、模型编程、结果解释和文本生成，应据实披露这些用途；模型版本无法确认时应如实写明，不能编造版本号或人工独立完成声明。

## 6. 年代核验与发布边界

2026 题面和 2026 官方题目索引能够明确证明本题年份。核验时 [R](https://www.contest.comap.com/undergraduate/contests/mcm/instructions.php)的标题日期已是 **January 28 – February 1, 2027**，正文反复写 `2027`，因此本记录不把该页的截止时间、提交流程、字号等追认成已核实的 2026 年专属要求。2026 题面已经独立提供本项目最关键的 25 页、摘要、目录、memo、参考文献和 AI 报告要求。

当前通用规则页面确实写英文、至少 12pt、单 PDF、页眉队号/页码及匿名要求；如本项目采用这些作为保守排版标准，应表述为沿用当前通用格式的制作选择，而非声称已取得 2026 历史规则快照。[R](https://www.contest.comap.com/undergraduate/contests/mcm/instructions.php)

GitHub 复现实验仓库并不等于已完成 COMAP 正式参赛提交，也不是获奖论文。官方题面有 COMAP 版权标识，下载链接未展示对原始题面和数据的宽松开源许可；项目代码所用开源许可证应明确排除 COMAP 原始题面/数据等第三方材料，保留原始出处与归属。这里只核对了来源与声明，没有替 COMAP 授予再许可。

## 7. 可复核结论

最高优先级需要保留的假设声明是：**以 S28 为 rank 回归点是题面明确许可但仍不确定的假设；评委救人的结束季在题面与数据中不可观测；观众票绝对尺度不可由数据识别。** 这三点直接影响模型解释及不确定性，不应在论文中写成无条件事实。
