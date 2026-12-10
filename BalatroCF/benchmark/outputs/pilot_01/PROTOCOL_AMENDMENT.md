# Protocol Amendment（2026-09-12）

在产生任何正式模型结果前，将 full-game comparison 的固定 held-out seeds 从原协议最低 15 个明确修订为 20 个/system。seed 集合固定为 `FG20260912-01` 至 `FG20260912-20`，所有 system 使用同一集合；若资源不足则记录缺失，不降级为可变 seed。CF/ordinary checkpoint 的 frozen cases、reference、指标和 inclusion rule 不变。

修订理由：提高 full-game rank correlation 与 rank-reversal 估计的精度；该修订在 protocol-freeze 阶段完成，禁止看结果后调整。
