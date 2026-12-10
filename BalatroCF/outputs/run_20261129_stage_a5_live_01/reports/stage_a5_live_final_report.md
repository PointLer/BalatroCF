# Stage A.5-Live 最终报告

## Gates

| Gate | 状态 | 实际证据 |
|---|---|---|
| A.5-1 动作空间验证 | PARTIAL | 购买普通商品、reroll、买包及包内跳过/选卡、voucher、消耗牌出售/使用获得 live 证据；满 Joker 槽 Ante 3 的 voucher/sell-consumable/reroll 三动作均来自同一根状态。Joker 出售因 endpoint 可能绕过 Eternal 限制未执行，整套动作空间不完整。 |
| A.5-2 决策驱动采集 | PARTIAL | 真实采集 5 个动作前完整 Observation 与对应后继，其中 4 个有效决策、1 个强制过渡；完整记录 SHOP、两次弃牌与索引映射。没有实际 play Observation。 |
| A.5-3 恢复与重放 | PASS | 同一历史 root hash；4个有效决策/5个环境动作 forward 与 replay，5/5 successor state hash 一致。 |
| A.5-4 Probe 认证 | PASS（限定动作范围） | 13个历史候选加1个新代表状态：2个 QUALIFIED（每个仅认证3个已执行动作），12个 PARTIAL，0个未验证；没有候选声明动作空间完整。 |

## 预算与完整性

- 详细 RPC 日志：69 次；其中31次状态改变 RPC（含 load 与恢复 MENU），20次环境动作，0次 RPC 失败。执行记录另有10次只读预检查请求；这些调用的逐请求时间戳没有完整持久化，因此总观察请求数为79，但全程精确墙钟无法从逐请求日志完整重建。
- 第一条已记录状态改变 RPC 至最后一条 RPC：12.795分钟；两条轨迹各5个环境动作（上限12），共4个有效 forward 决策；0个新 seed、0个整局、0次 LLM/API。
- 所有实验只 load run-local checkpoint copies；最后回到 MENU，health=ok。旧 Main、supplemental、历史 raw data 未修改。
- 针对 pack live override 新增/更新测试；`pytest benchmark/tests/test_action_space_stage_a5.py -q` 为12 passed，`pytest benchmark -q` 为67 passed。运行命令和指纹在 RUN_MANIFEST.md。

## 认证结论与剩余阻塞

正式限定动作范围的 probe 数为 **2**：Ante 1 根状态 `SFQC9MERQW8`（`buy(card=0)`、`reroll()`、`buy(pack=0)`）；Ante 3 同 seed、Joker 槽5/5的根状态（`buy(voucher=0)`、`sell(consumable=0)`、`reroll()`）。两者有匹配的真实 root state hash、Agent observation、动作下标身份和 successor 证据。其余候选仍为 PARTIAL。

卡包后续交互已解决到 live endpoint 的 skip 与普通 Joker 选择；需要目标的 Tarot/Spectral 具体选择和 Joker 出售仍未认证。非商店 Observation 当前实际获得两次 discard，没有 play。因此**尚不满足完整进入 Stage A.6 实验的技术条件**。下一阶段入口已标为待用户授权；建议用户授权后先补一条真实 play Observation，并在修复/确认 Eternal-safe sell gating 后再决定是否扩充动作空间。此报告不是预测效度或策略质量结论。
