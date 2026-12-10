# LOCAL_MODEL_DEPLOYMENT

日期：2026-09-13。部署不改变 frozen cases、prompt、observation schema、reference 或 scoring。

## Qwen3 4B（正式 local system）

- Runtime：Ollama 0.34.0（官方 Windows 安装）；GPU：NVIDIA RTX 4070 12GB，CUDA 13.1 driver 591.86。
- Model：`qwen3:4b-nothink`（基于 `qwen3:4b` registry digest `359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7` 的本地 Modelfile），Q4_K_M、约 3.2GB，GPU 100% offload，服务 context 固定 8192。
- Ollama model id/digest：`7cb3b0a8b18e`；Modelfile SHA-256：`8302438c075b27626c3c5ded114c6ed936ae837337649bfd362c968c461e0b`。
- Endpoint：`http://127.0.0.1:11434/v1`；`/v1/models` 与 `/v1/chat/completions` 均验证成功。
- Generation：temperature=0、top_p=1、top_k=20；自定义模板不预置 `<think>`，仅关闭独立 reasoning channel，prompt 与 JSON action schema 不变。
- Dev 验证：结构化 action 可解析；full-game smoke 已使用 qwen2.5 完成，Qwen3 初始 CF 调用可解析。

## Qwen2.5 3B（辅助/失败记录）

`qwen2.5:3b` 已从官方 Ollama registry 下载并可运行；在简化 dev 请求和 full-game visible-state smoke 中可工作，但对 frozen CF 的完整 observation 偶发输出 `{}`，因此不纳入本轮正式 ranking，保留 raw failure 记录。

## Qwen2.5 7B（正式 local system）

- Model：`qwen2.5:7b`，Ollama model id `845dbda0ea48`，Q4_K_M，约 4.7GB；context 8192；endpoint `http://127.0.0.1:11434/v1`。
- 运行方式：与 Qwen3 顺序加载，temperature=0；adapter、prompt、observation schema 和 action schema 均未改变。
- Dev smoke：9 structured-action records，0 parse/transport error。
- Formal raw：CF 108/108，ordinary 36/36，full-game 20 fixed seeds；详细 run id、tokens 和 latency 见 `RUN_MANIFEST.md`。

## 网络与成本

模型下载曾受失效代理 `127.0.0.1:4780` 影响；清除代理并以前台 Ollama 服务恢复。API dollar cost=0，但所有运行报告 GPU/CPU wall-time、tokens 与 environment steps。
