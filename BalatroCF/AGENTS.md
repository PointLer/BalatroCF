# Balatro-CF 工作区规则

- `EXPERIMENT_PLAN.md` 是当前唯一科学方案；`CODEX_NEXT_RUN.md` 是当前唯一执行指令。
- 旧方案与旧 Prompt 只能归档放在 `notes/archive/protocols/`、`notes/archive/prompts/`，不得覆盖历史运行证据。
- 每次实验必须新建 `outputs/<run_id>/`，保存实际执行 Prompt、运行清单、环境/代码指纹和原始结果；禁止覆盖旧 run。
- Main frozen、supplemental、reference、冻结协议（如 `BCF-A5-EVAL-v1.0`、`configs/egcpd/protocol_lock.json`）和已有 raw logs 默认只读。任何协议、评分、阈值或 prompt 变更必须先写 amendment。
- 运行前记录命令、工作目录、预算和停止条件；模型/API 凭据只从受保护环境读取，不写入日志、报告或 Git。
- fixture/synthetic 只能验证代码路径，不能写成真实实验结果。未知字段写 `unknown`，不从文件名或截图推断。
- 模拟器机制实验（如 R0/R1、B0-R）是科学证据，但**不是**真实 LLM 实证；不得将小型规则策略结论包装成通用 LLM 能力或泛化结论。
- 评测器、训练/预测器、继续规则与独立真值评分器（oracle/scorer）必须严格隔离；记录完整条件与累计继续概率，不得泄露未观察后缀或测试标签。
- 数据、任务与策略家族 split 必须版本化冻结（测试集解封前写盘留痕），且在投稿/交付前按会议政策如实记录 AI 辅助使用情况。
- 报告严格区分计划、已执行、部分完成和阻塞，并分别统计记录数、唯一决策状态、独立根与独立任务/策略家族；保留历史 `C-DISC/C-CERT/C-PRED/C-INC` 状态与新 `H1–H4`/`G1–G5` 科学 Gate 独立区分，未验证项必须明确标记。
- 不自动 push/merge，不操作无关进程，不删除历史文件，不擅自修改仓库可见性。
