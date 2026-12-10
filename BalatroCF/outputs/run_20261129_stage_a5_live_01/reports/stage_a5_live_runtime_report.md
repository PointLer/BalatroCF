# Stage A.5-Live：真实运行时检查

## 结果

- Balatro：11.5 r1，Steam build `17459173`；可执行文件和 Lovely 注入器 DLL 的 SHA-256 见 `../config/environment_manifest.json`。
- Lovely：INFO - [♥] Lovely 0.10.0（本次启动日志有版本行）；Steamodded 26.829.0；DebugPlus 1.5.3；BalatroBot 1.5.1。
- live RPC health：PASS；OpenRPC 1.3.2，discovery 列出 22 个方法。当前 discovery 文件没有 `pack`，但 live `pack.lua` endpoint 被 Mod dispatcher 加载，且 `buy(pack=0)` 后真实执行 `pack(skip=true)` 与 `pack(card=0)` 均成功。不得将 discovery 清单本身当作完整能力清单。
- 预检查与收尾均位于 MENU；预检查报告 RED deck / WHITE stake。所有恢复操作使用本 run 下的历史 checkpoint 副本；没有启动新局、没有写入用户存档。最后调用 `menu` 后重新读取 MENU，health 仍为 ok。
- Windows listener 查询当时未能显示 12346 的 owning listener；但 live health、discovery、gamestate 和动作均成功。结论依据真实 RPC 功能，不据此误判 Mod 缺失。

## Gate A.5-1：动作空间验证 — PARTIAL

10 个隔离引擎分支均成功并有 before/after 状态与 diff：普通商品购买、Ante 1/3 reroll、购买卡包、卡包跳过、卡包选卡、购买 voucher、出售消耗牌、使用 Jupiter。Ante 3 父状态 Joker 槽为 5/5；同一父状态下 voucher 购买、出售消耗牌、reroll 三个不同动作均真实执行。一个越界 `buy(card=999)` 由本地校验器拒绝，未发送给引擎。Joker 出售没有发送：当前 `sell.lua` 直接调用 `G.FUNCS.sell_card`，没有先检查 `can_sell_card`；观察也未明确暴露 Eternal 属性，实测可能绕过游戏限制，故安全拒绝。动作空间不能宣称完整。

卡包阶段为 `SMODS_BOOSTER_OPENED`。当前 RPC discovery 未列 `pack`，但源码和 live 执行共同确认接口实际支持 `pack(skip=true)`、`pack(card=i)`；本次各验证一个真实分支并返回 SHOP。带目标的 Tarot/Spectral 选择仍因卡牌级目标数未知而保留 CANDIDATE。

## Gate A.5-2：决策驱动采集 — PARTIAL

从历史 checkpoint 采集 5 个动作前的完整 Agent-visible Observation、动作、RPC 返回和后继状态；4 个是有效决策，1 个是强制过渡。SHOP 与弃牌阶段观察可用、卡牌序与动作下标一致；Observation 无 seed/RNG/隐藏整副牌/运行时 id。轨迹真实包含 2 次 `discard`，但没有 `play`；故“完整出牌 Observation”尚未完成。卡包决策在 action-validation 分支得到真实证据，不计入短续跑轨迹。

## 环境与源码指纹

见 `../config/environment_manifest.json` 与 `../config/source_fingerprint.json`。历史输入、原 Main/supplemental、原始完整对局及 frozen checkpoint 源文件均未更改。
