# MODEL_MANIFEST（Protocol-frozen）

所有 system repeats=3；temperature=0；top_p 未设置；共享 `balatro-cf-system-v1` prompt、observation JSON（仅 observation + legal_actions）和 `balatro-cf-action-v1` structured action。

|system|实现/版本|用途|
|---|---|---|
|random|RandomLegalAgent seed=0|baseline|
|greedy_economy|GreedyEconomyAgent|baseline|
|rollout_reference|RolloutReferenceAgent（protocol reference values）|仅 sanity baseline，不作为独立模型排名|
|qwen3-4b-ollama-nothink|Qwen3:4B Q4_K_M，自定义 no-think Modelfile，Ollama 0.34.0，GPU offload，context 8192|formal local agent|
|qwen2.5-7b-ollama|Qwen2.5:7B Q4_K_M，Ollama 0.34.0，GPU offload，context 8192；model ID `845dbda0ea48`|formal local agent|
|qwen2.5-3b-ollama|Qwen2.5:3B，Ollama 0.34.0；仅 dev/robustness record，未纳入 formal ranking|supplemental local attempt|
|gpt-5|OpenAI Responses API model=`gpt-5`|API agent|
|gpt-5-mini|OpenAI Responses API model=`gpt-5-mini`|API agent|

API key、endpoint health、实际 model response 在运行时记录；未配置的 system 不用占位结果。
