# Stage A 合并覆盖与成本报告

## Material Passport

- ID：`stage-a-runs-82-83-consolidation`
- 类型：真实游戏轨迹与快照的描述性合并分析
- 状态：`ANALYZED`（未重跑游戏、未调用模型）
- 数据：`run_20261124_154548_stage_a_20seed_readycheck_82` 与 `run_20261124_165400_stage_a_20seed_readycheck_83` 的原始 JSONL、快照和 manifest
- 边界：run82 与 run83 分开保留；完整自然终局与 START-only 未知尝试不混算。没有进行预测效度、显著性或 LLM 测试。

## 合并范围与完整性

- run82：15/60 条策略×seed轨迹，5 个完整 seed；15 局均自然 GAME_OVER。
- run83：6 条完整轨迹，2 个完整 seed；6 局均自然 GAME_OVER。用户要求暂停后，collector 输出了一条第 7 次启动记录（G0 / `SFQZ5JP7X9E`），但没有对应结果行。停止后 12346 无监听，Balatro 进程仍存在，实时局面无法核验；该记录只作为 START-only 未知项保留，不计作完成对局。
- 完整自然对局共 **21 局 / 7 个共享 seed**，均为 loss；总环境动作 579、runner 记录 calls 579、击败盲注事件 51。
- 有效且通过保存/恢复审计的快照 **13 个**；raw state hash 唯一 13 个，面向 Agent 的 observation hash 唯一 13 个。按 Ante：Ante 1: 8, Ante 3: 5, Ante 4: 0, Ante 5: 0, Ante 7: 0。
- readiness：208/208 通过；快照恢复：13/13 通过。

## 策略覆盖

| 策略 | 完整局数 | 自然失败 | 环境动作 | 击败盲注 | 最高到达 Ante | Ante 1有效快照 | Ante 3有效快照 |
|---|---:|---:|---:|---:|---:|---:|---:|
| G0_random_legal | 7 | 7 | 54 | 0 | 1 | 0 | 0 |
| G1_greedy_economy | 7 | 7 | 50 | 2 | 1 | 1 | 0 |
| G2_public_hand_greedy | 7 | 7 | 475 | 49 | 4 | 7 | 5 |

- G0 与 G1 的 14 局最高仅 Ante 1；它们几乎没有贡献可复用商店状态（G1仅 1 个 Ante 1 快照）。
- G2 的 7 个完整 seed 最高 Ante 分布：{2: 2, 3: 3, 4: 2}。达到 Ante 5 或更高为 **0/7**；小样本下单侧95%二项上界约 **35%**，所以“稀缺”是当前观察，不足以证明真实概率为零。
- Ante 4 到达过，但目标规则只在 Ante 1/3/5/7保存；Ante 4 有效快照 **0**。Ante 5+ 未到达，故对应快照为 0。

## 状态是否有实质差异、是否足够

- 全部 13 个有效 observation hash 互不相同；跨 seed 的 shop 内容、Joker、经济资源和历史出牌统计有变化。
- Matched run82 seed `SFQFDCNEGB2` at Ante 1: G1/G2 have different observation hashes, while money/shop keys match (9; j_merry_andy,j_reserved_parking). Visible hand-use counters differ: Flush played 0 vs 1, Pair played 1 vs 0; legal-action arrays are both 3 actions. This is a real trajectory-state difference, but only one matched same-seed policy pair is available.
- **Ante 1：有条件地足够进入小型本地测验设计。** 8 个有效状态均提供 3 个合法 shop 动作（继续或购买两件商品），来自 7 个 G2 seed 加 1 个 G1 同 seed 对照。它们足以构造小型可人工核查的选择题/规则策略 smoke，但不代表覆盖均衡或可以作泛化结论。
- **Ante 3：数量上有 5 个，但不够作为动作选择测验。** 5/5 的合法动作集合只有 `next_round` 一个动作（G2 Joker 槽位已满），没有动作选择区分度。可保留作状态/存档管线检查，不应当作有竞争选项的决策题。
- 因而不需要为进入“小规模 Ante 1 局部测验设计”等待 Ante 7；但如果测验必须覆盖 Ante 3 的策略选择，需要新的多合法动作状态条件，而不是简单再收更多相同的 Ante 3 快照。

## 获取成本

- 21 局完整轨迹的记录墙钟合计 **5114.0s（85.2分钟）**；逐动作执行 RPC 延迟合计 **4622.3s，占逐局墙钟 90.4%**。G2 占这些逐局墙钟约 78.0%。代理决策/就绪检查延迟合计 45.9s；剩余 445.7s 是启动、状态推进及未单独计时的开销，不应当全部解释成游戏动画等待。
- 13 个有效唯一状态中，Ante 1 的获取时间（从该局开始到状态快照）平均 **72.9s**、4.5 个先行动作；Ante 3 平均 **430.0s**、50.4 个先行动作。这里是到达该状态的累计时间，不是从 Ante 1 到 Ante 3 的增量；逐状态值在成本 CSV 中。每份状态的保存/恢复审计耗时另列；保存命令本身没有单独计时。
- readiness gate：208 次检查，累计显式等待 250.5s；快照 restore 审计计时合计 43.1s（均嵌套在逐局墙钟中，不能重复相加）。保存命令本身未被单独计时。
- 主要成本是 **实时环境/RPC往返**：按 trace 计时占墙钟约 90%；其次是 readiness 稳定采样与未归因开销。快照恢复并非主瓶颈；每个有效状态的 steps-to-state、elapsed-to-state、动作 RPC 延迟和 restore 时间逐条列在 `stage_a_cost_breakdown.csv`。
- runner 的 `calls`/trace 行只计记录到的动作/状态调用，不包含 `play_ready` 多次轮询、`gamestate`、存档写入/加载等全部 RPC。readiness 与 restore 开销分别单列；因此这里的 RPC 不是网络层每个 HTTP 请求的总计数。

## 当前判断

1. G0/G1 不适合中后期状态收集；以后若目标是覆盖 Ante 5+，只保留 G2 是合理的，避免重复跑低产策略。
2. 当前没有 Ante 5+ 的有效状态。若中后期覆盖仍是必要目标，可在另行确认后最多追加 5 个新 G2 seed，先估计每 seed 的状态产出与成本，不再运行 G0/G1。
3. 与此同时，可以用已验证的 8 个 Ante 1、三动作状态启动小规模局部测验设计；不要把 5 个 Ante 3 单合法动作状态当作有效决策题，也不要做大规模模型/预测效度实验。
4. run83 保持暂停，不自动注册或启动新 batch。Stage B、Fisher/OED、IRT、LLM 和完整预测效度分析均未开始。

## 原始证据完整性

- run82 完整轨迹、事件、readiness 与快照保存在 `run_20261124_154548_stage_a_20seed_readycheck_82` 下；该目录未改写原始内容。
- run83 六条已完成轨迹、三份快照、事件、readiness 和 `raw/pause_record.json` 保存在 `run_20261124_165400_stage_a_20seed_readycheck_83` 下；`raw/pause_record.json` 记录 START-only 项及 RPC 不可用，原始文件未覆盖。
- `stage_a_state_coverage.csv` 是每条完整轨迹一行，外加一条明确标记的 START-only 未知项；`stage_a_cost_breakdown.csv` 分别提供轨迹级、快照级和批次级成本记录。
