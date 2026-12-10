整理说明（2026-09-22）：本文件为唯一当前科学方案入口，正文按 D2.0 原文保留。历史原件位于 notes/archive/protocols/；配套执行入口为 CODEX_NEXT_RUN.md。旧路径仅用于追溯，不是额外当前入口。新 run 采用 outputs/<run_id>/，历史 outputs/c_pilot_01/ 不搬动。

# Balatro-CF｜C-Pilot-01 v2-D2 实验方案

**主题：reference_v2 可用性收口 + Qwen / DeepSeek / greedy 同 seed 开发对照**  
**版本：D2.0 · 2026-09-19 · 主站 MAIN**  
**配套执行文件：`Balatro_CF_D2_Codex_Execution_Prompt.md`**

> 保持 C 主线：从可恢复环境生成并选择紧凑决策题，验证对未参与构建的系统的预测能力，再检验 CF 相对普通题的增量。D2 是进入该验证前的小规模开发对照，不是完成跨模型泛化，也不是改做游戏排行榜。
>
> 本轮产物是“两张真实成绩表 + 一套可追溯 reference”：同一题组上的局部质量、同一组开发 seed 上的整局战绩。第二 family 不阻塞本轮。

---

## 0. 来源与当前状态

### 0.1 证据边界

- **[P1]** `Balatro_CF_C_Pilot01_Experimental_Plan_v2.md`：研究对象、主效标、reference、模型留出、90/180-call 正式比较、成本和冻结要求。
- **[P2]** `Balatro_CF_MAIN_Controller_Calibration_LLM_Pilot_v1_3.md`：D1 控制器校准、模型接入和 reference 版本迁移。
- **[S1]** 用户本次 D1 执行摘要截图：下表的直接依据。尚未独立审计其完整原始日志，Codex 启动时须核对。
- **[D1–D6]** 文末官方软件资料：仅说明接口，不证明用户账户可用、价格已锁定或实验已执行。

以下样本量、阶段顺序、reference 补算时限和请求上限是 **D2 新建议**，不是已经完成的结果；启动前写入 `AMENDMENT_D2.md`。不能从“任务用时”推定 reference 已实际运行了预算上限；分别核对实际耗时与 cap。

### 0.2 继承的进展，不重新从 RPC 开始

| 对象 | 用户报告的 D1 结果 | D2 起始处理 |
|---|---|---|
| 运行与 checkpoint | 已有 RPC 和 shop fidelity 20/20 证据 | 核对指纹，最小 live/replay；无相关变更不重跑20/20 |
| 非商店控制器 | `public_hand_heuristic_v2.0`；N1/N2通过；已在LLM试跑前冻结 | 锁定最终代码与配置，不继续优化策略 |
| 规则校准 | greedy 在3个校准seed最高Ante 4/2/3，击败盲注11/5/7 | 开发校准结果，不作为同seed模型对照 |
| 本地模型 | `qwen2.5:7b`，Q4_K_M，Ollama；局部9次合法；整局2局、17次商店请求 | 保留实际模型digest、模板和采样配置；不是Codex在玩 |
| Qwen整局 | 红色牌组、白注；最高Ante 1/3，击败盲注2/8；均自然loss | 两局真实可用开发记录，但不足以给能力排名 |
| 新reference | 仅报告一个case的point values，CI不可用 | 先区分“状态/题组/动作行”，核实覆盖与随机性，不先判废 |
| 历史数据 | 旧Main/supplemental/reference哈希未变 | 持续只读保护 |
| 新增入口 | 用户表示已有DeepSeek API；截图包含裸凭据 | 先撤销换新、核实provider与预算；不读取或使用截图密钥 |

**D1 的一个执行缺口：** P2 原计划在同一批 `Z_trial` 上跑 greedy 与 Qwen，但 S1 仅展示 greedy 校准局与两个 Qwen trial 局。先核实是否另有配对记录；没有则标 `D1_MATCHED_BASELINE_MISSING`。不能用不同 seed 的两组均值推断模型优劣，也不补造历史配对。

