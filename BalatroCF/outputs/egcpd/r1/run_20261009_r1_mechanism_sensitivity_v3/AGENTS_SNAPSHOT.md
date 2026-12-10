# Balatro-CF 工作区规则

- `EXPERIMENT_PLAN.md` 是当前唯一科学方案；`CODEX_NEXT_RUN.md` 是当前唯一执行指令。
- 旧方案与旧 Prompt 只能放在 `notes/archive/protocols/`、`notes/archive/prompts/`，不得覆盖历史运行证据。
- 每次实验必须新建 `outputs/<run_id>/`，保存实际执行 Prompt、运行清单、环境/代码指纹和原始结果；禁止覆盖旧 run。
- Main frozen、supplemental、reference 和已有 raw logs 默认只读。任何协议、评分、阈值或 prompt 变更必须先写 amendment。
- 运行前记录命令、工作目录、预算和停止条件；模型/API 凭据只从受保护环境读取，不写入日志、报告或 Git。
- fixture/synthetic 只能验证代码路径，不能写成真实实验结果。未知字段写 `unknown`，不从文件名或截图推断。
- 报告区分计划、已执行、部分完成和阻塞；C-PRED/C-INC 未正式验证时必须明确标记。
- 不自动 push/merge，不操作无关进程，不删除历史文件。
