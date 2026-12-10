# Game-based Agent Evaluation 重点阅读

颜色说明：<span style="color:#1677ff;">蓝色为文章介绍</span>；<span style="color:#389e0d;">绿色为测评方法</span>。

## 表格总览

| 序号 | 文献 | 发表状态 | 游戏类型 | 主要评测对象 | 核心指标或方法 |
|---|---|---|---|---|---|
| 1 | [GameBench](https://arxiv.org/abs/2406.06613) | NeurIPS 2024 LanGame Workshop | 9 种少见文本策略游戏 | 跨游戏战略推理与脚手架效果 | 对局表现、人类/随机基线、CoT 与 RAP 对比 |
| 2 | [BALROG](https://arxiv.org/abs/2411.13543) | ICLR 2025 | BabyAI、Crafter、TextWorld、NetHack 等 | 长程规划、探索、空间与视觉决策 | 最终结果与细粒度任务进度 |
| 3 | [UNO Arena](https://aclanthology.org/2024.emnlp-main.435/) | EMNLP 2024 | UNO 多人卡牌游戏 | 多轮顺序决策与历史反思 | 胜率及基于 Monte Carlo 的中间决策指标 |
| 4 | [PokerBench](https://ojs.aaai.org/index.php/AAAI/article/view/34814) | AAAI 2025 | 无限注德州扑克 | 不完全信息下的局面决策 | 11,000 个求解器/专家标注局面及真实对局验证 |
| 5 | [PTCG-Bench](https://arxiv.org/abs/2605.29653) | 2026 arXiv 预印本 | Pokémon Trading Card Game | 单局决策、经验积累与自我演化 | 对局表现、跨轮学习和 harness 模块消融 |
| 6 | [AgentBench](https://proceedings.iclr.cc/paper_files/paper/2024/hash/e9df36b21ff4ee211a8b71ee8b7e9f57-Abstract-Conference.html) | ICLR 2024 | 通用环境，含 Aquawar 数字卡牌游戏 | LLM 作为交互式 Agent 的通用能力 | 环境特定成功分；卡牌任务使用胜率 |
| 7 | [AgentBoard](https://proceedings.neurips.cc/paper_files/paper/2024/hash/877b40688e330a0e2a3fc24084208dfa-Abstract-Datasets_and_Benchmarks_Track.html) | NeurIPS 2024 Datasets and Benchmarks | 通用环境，含 Game 类任务 | 多轮 Agent 的结果与过程诊断 | success rate、progress rate、grounding accuracy |

## 游戏评测重点文献

### 1. GameBench: Evaluating Strategic Reasoning Abilities of LLM Agents

**文章链接：**[arXiv 页面](https://arxiv.org/abs/2406.06613)｜[项目页面](https://gamebench-website.vercel.app/)

<span style="color:#1677ff;"><strong>文章介绍：</strong>GameBench 用九种较少出现在模型训练材料中的文本策略游戏，考察 LLM Agent 能否跨规则、对手和任务迁移战略推理能力。</span>

<span style="color:#389e0d;"><strong>测评方法：</strong>作者先把策略能力拆成不同推理轴，再选择能够覆盖这些维度的游戏。实验比较基础模型、Chain-of-Thought、Reasoning via Planning、人类玩家和随机策略，并以实际对局结果衡量表现。少见游戏用于减轻攻略记忆和数据污染，但模型差异仍会混入 prompt 与规划脚手架带来的影响。</span>

### 2. BALROG: Benchmarking Agentic LLM and VLM Reasoning on Games

**文章链接：**[arXiv 页面](https://arxiv.org/abs/2411.13543)｜[官方代码](https://github.com/balrog-ai/BALROG)

<span style="color:#1677ff;"><strong>文章介绍：</strong>BALROG 将多种强化学习游戏改造成统一的 LLM/VLM Agent 测试环境，主要检查长程规划、持续探索、空间理解与视觉决策。</span>

<span style="color:#389e0d;"><strong>测评方法：</strong>基准覆盖 BabyAI、Crafter、TextWorld、Baba Is AI、MiniHack 和 NetHack，既可提供文本观察，也可提供视觉观察。作者固定交互接口和调用方式，在最终成败之外设置细粒度进度指标，使未完成任务的轨迹仍能获得可解释分数；同时比较文本与视觉输入，用性能下降暴露视觉决策瓶颈。</span>

### 3. UNO Arena for Evaluating Sequential Decision-Making Capability of Large Language Models

**文章链接：**[ACL Anthology 页面](https://aclanthology.org/2024.emnlp-main.435/)｜[论文 PDF](https://aclanthology.org/2024.emnlp-main.435.pdf)

<span style="color:#1677ff;"><strong>文章介绍：</strong>UNO Arena 把 UNO 作为多轮顺序决策环境，研究早期出牌如何影响后续局势，以及 LLM 是否能从完整对局历史中修正策略。</span>

<span style="color:#389e0d;"><strong>测评方法：</strong>实验让随机玩家、DQN 玩家和多种 LLM 同场对局。除最终胜率外，作者用 Monte Carlo 模拟估计中间状态下各动作的质量，观察决策优势和错误随回合传播的过程。论文还设计 TUTRI Agent，分别总结游戏历史与策略反思，再与原始 LLM 玩家比较，从而测试记忆和反思模块是否真正改善顺序决策。</span>

### 4. PokerBench: Training Large Language Models to Become Professional Poker Players

**文章链接：**[AAAI 正式页面](https://ojs.aaai.org/index.php/AAAI/article/view/34814)｜[官方代码与数据入口](https://github.com/pokerllm/pokerbench)

<span style="color:#1677ff;"><strong>文章介绍：</strong>PokerBench 面向无限注德州扑克，在不完全信息和博弈约束下测试 LLM 对牌力、下注尺度、风险和对手行为的判断。</span>

<span style="color:#389e0d;"><strong>测评方法：</strong>数据集含 11,000 个关键局面，其中 1,000 个为翻牌前状态，10,000 个为翻牌后状态；参考动作来自扑克求解器与受训玩家。模型根据自然语言局面选择动作，得分反映其与参考策略的一致程度。作者进一步让不同分数的模型实际对局，检查静态 benchmark 分数能否预测真实胜率。</span>

### 5. PTCG-Bench: Can LLM Agents Master Pokémon Trading Card Game?

**文章链接：**[arXiv 页面](https://arxiv.org/abs/2605.29653)｜[官方代码](https://github.com/zjunet/PTCG-Bench)

<span style="color:#1677ff;"><strong>文章介绍：</strong>PTCG-Bench 在 Pokémon TCG 中评估复杂卡牌决策，并追踪 Agent 能否根据多局经验更新记忆与策略，而非只测单次胜负。</span>

<span style="color:#389e0d;"><strong>测评方法：</strong>基准同时设置单局决策和跨局自我演化两层实验，保存对局记录、Agent 记忆及技能快照，并通过循环赛或固定对手比较表现。作者还拆分模型、提示、记忆和行动接口等 harness 模块做消融，避免把系统工程改进直接归因于底层模型；结果显示持续而稳定的自我改进仍很困难。</span>

## 包含 Game 类任务的大型Benchmark文献

### 6. AgentBench: Evaluating LLMs as Agents

**文章链接：**[ICLR 正式页面](https://proceedings.iclr.cc/paper_files/paper/2024/hash/e9df36b21ff4ee211a8b71ee8b7e9f57-Abstract-Conference.html)｜[官方代码](https://github.com/THUDM/AgentBench)

<span style="color:#1677ff;"><strong>文章介绍：</strong>AgentBench 是通用交互式 Agent benchmark，涵盖操作系统、数据库、知识图谱、网页和游戏等八类环境，其中包括数字卡牌游戏 Aquawar。</span>

<span style="color:#389e0d;"><strong>测评方法：</strong>模型通过多轮文本交互读取环境状态并输出可执行动作，各环境采用与任务相匹配的验证方式。Aquawar 是简化的回合制数字卡牌对战，Agent 控制具有不同技能的鱼类队伍，对抗固定算法队伍，并以胜率计分。该设置能测规则理解、行动格式和战略选择，但单一胜率难以定位具体失败步骤。</span>

### 7. AgentBoard: An Analytical Evaluation Board of Multi-Turn LLM Agents

**文章链接：**[NeurIPS 正式页面](https://proceedings.neurips.cc/paper_files/paper/2024/hash/877b40688e330a0e2a3fc24084208dfa-Abstract-Datasets_and_Benchmarks_Track.html)｜[官方代码](https://github.com/hkust-nlp/AgentBoard)

<span style="color:#1677ff;"><strong>文章介绍：</strong>AgentBoard 面向多轮 Agent 的分析式评测，整合具身、游戏、网页和工具环境，重点解决最终成功率无法解释执行过程的问题。</span>

<span style="color:#389e0d;"><strong>测评方法：</strong>作者为任务设置可验证的中间子目标，同时报告 success rate、progress rate 和 grounding accuracy。即使 Agent 没有完成游戏任务，progress rate 仍会记录已达到的阶段；面板还按交互长度、任务难度和子技能展示轨迹。它适合分析长程游戏失败，但中间里程碑依赖人工定义，其有效性需要单独核查。</span>

## 现有 Balatro 相关研究与开源工作

截至核对日期，Balatro Agent 工作主要由开源运行框架和排行榜推动，正式同行评审论文仍少。[Evalatro](https://github.com/alesha-pro/evalatro) 让 LLM 通过 balatrobot 操作真实游戏，保存状态、动作、推理、tokens 与成本，并按关卡进度和非法操作计算 0–100 分；[Balatro Bench](https://github.com/Michael-Andrzejewski/balatro-bench) 在固定种子上比较最远 Ante 与最高单手得分，也明确承认公开种子可被记忆。[BalatroBench](https://github.com/coder/balatrobench) 汇总 BalatroLLM 轨迹并生成排行榜；[Balatron](https://github.com/jarmstrong158/Balatron) 则用 300 个保留种子做配对 A/B 测试，报告 conditional-advance curve 和置信区间。现有项目已经较好解决游戏接入、日志和结果排名，但对单次商店决策的因果正确性、动作后悔值以及过程指标能否预测完整对局表现，研究仍少。

## 资料说明

本文是定向阅读材料，不是系统综述。论文身份与发表状态依据会议官网、ACL Anthology、OpenReview、arXiv 和作者官方仓库核对；Balatro 部分属于社区开源证据，不能替代同行评审结论。内容由 AI 辅助整理，使用时仍应以论文原文和对应版本的代码为准。