---

## 1. 本轮回答三个具体问题

1. **R-READY：** 在最终冻结的非商店控制器下，三个开发题组能否得到完整、含义明确、可执行追溯的 reference？
2. **MODEL-READY：** DeepSeek 能否通过项目自己的 adapter 作答并执行，和 Qwen 共享同一任务接口，而不是仅切换代码助手的模型？
3. **PAIRED-DEV：** 在相同的三枚开发 seed 上，greedy、Qwen、DeepSeek 分别打到哪里，模型是否实际参与商店决策？

测量对象仍为：

```text
商店决策：greedy / Qwen / DeepSeek
                    +
共享非商店控制器：public_hand_heuristic_v2.0 的最终冻结实现
                    +
相同观察、动作、记忆与错误处理规则
                    ↓
真实完整游戏：defeated_blinds（主效标）、Ante/胜负/商店次数（补充）
```

两个 LLM 加一个规则策略，不是三个独立基础模型组。DeepSeek 思考/非思考模式、不同路由别名也不自动增加独立模型组。D2 不拟合跨模型预测器，不发布 C-PRED/C-INC 成立的结论。[P1]

---

## 2. DeepSeek 接入：安全、身份与用途分离

### 2.1 先更换截图中的凭据

截图中的两条凭据应视作已暴露：由账户持有人撤销并生成新 key，检查使用记录。Codex 不抄录、不试用、不散列截图中的密钥；不要把含凭据的截图加入 Git 或报告附件。

新 key 只通过使用者本机的环境变量或受保护的本地 secret 文件提供。只记录“已配置/未配置”和人工确认的轮换状态，不记录 key 值。日志过滤 Authorization、Cookie、查询串/配置中的凭据；错误信息与配置快照也需要脱敏。

用户应确认自己被允许使用该账户和预算。截图中另一条标为“元宝”的凭据不能据此推定 provider、URL、模型或授权范围，本轮不接入、不向 DeepSeek 试投。

### 2.2 推荐路径：实验 adapter 直接访问已核实的服务

```text
Codex / Luna：编写代码、启动实验、收集证据
                        （不是被测模型）

Balatro-CF 的受测模型 adapter：
  ├─ Ollama → qwen2.5:7b
  └─ 已核实的DeepSeek API → 一个冻结model/mode
```

CC Switch 官方项目用于管理代码工具的provider配置，也有本地代理能力。[D5,D6] 可以在开发端使用，但不是 Balatro-CF 自动接入 DeepSeek 的必要条件。

**本轮优先不改 Codex/Luna 的既有全局配置，使用项目独立 `DEEPSEEK_*` 配置。** 若使用已授权 CC Switch 代理，则额外冻结实际上游、模型映射、模式、参数转写和代理版本，禁止自动故障转移、静默换模型或注入与其他模型不同的任务说明。不能把界面显示名当作上游身份的充分证明。

先确认 key 对应官方服务还是第三方。只有用户明确确认官方 DeepSeek key，才把它发送到官方 URL；绝不将未知 provider 的 key 向多个域名试探。

### 2.3 官方接口的本轮建议（执行前重新核实）

2026-09-19 读取的官方定价页列出 `deepseek-flash`、`deepseek-v4-pro`；前者映射到 DeepSeek-V4.1-Flash，后者映射到 DeepSeek-V4-Pro-0813；别名不是可永久固定的权重版本。[D1]

建议先只运行 **`deepseek-flash` 非思考模式**，不并行加入 Pro 或思考模式。原因是先完成一个受控、低成本的第二模型入口；不预设其成绩比 Qwen 好。

实际账户需通过官方 `GET /models` 核对可用ID。[D2] 无该ID时不要悄悄回退别名或升级更贵模型；在真实题调用前更新配置草案并确认。

