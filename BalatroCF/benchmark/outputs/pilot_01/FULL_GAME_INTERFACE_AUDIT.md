# FULL_GAME_INTERFACE_AUDIT

审计日期：2026-09-13。依据 BalatroBot 官方 API 文档与本地 CLI 1.5.2；未凭猜测创建 RPC。

官方来源：

- [BalatroBot API Reference](https://coder.github.io/balatrobot/dev/api/)
- [BalatroBot Example Bot](https://coder.github.io/balatrobot/latest/example-bot/)

## 可用控制链

1. 固定 seed：`start({deck, stake, seed})`；Red Deck/White Stake 的官方枚举为 `b_red` / `stake_white`。返回 `BLIND_SELECT`。
2. 状态：`gamestate` 返回完整状态，含 `state`、`seed`、`won`、`ante_num`、`round_num`、hand/shop/blind 等字段。
3. 盲注：`select` 进入 `SELECTING_HAND`；`skip` 可跳过 Small/Big blind。
4. 出牌：`play({cards:[...]})`；弃牌：`discard({cards:[...]})`，均要求 `SELECTING_HAND`。
5. 结算：`cash_out` 将 `ROUND_EVAL` 转为 `SHOP`。
6. 商店：`buy({card|voucher|pack})`、`sell({joker|consumable})`、`reroll`、`next_round`；`pack`/`use`/`rearrange` 处理扩展动作。
7. 终止：状态为 `GAME_OVER`；`won=true` 表示胜利，否则为失败。`menu` 可从任意状态回到菜单，为下一固定 seed 重置。
8. 完整官方示例已实现上述循环，说明无需另造游戏语义；本项目只增加 orchestration、统一 observation/action adapter、日志与 step 上限。

## 当前仓库复用情况

- 复用 `BalatroBotClient` 的 JSON-RPC、`ActionSpec`、`DecisionAgent.choose_action`、`SYSTEM_PROMPT`/`_prompt` 和动作解析。
- 新 runner 仅负责：状态到合法动作候选的薄映射、临时 `GameCase` 封装、执行动作、terminal 判定和 provenance 日志。
- 若出现未支持的状态或动作参数，记录 `unsupported_state`/`illegal_action`，不会静默替换为“合理动作”。

## 局限

官方 API 暴露了扩展动作，但全量合法动作（尤其 pack/use 目标选择）依赖实时状态细节；本轮 runner 首先覆盖官方示例完整链路以及 shop/hand 常见动作，并将未覆盖状态显式记录。该限制不改变 CF protocol 或 frozen cases。
