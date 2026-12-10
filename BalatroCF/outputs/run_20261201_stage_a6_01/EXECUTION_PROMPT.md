# Stage A.6 执行指令快照

> 来源：用户于 2026-12-01 在 Codex 对话中直接授权的完整任务消息。下文为本轮执行时保存的任务快照；本文件只属于 `run_20261201_stage_a6_01`，不改写旧协议或历史 Prompt。

## 0. 任务授权与研究目标

现正式授权启动 Stage A.6。

本轮不再无限扩展 Balatro 动作接口，而是在现有受限但可复现的评测环境下，建立能够支持后续单步与短续跑对照实验的候选决策状态集合。

项目长期研究目标为：Validity-Aware Evaluation of Evolving Long-Horizon Agents under Budget Constraints。研究局部测验与长期能力之间的效度失配、测试长度的增量信息，以及 Agent 能力分布变化时的高效测量方法。本轮仅验证决策状态采集效率、覆盖范围、可恢复性与成本，不进行预测效度分析。

## 1. 继承成果与读取要求

开始时读取 `CODEX_NEXT_RUN.md`、`stage_a5_close_report.md`、`stage_a5_live_final_report.md`、`decision_state_audit.md`、`evaluation_protocol_v1.md`、`qualified_probe_manifest.csv` 和 `stage_a6_proposed_config.yaml`；更新项目任务入口为 Stage A.6，保留历史协议。

继承 3 个受限范围 QUALIFIED probe、12 个 PARTIAL 候选、已有 1/2/4 步短续跑及 5/5 后继重放证据、已验证的商店/卡包/出牌/弃牌动作及 67 项测试结果。除必要回归测试外，不重复 Stage A.5。

## 2. 冻结实验配置

仅使用已有 seed `SFQC9MERQW8`、`SFQUJBM6KCS`；统一 RED Deck、WHITE Stake、已验证版本及 `BCF-A5-EVAL-v1.0`。每个 seed 顺序运行 G0 Random Legal、G1 Greedy Economy、G2 Public Hand Greedy，最多六条轨迹。核对策略与动作接口版本；策略选择规则若改变，必须使用独立版本标签。不开发 G2+，不新增 seed，不调用 LLM。

## 3. 受限动作空间原则

明确区分：协议允许且通过当前状态合法性检查的运行时动作、仅经静态规则验证的候选动作、以及在具体 checkpoint 上已有真实执行证据的认证动作。一个状态的 ENGINE_VERIFIED 不推广到其他状态。Joker 出售须能可靠确认原生可出售，否则禁止；未验证 Tarot/Spectral 目标动作排除。冻结协议不足以支持安全推进时，记录具体阻塞并停止，不绕过合法性检查。动作数量和强制过渡只对当前受限协议成立。

## 4. 分阶段执行

### A.6-1 预检查

确认 RPC health、游戏版本与 checkpoint 兼容、冻结协议可执行、Observation 不含 seed/隐藏牌序/未来泄漏，并从第一条 RPC 起完整计时。复用安全启动与存档保护。

### A.6-2 第一批配对采集

先对第一个 seed 顺序运行 G0/G1/G2。每条轨迹优先采集多个选项的 SHOP、SELECTING_HAND 的出牌与弃牌、卡包或其他已支持阶段。每次有效决策前保存完整 Observation、结构化动作及前后继状态；复用动作 RPC 返回状态，避免冗余 gamestate 请求。

### A.6-3 第二批配对采集

只有第一批没有关键接口错误且预算充足才运行第二 seed 的三种策略。预算不足则保留未完成组合，不换 seed、不扩批次。两个 seed 都已用于历史实验，因此本轮只作工程复核，不是 held-out 测试。

## 5. Decision-driven Collection

Level 1 完整决策记录：每个有效决策记录 Agent-visible Observation、结构化动作空间、选择及参数、卡牌身份/索引、实际后继状态、阶段/Ante、seed/轨迹/root provenance、动作执行及采集成本。

Level 2 可恢复 checkpoint：按阶段、Ante、状态差异及策略分层选取，每轨迹建议不超过 4 个。不要每步完整存档/恢复。完整 Observation 与可恢复 checkpoint 独立统计。强制阶段过渡保留在日志但不计有效决策题。

## 6. 候选资格

目标是形成供 Stage B 使用的候选池，优先多语义动作、信息完整且无未来泄漏、checkpoint 可恢复、来源可追溯及可短续跑的状态。分别标记 CAPTURED、RESTORABLE、QUALIFIED、PARTIAL、REJECTED。正式 QUALIFIED 要求同一根状态至少两个语义不同动作均有真实执行证据、参数/身份/索引正确、后继完整；不要求穷举数百个出牌组合。争取 12–24 个可恢复候选和 4–6 个合格 probe，但达到预算即停。

## 7. 多样性与成本

统计策略状态数、SHOP/手牌覆盖、各 Ante 产率、动作类别及数量、资源/Joker/手牌/目标分布、精确重复与近重复、根状态关系。分别维护完整语义状态哈希和 Agent-visible Observation 哈希；相同 Observation 不等于相同隐藏状态或未来转移；同 seed/轨迹/checkpoint 分支不是独立随机样本。

从首次 health 起记录初始化、环境动作、RPC 客户端阻塞、readiness/切换等待、策略时间、Observation 清洗/存储、checkpoint 保存/恢复、认证、失败/重试/调试成本；不重叠计时。报告 C_capture、C_restore、C_qualification 以及全生命周期与增量成本。RPC 阻塞不称为网络延迟，零产出成本不得隐藏，截断不记自然失败。

## 8. 硬预算与 Stage B

真实实验总墙钟最多 60 分钟；每条轨迹最多 8 分钟或 80 次环境动作，先到为止；最多六条，剩余用于恢复和局部分支认证。预算含预检、采集、认证、收尾；不要求自然 GAME_OVER、Ante 5/7；不新增 seed、不开额外批次、不调用 LLM、不训练模型、不做 Fisher/OED、IRT 或预测效度拟合。

Stage B 只做离线方案设计：评估同根 1/2/4 步、从 4 步轨迹取前缀、多种真实行为不同策略家族、独立长期效标、决策次数/实际成本公平比较、策略家族及 seed 留出、饱和与地板诊断；提出候选特征和评分，区分动作合法性、局部收益、参考动作价值及长期能力。可评估复用 R0/R1 精确模拟器，但本轮不执行。

## 9. 验收、输出与停止

回答能否稳定取得真实多动作决策、是否覆盖 SHOP/手牌、重复状态数、策略分布差异、可恢复短续跑候选、候选和认证成本、是否足以支撑小规模 Stage B、是否需要更多 seed/G2/快模拟器。覆盖不足也可给 NO-GO；不宣称预测效度或完整动作空间已认证。

创建独立 run_id，交付：`stage_a6_final_report.md`、`stage_a6_state_coverage.csv`、`stage_a6_candidate_manifest.csv`、`stage_a6_qualified_probe_manifest.csv`、`stage_a6_cost_breakdown.csv`、`stage_a6_policy_comparison.md`、`stage_b_proposed_protocol.md`、完整 RPC 成本日志、状态/checkpoint/配置/代码/实验指纹；提供命令、结果、失败记录与未完成项。同步更新 `CODEX_NEXT_RUN.md` 与项目进度。完成 A.6 后停止，等待 Stage B 授权。