官方 Chat Completions 支持 `thinking.type=disabled`、`max_tokens`、`response_format`；默认思考模式不能靠省略参数推定关闭。[D3] 参考形态：

```yaml
# 配置建议，未解析/未授权字段不是可运行默认值
provider: deepseek_official              # 仅在来源核实后成立
base_url: https://api.deepseek.com
api_key_env: DEEPSEEK_API_KEY             # 仅变量名，无真实key
requested_model: deepseek-flash
thinking: {type: disabled}
max_tokens: 1024
temperature: 0
response_format: {type: json_object}      # 见下一段的双方一致性要求
concurrency: 1
paid_budget_usd: 0                       # 用户明确授权后才改为正值
budget_approved_by_user: false
```

JSON模式需提示中包含JSON要求及格式示例，且仍要校验任务schema、合法动作、空输出和截断，JSON有效不等于动作合法。[D4]

观察、动作描述、语言、stateless规则与输出schema沿用 D1 已核实的共同模板。若为启用JSON模式需要修改共同模板，两个 LLM 都采用新模板并记录 `prompt_hash`；旧 Qwen 请求只能在完全匹配时复用。API特定chat template、实际参数支持差异单列，不能假称请求字节完全一致。

记录 provider、endpoint、requested/returned model、服务端fingerprint（存在时）、时间、请求ID、模式、prompt/adapter哈希。无法固定权重时记录 `version_pin_level=alias_plus_observed_metadata`，不假称完全可复现。每轮alias变化须分批记录。

### 2.4 费用与请求上限

**建议用户授权 D2 实验推理总上限 5 USD；该数是建议，不是已获授权。** 既有更小上限优先；未明确授权则付费上限为0，API推理暂不执行，reference/Qwen/greedy可继续。

默认两模型各至多200个新推理请求，含连通性生成试探、局部题、整局、失败与重试；不会把200当作必须用完的配额。每模型满计划大致是27个局部请求＋最多150个整局商店请求，其他额度供至多2个非研究接口试探及有限重试。

执行前保存该provider的有效价格来源/币种/时间，按未命中缓存的保守单价预留下一请求最大费用。服务端有峰谷价时取保守价；actual账按实际usage和有效价格核算。未知价格时不能宣称可执行现金硬上限，停止付费部分。超时但服务端可能已计费的请求暂保留费用预留，不当成免费失败。

SDK隐式重试关闭或完整计账；临时429/5xx/连接错误同payload最多追加一次，401/403/余额或权限问题立即停该provider。模型内容错误不作为基础设施错误免费重抽。不开自动充值。

---

## 3. 冻结最终控制器，不重复调参

确认实际冻结版本是否就是报告中的最终 `public_hand_heuristic_v2.0`，包括 consumable 槽位和重复事件计数修复。记录源码commit/未提交patch、控制器配置、非商店phase归属、公开信息边界和随机性。

旧 trial 与 calibration 若运行在不同修复版本，分组保存。不能因为显示名相同就认为代码相同。

D2 不根据 Qwen/DeepSeek 成绩继续优化控制器。可以修复不改变策略决策的日志问题；若发现影响选择、合法性、事件计数的明确错误，则停止受影响批次、提交新版本修订与重验范围，不仅重跑表现差的一方。

例如，某盲注得分为0不能只凭名称直接认定是模型错误；可从公开约束与动作轨迹指出控制器支持缺口，但不能边比较边修。能力有限的共同控制器仍限制结论适用范围。

---

## 4. R：补齐 reference_v2，不把“没有CI”一概等同于不可用

### 4.1 首先查清缺的是什么

复用 D1 已预先选定的3个开发题组。核对“一例完成”究竟是一整个题组、一个base/干预状态，还是单个动作。创建逐状态逐动作覆盖表：

```text
parent_id, branch, action_id, expected_actions, completed_actions,
reference_version, horizon, continuation_config_hash,
rng_source, continuation_index, n_effective, value,
trace_path, complete, uncertainty_status
```

