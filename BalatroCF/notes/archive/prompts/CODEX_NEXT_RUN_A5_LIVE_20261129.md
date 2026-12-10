# CODEX_NEXT_RUN — Stage A.5-Live

**状态：本轮执行中。** 唯一执行指令快照：`outputs/run_20261129_stage_a5_live_01/EXECUTION_PROMPT.md`，来源为用户本轮直接授权。`EXPERIMENT_PLAN.md`（EGCPD-1.1）仍是总体科学方案；本轮只做工程验证，不改研究目标、评分或历史协议。

## 继承起点

- 离线 Stage A.5：`outputs/run_20261129_stage_a5_action_space_v1/`。13 个既有 checkpoint 已审计，65 项测试通过，39/39 离线规则策略选择合法；新增动作尚无本轮 live 认证，正式合格 probe 为 0。
- 决策状态审计：`outputs/run_20261124_decision_state_audit_offline/decision_state_audit.md`。现有 8 个 Ante 1、5 个 Ante 3 SHOP 候选；Ante 3 的旧枚举只留下 `next_round`；81 个出牌/弃牌轨迹行缺完整 Observation。
- 仅用这些既有 checkpoint 做隔离分支。本轮不新增 seed、不运行完整对局、不调用 LLM，不启动 Stage A.6。

## 执行顺序和上限

1. 核实 Balatro/RPC health、live `rpc.discover` 方法/API 版本、真实 gamestate、版本兼容及安全状态；RPC 失败须结合进程、路径与 Mod 日志定位，不以“端口无监听”单独判断 Mod 缺失，不反复重启。
2. 核查当前 Mod 实现和发现到的方法/参数。用隔离历史 checkpoint 验证 P0：普通商品购买、reroll、`buy(pack=i)`、买包后的真实交互、Joker 出售及出售后购买；资源允许再测 voucher、消耗牌卖/用和非法动作。每一分支先恢复原 checkpoint，检查 state hash、Observation、身份/索引和资源，再执行并核验真实 successor。不得臆造 RPC 方法/别名，或把一个状态的证据推广到其他状态。
3. 从已有 Ante 1/3 root 采集少量 SHOP、出牌、弃牌、强制过渡及接口支持时的卡包决策。保存完整 Agent-visible Observation、结构动作、实际选择和后继状态；代表状态才保存完整 checkpoint。检查无未来信息泄漏、映射与 DECISION/FORCED_TRANSITION 分类正确。
4. 从一个代表 checkpoint 用现有规则 Agent 连续完成最多 4 次有效决策，保存第 1/2/4 步；从同 root 恢复并重放相同动作串，比较语义状态、动作映射与后继。记录环境动作、RPC 和耗时，不评价策略优劣。
5. 对 13 个历史候选及本轮代表状态标记 `QUALIFIED` / `PARTIAL` / `UNVERIFIED` / `REJECTED`。仅在同一 root 上至少两个不同语义动作真实执行、可恢复、Observation 无泄漏且前后继完整时，才在明确动作范围内 QUALIFIED。

硬预算：live 引擎最多 30 分钟；最多 60 次状态改变 RPC（load/动作/重试/重放均计）；最多 2 条局部轨迹，每条至多 12 次环境动作；RPC 超时/重试有界。预算先到即安全停止。

## 交付和停止

在 `outputs/run_20261129_stage_a5_live_01/` 写独立的 runtime、action-validation、capture、short-rollout、qualified-probe、cost、final 报告及原始证据，记录命令、源码/环境指纹、测试、RPC 和动作成本。A.5-1 至 A.5-4 各自给出状态和依据。

本阶段完成后更新本文件为“Stage A.6 — 待用户授权”，然后停止。不得自行开始 A.6、seed 扩展、整局实验或预测效度分析。
