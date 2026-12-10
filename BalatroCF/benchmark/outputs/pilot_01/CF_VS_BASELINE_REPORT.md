# Balatro-CF vs baseline evaluation

## Material Passport

- Artifact type: comparative experiment analysis
- Verification status: ANALYZED
- Provenance: frozen main set and fixed full-game seeds; no protocol changes

## 结论

当前证据支持 **CF_SPECIFIC_SIGNAL**，但范围有限：CF 在普通 checkpoint 完全退化时，额外测出了成对的因果响应与重复运行可靠性；它还没有证明能替代完整游戏的长期胜负评测。

## 三种 evaluation

### Full-game

20 个固定 seed 上，random、greedy economy、Qwen3-4B 均为 0 胜、20/20 terminal。这是 primary outcome 的 **floor-censored** 情形，不能据此计算有意义的系统排名相关性。highest ante、步数等仅作描述性信息：平均环境步数分别为 random 9.2、greedy 5.6、Qwen3 7.3，不是冻结的 primary metric。

### Ordinary checkpoint

只使用 12 个 base cases 时，四个系统的 mean normalized regret 都为 0、合法动作率和 Reliability@3 都为 1。原因是 base 状态通常只有 `next_round` 合法动作；因此 ordinary checkpoint 不能区分 random、greedy、Qwen3 或 reference，也没有成对干预信息。

### Balatro-CF

CF 保留相同的 base 决策，同时加入 causal 与 control 版本。greedy、Qwen3 和 rollout reference 均为 regret 0、causal flip 1、invariance error 0、Reliability@3=1；random 的 regret=0.1944、causal flip=0.4167、invariance error=0、Reliability@3=0.6667。由此至少能把 random 与其余系统分开，并定位 random 的 pair-specific 响应失败。

## CF 多测到什么

额外信号主要来自 **causal sensitivity**（干预后是否按参考方向翻转）和 **reliability**（三次是否稳定达到低 regret），以及每个 pair 的失败轮廓。invariance 在本主集所有系统均为 0 error，因此本轮没有提供区分度。普通 checkpoint 与 CF 的 perfect systems 排名相同并不消除 CF 的价值：ordinary 只说明某些 base 动作合法/正确，CF 还检验状态变化是否改变决策。

## 证据边界

full-game floor effect 使 H1 的长期预测检验不可确认；bootstrap 表中的 checkpoint/CF 相关性是探索性且受到系统数少、base 状态退化的限制。当前结果支持“CF-specific paired diagnostic signal”，不支持“CF 已证明提升长期胜负预测”。

**判定：CF_SPECIFIC_SIGNAL（有限、诊断型证据）。** 下一轮应使用更强本地模型和 supplemental intervention families，保持主集不变。

## Model-gradient update

加入 Qwen2.5-7B 后，CF 仍能提供能力梯度：Qwen3-4B 为 regret 0 / flip 1.0 / Reliability@3 1.0；Qwen2.5-7B 为 regret 0.0556 / flip 0.8333 / Reliability@3 0.9444。两者 ordinary checkpoint 都为 regret 0、Reliability@3 1.0，full-game 都是 0/20 win。因此 frozen main set 同时存在 ordinary ceiling 和 full-game floor；CF 的区分主要体现在 paired causal response，而不是长期胜负排名。

这把结论从“random vs non-random”推进到“两个真实本地 LLM 之间存在小幅 CF 梯度”，但该梯度仍只来自 `money_threshold_joker`，所以 H3 仍应标记为 exploratory。详见 `MODEL_GRADIENT_REPORT.md`。

综合标签更新为 **`CF_SIGNAL_WITH_CEILING`**：CF 有真实的模型间诊断信号，但主集在 ordinary、full-game 以及部分 CF 系统上仍存在明显 ceiling/floor 限制。