完整题组要求 base 与 intervention 在同一预定动作集合上都有有效值；control可引用base，但不能把这种复用计成新的独立rollout。

### 4.2 两条合法路径，按原定义和实际随机性选择

**A. 确定性条件 reference：** 若 checkpoint 恢复了环境随机状态，且冻结continuation对该条件确定，则一条完整执行给出的是该恢复条件下的截断价值。报告 `deterministic_conditional`、`n_effective=1`、`CI=not_applicable`。做少量重放验证一致性，但不把重复确定性轨迹当10个独立样本。[P1]

在每动作完整、规则和数值都可核验的前提下，它可以用于**本轮条件于该checkpoint的开发评分**，不推断未知未来分布上的期望价值、真实最优动作或正式显著性。新near-tie/归一化行为必须继承已锁规则。

**B. 预定随机 reference：** 若原定义明确对随机continuation或未来状态分布求期望，应执行冻结的随机化与有效样本计划；不能为省时间改成一条确定性路径。未达到既定精度/纳入规则时标 `stochastic_reference_incomplete`，开发点估计可另表，但不进入合格质量分数。

不能看到模型选了什么，才改变A/B路径、动作集合、horizon、reward或筛选门槛。仅在明确原始定义后于模型评分前冻结处理规则；有实质目标变更时另立amendment。

### 4.3 续算与限额

优先读取既有完整轨迹；缓存键至少包含checkpoint哈希、动作语义、reference/控制器/规则版本、horizon、随机性来源和continuation index。只复用完全匹配的结果，不复用旧随机策略reference。

允许最小工程优化：断点续算、确定性重复去重、无副作用公开状态评分缓存、已核实的非必要等待移除。不得修改游戏RNG、跳过候选动作或截短轨迹来提速。

先计时一次未完成的action branch，将耗时拆为恢复、游戏推进、评分、等待和日志。记录完整动作总数及ETA。D2 **新增reference执行最多60分钟**，支持安全断点；优先完成已选三题，不扩到12/60题。时间不足保留缺失与真实原因。

一个游戏实例只允许一个拥有控制权的任务。reference与整局试跑分时执行，不能用多个并发进程操纵同一RPC实例。

参考就绪不是整局战绩采集的前置条件；但局部quality不能用缺失Q填0。

---

## 5. L：两模型同一批局部题

使用D1的固定三题组，每题组3个输入、每输入3次独立请求：

```text
Qwen：     3组 × 3输入 × 3重复 = 27个逻辑观测
DeepSeek： 3组 × 3输入 × 3重复 = 27个逻辑观测
```

Qwen已存在的9条请求，只有模型digest、实际推理配置、prompt/观察/动作哈希、请求独立性全部匹配时，才作为其中9条复用；此时只补18条。否则D2重做27条、D1仅历史保留。reference更新本身不要求重问LLM。

同一条缓存响应不算多次抽样。确定性规则策略每个输入一次即可；已有原始动作可复用并用同一新Q评分。三次LLM重复只是开发均值，不足以精确估计完整动作分布。

按预存随机顺序发送独立请求；不把base/CF关系、family标签、reference或未来隐藏状态给模型。保存原始输出、解析、合法动作与实际执行后继；非法响应不偷偷改成greedy。每请求从对应checkpoint恢复，control用base checkpoint。

结果表分开报告：合法/执行成功、在同版完整reference下的quality/regret、缺失/近似平局、token/延迟/API费用。保持36/36记录的旧含义，不因新评分就追溯改写旧manifest。

---

## 6. G：三个共同seed，三种系统，最多九局

### 6.1 seed 与设计冻结

新建 `Z_D2_dev`，包含3个在运行前登记的seed，排除D1控制器校准、D1 trial、旧冻结、候选采集、其他开发暴露和预留eval。使用既有合法分配规则，按游戏规范化后的实际值全局去重，不按seed前缀判断独立。

