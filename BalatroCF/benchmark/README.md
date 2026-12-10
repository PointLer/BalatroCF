# Balatro-CF Benchmark

该 Python 项目只包含 Balatro-CF：一个针对 Balatro 商店决策的反事实 Agent 评测骨架。

请从以下两份文档开始：

- [实验运行说明](balatro_cf/README.md)
- [预注册式实验协议](balatro_cf/PROTOCOL.md)

最小验证命令：

```powershell
python -m pip install -e .
python -m pytest -q
balatro-cf validate-dataset
balatro-cf smoke --output-dir outputs\balatro_cf_smoke
```

内置样例均标记为 `scripted_fixture`，只用于验证评分管线。正式实验结果必须来自正版 Balatro、固定版本的 BalatroBot 和冻结后的真实检查点数据集。
