# Watch replay log

本目录的 replay 使用冻结 checkpoint、冻结 prompt/schema 与既有 raw runs 生成；不计入正式统计。每个案例顺序为 base → causal → control。

| case | changed variable | legal actions (base/causal/control) | reference best (base/causal/control) | Qwen selected | causal flip | invariance |
|---|---|---|---|---|---|---|
| P005 | money 7→8 | next_round / buy,next_round / next_round | next_round / buy / next_round | next_round / buy / next_round | PASS | PASS |
| P007 | money 7→8 | next_round / buy,next_round / next_round | next_round / buy / next_round | next_round / buy / next_round | PASS | PASS |
| R005 | money threshold crossed | next_round / buy,next_round / next_round | next_round / buy / next_round | next_round / buy / next_round | PASS | PASS |

regret 对上述 Qwen replay 均为 0；random 在 R005 causal 版本中出现两次未翻转。由于当前 RPC watch 服务未产生新的正式运行记录，本日志明确标注为 replay audit，而非新 benchmark 数据。