注册表不完整时可做工程开发但标 `OVERLAP_UNCHECKED`，不能报告独立seed验证已通过。不得先试后换；所有D2 seed永久记dev，不能以后改名当holdout test。

同一seed分别运行：

| system | 商店 | 非商店 |
|---|---|---|
| G | 已有greedy_economy固定版 | 同一最终冻结nonshop |
| Q | qwen2.5:7b的已解析D2配置 | 同上 |
| D | 一个核实的DeepSeek ID＋冻结模式 | 同上 |

共9个预定游戏尝试；原D1不同seed的greedy不充当D2对照。执行顺序预定轮换：seed1 G→Q→D；seed2 Q→D→G；seed3 D→G→Q。单实例串行，不按中途输赢改变顺序或替换策略。

### 6.2 不把开发试跑改成能力排名

从真实起局开始，实际核验Red Deck/White Stake。所有商店决策都交给对应策略；局部与整局共享任务接口。贪心不得接管LLM未完成的回合。包/结算/消耗品等phase归属继承冻结配置。

本轮不主动skip盲注，沿用D1。禁止setter跳到商店、改money/牌组给模型续命、隐藏失败或人工代玩。

每局上限：1000次状态转移动作RPC、15分钟、50次商店决策尝试，先到者停止；更严格既有上限优先。greedy/Qwen/DeepSeek采用同一游戏侧限制。各模型总推理上限200；现金预算可提前触发停止。

基础设施错误不计自然loss；模型非法动作按共同harness规则，规则未解析则不开始批次。开发可沿用D1的终止 `agent_action_error / Y缺失`，但单列错误率和所有尝试分母，不能只比较成功完成的少数局。该规则不能直接冒充将来正式端到端模型评分规范。

全局最多9个新完整游戏启动，重启也占额；不按loss追加。局内短网络重试上限见2.4，必须计账且不得改变游戏状态后再次执行同一成功动作。被迫未运行的计划格子留 `not_run` 和原因，不挪给表现较好系统刷次数。

### 6.3 逐局与逐seed汇总

首表：system/model、seed、controller hash、牌组/注色、最高到达Ante、结束盲注、最后累计分/目标、击败盲注数、商店决策数、终止类型、token/延迟/成本。

另表按seed列出G/Q/D的 `defeated_blinds`。仅在对应两方都有可用完整Y时，计算成对差；列出有效对数及缺失。可以给开发均值，不用3个seed下结论“模型A更强”，不作显著性检验或跨模型回归。

分清“到达Ante3”和“通关Ante3”；不把局部题的Ante当从起局达到的成绩。自然通关率0也如实报告；controller过早失败、接口错误与模型决策限制分别解释。

---

## 7. 本轮运行顺序与停止逻辑

```text
安全轮换/授权 + 版本/接口锁
             ↓
reference覆盖审查与一次耗时拆解
             ↓
少量DeepSeek接口验证（已授权才实际调用）
             ↓
三题组局部请求 → 参考续算 / 待评分
             ↓
三seed × 三system真实整局（不依赖新Q全部齐）
             ↓
同版reference下局部重评分 + 同seed战绩 + 成本与缺口
```

不让reference补算堵住可运行的整局；不让API权限缺失堵住reference和本地工作。但不要在DeepSeek关键身份/权限/模式都未核实前执行付费研究请求。

本轮不继续校准nonshop、不修第二family、不开发额外选题算法、不直接扩60题、不执行正式90/180-call方法对照。3个开发题组不是紧凑题集构建研究的全部样本。

---

## 8. 交付与团队同步

尽量复用现有schema和模块，不用新增报告数量衡量工作量。

