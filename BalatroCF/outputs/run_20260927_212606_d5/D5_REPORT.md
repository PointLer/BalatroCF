# D5 report — money 机制定位与有限生成修订

## 状态

`OFFLINE_MECHANISM_DIAGNOSIS_COMPLETE; LIVE_REVISION_BLOCKED_BY_MISSING_D5_RULE`

本 run：`run_20260927_212606_d5`。

## 已做

1. 读取并快照根目录当前执行指令、D5 候选文件与实验方案；记录绝对路径、版本、SHA-256。
2. 复核 D4 的 12 个 money groups、36 个 base/causal action values、D4 relational audit、D4 live/reference provenance 与 D2 cached traces。
3. 对全部 36 个动作行重建 trace 级的 action-after money、终局 money、终局 state 与 value delta，写入 `diagnosis/D5_ACTION_VALUE_AUDIT.csv`。
4. 对 `rollout.py` 与 D4 runner 做源码核对，并运行分析脚本的 `py_compile`。

## 关键结果

- 共同平移：35/36 action rows。
- 相对价值差异：1/36，唯一为 `CP1-P001 / buy:{"card":1}`。
- D4 group-level best action set change：0/12。
- D4 group-level rank order change：0/12。
- Trace coverage：36/36（27 条 D4 live trace + 9 条 D2 provenance trace）。
- Trace errors：0。
- legal action set equal：12/12；control/base engine-value reuse 规则：12/12。

## 为什么没有普遍出现 trade-off

`RolloutOutcome.value` 将 `0.10 * normalized_economy` 加到清盲与 chip ratio 之后；`FrozenRandomHandPolicy` 每一步用 `money / 25` 计算 economy，并在 `SHOP` 直接执行 `next_round`。所以额外 `$1` 没有改变候选动作之后的购买/放弃路径，通常只产生统一的 `+0.004`。

## 本轮新规则是否改变了相对价值

没有执行“新规则”：根目录 `CODEX_NEXT_RUN.md` 与 `D5.md` 实际都是 D4，且 D4 明确禁止修改题目 money 值。不能把 P001 的旧 `+0.008` 事件包装成 D5 新结果。P001 的旧 trace 确实显示 `$5` 在第一次 `cash_out` 后得到 `$10`，相对 base `$8` 多出 `$2`；这说明引擎存在可利用的真实经济阈值，但当前 reference 没有系统地把它变成动作后果。

## 未做与原因

- 未执行 3 个 development parent 的 live money revision：缺少权威 D5 变换规则和 parent 清单；自行设计会超出执行授权。
- 未运行 H4：当前 D5 文件未定义单组 H4 参数。
- 未运行模型、未扩展 60 题、未修改 Joker/controller、未修改旧 12。

## 下一步最小动作

提供/落盘真正的 D5 方案文件（至少包含 3 个 parent、money transform、版本号、初始动作集合与接受/拒绝规则）。收到后只在新 run 中执行一次 3-parent revision；reference/continuation 的改动必须单独版本化，不替换冻结主 reference。
