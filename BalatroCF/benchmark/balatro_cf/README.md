# Balatro-CF 实验入口

这里放的是可运行的研究骨架，不是已经完成的 Balatro 模型实验。仓库自带 3 组人工构造状态，每组含 base、causal、control 三个版本；它们只用于检查代码和指标。正式论文要求的 100 个真实检查点仍需通过正版游戏采集。

## 当前能跑什么

在 `llm_agent_eval_study/benchmark` 下执行：

```powershell
python -m pip install -e .
python -m pytest -q
balatro-cf validate-dataset
balatro-cf smoke --output-dir outputs/balatro_cf_smoke
```

最后一条命令运行 random、greedy economy 和 rollout reference 三个离线基线，随后写出 JSONL 轨迹、Markdown 报告、JSON 汇总与 CSV。报告会把结果标为离线管线测试，不能把这些数字当作模型成绩。

主要代码位于 `src/balatro_cf`：

- `schemas.py` 定义 case、action 和 run record；
- `rpc.py` 对接 BalatroBot JSON-RPC；
- `interventions.py` 检查单变量干预与表示层控制；
- `rollout.py` 实现两场 Blind 的 rollout reference 和置信区间门槛；
- `agents.py` 提供随机、规则、参考、OpenAI Responses 和本地 Chat Completions 适配器；
- `scoring.py` 计算 regret、causal flip、invariance error、Reliability@3；
- `predictive_validity.py` 将决策评测与完整对局结果按 agent 和 seed 配对。

## 接入正版 Balatro

项目不会安装或分发游戏。先按 [BalatroBot 安装文档](https://coder.github.io/balatrobot/latest/installation/)配置 Lovely、Steamodded 和 BalatroBot，然后启动本地服务：

```powershell
uvx balatrobot serve --headless --fast --balatro-path "D:\path\to\Balatro.exe"
```

另开一个终端检查连接：

```powershell
balatro-cf rpc-health
```

BalatroBot 官方 API 使用本地 JSON-RPC，并公开 `gamestate`、`save`、`load`、`buy`、`sell`、`set` 等方法；本项目的 RPC 客户端按这套接口实现。[API 文档](https://coder.github.io/balatrobot/latest/api/)

在商店阶段，先写一份合法动作列表，可直接复制 `legal_actions.example.json`。随后采集状态和存档：

```powershell
balatro-cf capture `
  --case-id P010-base `
  --pair-id P010-money-threshold `
  --seed YOUR_SEED `
  --ante 3 `
  --round 7 `
  --checkpoint checkpoints/P010-base.jkr `
  --legal-actions balatro_cf/legal_actions.example.json `
  --split dev `
  --output data/P010-base.json
```

第一次采集前跑保存/恢复检查。20 个检查点都应通过；只要有一次不一致，就暂停正式采集并检查版本或规范化规则。

```powershell
balatro-cf fidelity-check --checkpoint checkpoints/fidelity-01.jkr
```

## 模型运行

OpenAI 模型通过 Responses API 的 strict JSON Schema 输出动作，API key 只从环境变量读取。代码不会把 key 写进日志。

```powershell
$env:OPENAI_API_KEY="your-key"
balatro-cf run `
  --cases data/frozen_cases.json `
  --agent openai-responses `
  --model gpt-5 `
  --repeats 3 `
  --output outputs/gpt-5.jsonl
```

本地 Qwen 可通过 vLLM、Ollama 或 LM Studio 提供的 Chat Completions 兼容端点接入：

```powershell
balatro-cf run `
  --cases data/frozen_cases.json `
  --agent openai-chat `
  --model Qwen3-8B-Instruct `
  --base-url http://127.0.0.1:8000/v1 `
  --repeats 3 `
  --output outputs/qwen3-8b.jsonl
```

OpenAI 官方当前建议新文本生成使用 Responses API，并支持 JSON Schema structured output；适配器据此发送 `POST /responses`，同时保留 Chat Completions 适配器给本地服务。[OpenAI Responses API](https://developers.openai.com/api/reference/cli/resources/responses/methods/create)

## 文件不要混用

`src/balatro_cf/data/sample_cases.json` 是人工夹具。真实数据另存到 `data/`，并在冻结后改为只读；存档 `.jkr` 不放进公开仓库。完整字段、统计规则、人工标注和两人分工见 [PROTOCOL.md](PROTOCOL.md) 与 [ANNOTATION_GUIDE.md](ANNOTATION_GUIDE.md)。