```text
outputs/c_pilot_01/<D2_run_id>/
  EXECUTION_PROMPT.md
  AMENDMENT_D2.md
  RUN_MANIFEST.md
  MODEL_COMPARISON_D2.md           # 先战绩与局部质量，再工程状态
  game_job_plan.json              # 运行前固定9格
  gameplay_summary.csv
  game_runs.jsonl
  blind_timeline.jsonl
  local_decisions.jsonl
  local_quality_summary.csv
  reference_v2/                   # 新值/条件/完整性/轨迹，旧值只读
  reference_coverage.csv
  reference_profile.json
  models_manifest.redacted.json
  provider_price_snapshot.json
  request_ledger.jsonl
  readiness.json
  tests_and_changes.md
```

`MODEL_COMPARISON_D2.md` 必须回答：

1. 实际三种system是否同seed、同nonshop最终版本，D1配对缺口是否如实标注？
2. 各模型实际跑到哪个Ante、最后在哪个盲注结束、击败几盲、执行多少商店决策？
3. 两模型在相同三题组上是否获得同版可用reference评分？哪些是确定性条件值，哪些仍缺随机估计精度？
4. reference耗时在哪里、复用了哪些值，缺多少branch/action，不只写“CI不可用”？
5. DeepSeek实际provider/ID/mode/指纹是什么，是否存在代理转写或路由切换？
6. 付费授权上限、实际usage/成本、重试、未运行和截断分别多少？
7. C-PRED/C-INC仍未正式验证；下一轮究竟缺候选池、模型组还是标签？

共享给合作者的是最终nonshop代码/配置哈希、reference定义与版本、观察/动作/prompt schema、开发seed排除表和可复用的脱敏请求索引；不自动共享裸密钥、凭据截图、完整私人存档、未解封测试标签，不自动push/merge。她的普通题路线仍独立推进。

---

## 9. 通过条件与下一阶段

| 状态 | 解释 |
|---|---|
| `DEEPSEEK_ACCESS_READY` | provider/新key/预算/ID/mode核实，至少一次真实合法动作成功执行 |
| `REF_V2_DEV_READY` | 三开发题组动作覆盖完整；确定性/随机性、评分规则、原始轨迹可追溯 |
| `PAIRED_DEV_COMPLETE` | 9个预定格子的真实结果或缺失均有记录；是否9局自然完成另报，不混淆 |
| `D2_DATA_READY` | 有同条件局部评分和同seed整局记录；仍仅两个LLM的开发样本 |
| `D2_PARTIAL` | 精确列出权限、预算、reference或执行缺口；不改名包装成功 |

正式C验证仍需：新鲜冻结候选池、更多独立基础模型组、正式分割与停止规则、足够独立完整游戏结果、严格同预算选择比较。[P1] 本轮不强求DeepSeek胜过Qwen或greedy，负结果与失败也必须保留。

---

## 10. 软件资料（官方来源；2026-09-19查阅）

- **[D1] DeepSeek — Models & Pricing**：`https://api-docs.deepseek.com/quick_start/pricing/`。ID/别名、模式与当前价格；执行时重核，不在本方案保证未来价格。
- **[D2] DeepSeek — Lists Models**：`https://api-docs.deepseek.com/api/list-models/`。账户实际可调用ID以获授权的live响应核对。
- **[D3] DeepSeek — Chat Completions API**：`https://api-docs.deepseek.com/api/create-chat-completion/`。thinking开关、输出限制、schema、模型标识与usage字段。
- **[D4] DeepSeek — JSON Output**：`https://api-docs.deepseek.com/guides/json_mode/`。JSON模式的配置、提示要求和空输出/截断风险。
- **[D5] CC Switch — 官方仓库README**：`https://github.com/farion1231/cc-switch`。provider配置管理，不代表基准自动集成。
- **[D6] CC Switch — Security Policy**：`https://github.com/farion1231/cc-switch/blob/main/SECURITY.md`。本地配置/代理与凭据边界。

> 本文件不包含任何用户密钥，也没有执行任何模型请求。模型效果、费用与环境状态必须由本机新证据给出。
