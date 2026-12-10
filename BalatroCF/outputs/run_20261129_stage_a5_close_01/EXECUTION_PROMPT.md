# Balatro-CF Stage A.5-Close — 实际执行指令快照

来源：用户在 2026-11-29 提交的 Stage A.5-Close 完整请求。本轮继承 A.5-Live，不新增 Seed，不运行整局或 LLM，不进入 Stage A.6。

## 目标与继承

基于已完成的 A.5-Live 做最小工程收尾，冻结可供后续科学实验使用的受限评测协议。保留10个真实动作分支、4有效决策/5步且5/5后继hash一致、2个受限 QUALIFIED probes、12个 PARTIAL 候选、67项通过测试。除必要回归测试外不重复这些实验。

## P0：手牌真实动作

从已有 `ante1_SFQUJBM6KCS.jkr` 或可恢复手牌 checkpoint 开始。若只有中间 JSON，则从原始 checkpoint 重放，不把 JSON 当作可恢复存档。到达 `SELECTING_HAND` 后保存 sanitized Observation 与可恢复 checkpoint；根据真实手牌构造 play，核对索引、选牌、得分、剩余出牌次数和后继；恢复同一 checkpoint，执行 discard 或另一不同 play；保存两条分支并验证恢复/重放一致；尝试认证至少一个手牌 probe。不得把本测试解释为决策质量。

## P1：Joker 出售安全检查

检查引擎、Mod 源码和 gamestate 是否能可靠判定 Eternal。不能绕过原生合法性检查；无法确认则禁用 Joker sell 并记录限制。若安全接口可确认目标可售，验证一次出售及后续购买。Tarot/Spectral 目标动作按相同原则处理，不为此扩大预算。

## P0：成本与协议

从第一次 `health` 检查开始记录所有 RPC（读写、失败、重试、等待、恢复）。分别记录总墙钟、RPC耗时、环境动作、有效决策、checkpoint保存/恢复、Observation采集及每个合格probe认证成本；RPC耗时不称作网络延迟。

建立 `evaluation_protocol_v1.md`，明确游戏版本、Deck/Stake、已支持及已认证动作、禁用/待认证动作、Agent Observation、恢复/动作映射、有效决策/强制过渡、1/2/4步长度、终止/失败/预算截断和成本记录。不得把受限动作协议宣称为完整 Balatro 动作空间。

## 预算、停止与交付

- 本轮真实引擎累计最多20分钟，最多30次状态改变 RPC；不新增Seed、不跑整局、不调用LLM、不做Fisher/OED、IRT或预测效度。
- 保护用户存档和历史实验数据；预算到顶即停止。
- 新 run_id；输出 `stage_a5_close_report.md`、`play_discard_branch_validation.csv`、`evaluation_protocol_v1.md`、更新的 `qualified_probe_manifest.csv`、完整RPC成本日志及 `stage_a6_proposed_config.yaml`。
- 给出是否进入 Stage A.6 的建议，并提出最多2个已有 Seed、3种配置、总预算60分钟的拟议配置。
- 同步更新 `CODEX_NEXT_RUN.md` 与项目进度；完成后停止，等待用户授权，不启动 Stage A.6。
