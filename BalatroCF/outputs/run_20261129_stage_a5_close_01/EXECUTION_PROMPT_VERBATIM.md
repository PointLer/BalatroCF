# Balatro-CF Stage A.5-Close

## 1. 任务目标

基于已完成的 Stage A.5-Live，执行最小化工程收尾，尽快建立可用于后续科学实验的冻结评测协议。

不追求完整认证 Balatro 的所有动作，不重复已有67项测试所覆盖的全部实验，不新增随机 Seed。

## 2. 继承现有结果

读取本轮 Stage A.5-Live 四份报告及实验 manifest，保留：

- 10个成功的真实引擎动作分支；
- 4步有效决策短续跑与5/5后继状态一致性；
- 2个限定动作范围的 QUALIFIED probe；
- 12个 PARTIAL 候选；
- 67项通过的自动化测试。

除必要回归测试外，不重复已验证动作。

## 3. P0：真实出牌决策验证

复用 `ante1_SFQUJBM6KCS.jkr` 或已有可恢复手牌 checkpoint。

如果仅保存了中间状态 JSON 而不是完整可恢复存档，应从原始 checkpoint 重放到目标手牌状态，不得将 JSON 直接视为可恢复存档。

到达 SELECTING_HAND 后：

1. 保存完整 Agent-visible Observation 和可恢复 checkpoint。
2. 根据当前实际手牌主动构造一个合法 play 动作。
3. 验证卡牌索引、实际选牌、得分、剩余出牌次数及后继状态。
4. 恢复相同手牌 checkpoint，执行合法 discard 或另一具有实际语义差异的 play 动作。
5. 保存两条独立分支及执行证据。
6. 验证恢复和重放的一致性。
7. 尝试认证至少一个手牌阶段 probe。

本实验不要求规则 Agent 自然选择 play，可以使用明确指定的合法测试动作。目的仅是验证接口和采集机制，而非证明决策质量。

## 4. P1：Eternal-safe Joker 出售

检查当前引擎、Mod 源码及状态表达是否能够可靠判断 Joker 的可出售性。

不得绕过游戏原生合法性检查，不得在无法判断 Eternal 属性时执行出售。

若可通过现有安全接口确认目标可出售，则验证一次出售及后续购买分支。

若不能可靠解决，暂时禁用 Joker 出售，并将其记录为冻结协议的明确限制，不擅自修改游戏本体或 Mod。

特殊 Tarot/Spectral 目标动作采用相同原则：不能确认则暂时排除，不为这些动作扩大本轮实验预算。

## 5. P0：完整成本记录

从第一次 health 检查开始记录全部 RPC，包括只读请求、状态改变请求、失败、重试、等待及恢复。

分别统计：

- 总墙钟时间；
- RPC 耗时；
- 环境动作数；
- 有效决策次数；
- checkpoint 保存与恢复成本；
- Observation 采集成本；
- 单个合格 probe 的认证成本。

不得将 RPC 耗时直接解释为网络延迟。

## 6. 冻结第一版评测协议

建立 `evaluation_protocol_v1.md`，明确：

- 游戏版本、Deck、Stake；
- 已支持和已认证的动作范围；
- 禁用及待认证动作；
- Agent-visible Observation；
- 状态恢复和动作映射规则；
- 有效决策与强制过渡的定义；
- 1/2/4步测试长度；
- 终止、失败和预算截断规则；
- 成本记录方式。

未确认的动作不能作为正式合法动作，受限协议不能被宣称为完整 Balatro 动作空间。

## 7. 执行预算

- 累计真实引擎测试最多20分钟；
- 最多30次状态改变 RPC 尝试；
- 不新增 Seed；
- 不启动完整对局；
- 不调用 LLM；
- 不开展 Fisher/OED、IRT 或预测效度分析；
- 保护当前用户存档及历史实验数据。

达到预算立即停止，保留已获得的证据。

## 8. 验收与交付

输出：

- `stage_a5_close_report.md`
- `play_discard_branch_validation.csv`
- `evaluation_protocol_v1.md`
- 更新后的 `qualified_probe_manifest.csv`
- 完整 RPC 成本日志
- `stage_a6_proposed_config.yaml`

更新四个 Gate：

- A.5-1：动作空间验证
- A.5-2：决策驱动采集
- A.5-3：状态恢复与重放
- A.5-4：局部测验认证

每个 Gate 分别标记 PASS、PARTIAL、FAIL、BLOCKED 或 NOT_TESTED，并给出实际证据。

最终使用中文回答：

1. RPC 是否恢复正常？
2. 哪些新增动作获得了真实引擎验证？
3. 卡包后续交互问题是否解决？
4. Ante 3 的多动作决策是否得到真实验证？
5. 是否成功采集完整的出牌/弃牌 Observation？
6. 1、2、4步短续跑机制是否可用？
7. 当前正式认证的 probe 有多少个？
8. 实际消耗了多少时间、RPC和环境动作？
9. 还存在哪些技术阻塞？
10. 是否具备进入 Stage A.6 的条件？

同步更新项目进度和 CODEX_NEXT_RUN.md，将下一阶段标记为待用户授权。

完成 Stage A.5-Close 后停止，不自动启动 Stage A.6。
