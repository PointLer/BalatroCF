# Balatro-CF 项目进度

更新时间：2026-12-01  
当前阶段：Stage A.6 已完成；Stage B 仅有离线草案，等待用户另行授权。

## Stage A.6 — Decision Probe Acquisition and Cost Pilot

- Run：`outputs/run_20261201_stage_a6_01/`；冻结协议 `BCF-A5-EVAL-v1.0`，游戏/模组/共享运行时代码指纹一致。
- 用户手动通过 Steam 打开游戏后，复用该进程；RPC health、22 项 discovery 和 MENU 检查通过。Deck/Stake 按冻结配置为 RED / WHITE。
- 存档隔离：Profile 1 的 `profile.jkr`、`save.jkr`、`meta.jkr` 在运行前后均与用户接受的基线字节一致。Profile 2 (`Balatro_CF_TEST`) 的活动选择和 Steam Cloud 关闭由用户确认，未独立解码；本轮在 Profile 2 创建了实验存档。
- 完成六条既定轨迹：SFQC9MERQW8 的 G0/G1/G2；SFQUJBM6KCS 的 G1/G2/G0。均为规则策略、非 LLM。五局自然失败；第二 Seed 的 G2 轨迹在80次环境动作上限处截断，最高到 Ante 3，不能当作自然败局。
- 共167条状态记录（117个有效策略决策、45个强制过渡、5个终局记录），159个唯一语义状态与159个唯一 observation；4组状态有跨记录重复，共8条重复记录，没有 observation hash 对应多个语义状态哈希。
- 实际阶段覆盖：G0/G1 仅到 Ante 1 的手牌/盲注选择；G2 覆盖商店、手牌、盲注选择和结算，达到 Ante 3。G2 对状态覆盖更丰富是本批次的描述性结果，不是策略优劣或长期能力结论。
- 18个 checkpoint 保存并18/18恢复通过；6次备选分支尝试中5次真实执行并改变引擎状态，1次无预先登记且已执行动作的 checkpoint。新增4个受限动作协议下的 QUALIFIED probe；A.5既有3 QUALIFIED和12 PARTIAL保持独立。
- 成本：累计 A.6 预算539.792秒/3600秒；372次RPC、0次RPC错误、203次状态改变RPC尝试、167次环境动作尝试。`C_capture` 4.029秒/唯一有效决策状态；`C_restore` 1.059秒/通过的 checkpoint，仅指 load RPC 阻塞时间；`C_qualification` 134.948秒/新增 probe，是含前置诊断的全生命周期均值。
- 执行器在采集、恢复审计和安全回到 MENU 后，仅于离线汇总阶段因 `checkpoint_rows` 未定义退出。原始数据完整；仅修复运行范围内的汇总代码，并通过 py_compile 与离线重建，未重跑游戏。
- 结论：工程上已证明可从廉价固定 Seed 获取多阶段、可恢复、可执行的真实状态；G2 是当前更高产的中期状态来源。两个 Seed 都是旧工程 Seed，不能作为 held-out 样本；当前资源只能支持小规模 1/2/4 步工程 smoke，不支持预测效度结论。

## Stage B 状态

`outputs/run_20261201_stage_a6_01/stage_b_proposed_protocol.md` 是未授权的离线草案。后续预测效度阶段仍需独立 Seed 与 Agent-family 留出、长期效标范围检查、预算和停止规则冻结。不得自动启动新 Seed、模型推理、Stage B 或统计拟合。

## A.5 冻结基线

- 协议：`outputs/run_20261129_stage_a5_close_01/evaluation_protocol_v1.md`（`BCF-A5-EVAL-v1.0`）。
- A.5-Close 继承报告记载67项自动测试通过，并认证3个受限 QUALIFIED probe；A.5 Live 另有12个 PARTIAL 候选、1/2/4步短续跑与5/5后继重放结果。Stage A.6不覆盖或重新解释这些历史结果。
- 认证仅适用于明确列出的状态/动作范围，不代表完整 Balatro 动作空间认证。
