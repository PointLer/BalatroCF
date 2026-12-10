# Balatro-CF Pilot-01 Runtime Check

## Material Passport

| 字段 | 记录 |
|---|---|
| Run ID | `PILOT01-RUNTIME-20260909-185113` |
| 时间 | 2026-09-09 18:51:01–18:51:13（Asia/Shanghai） |
| 类型 | G1 前真实运行链核查 |
| 数据来源 | 本机文件、注册表、进程/端口状态；没有 fixture 参与 |
| 状态 | <span style="color:#cf1322;">BLOCKED_BEFORE_G1：未进入 fidelity</span> |

## 组件检查

| 组件 | 结果 | 证据 |
|---|---|---|
| Balatro executable | <span style="color:#389e0d;">存在</span> | `E:\Software\Steam\steamapps\common\Balatro\Balatro.exe`，产品版本 `11.5`，Steam build `17459173` |
| Lovely | <span style="color:#cf1322;">未发现</span> | 游戏目录没有 `version.dll`、`lovely.dll`、`dinput8.dll` 等候选注入文件 |
| Steamodded | <span style="color:#cf1322;">未发现</span> | `%AppData%\Balatro\Mods\smods` 和 `Steamodded` 不存在 |
| DebugPlus | <span style="color:#cf1322;">未发现</span> | `%AppData%\Balatro\Mods\DebugPlus` 不存在 |
| BalatroBot | <span style="color:#cf1322;">未发现</span> | `%AppData%\Balatro\Mods\balatrobot` 不存在；命令不在 PATH |
| BalatroBot version/commit | 未知 | 没有本地安装目录或包可读取 |
| RPC port 12346 | <span style="color:#cf1322;">未监听</span> | `Test-NetConnection 127.0.0.1 -Port 12346` 返回 `False` |
| `balatro-cf rpc-health` | <span style="color:#cf1322;">失败</span> | `ConnectionError`，Windows `10061`，目标主动拒绝连接 |

## 运行链结论

Balatro 文件本身可定位，但没有注入层和 BalatroBot 模组，无法从游戏取得 `gamestate`、保存/加载 checkpoint 或执行动作。按照 Pilot-01 的停止规则，G1 fidelity 没有被执行，更没有进入 20-case 采集。

## 需要人工完成的最短步骤

1. 按 [BalatroBot 官方安装说明](https://coder.github.io/balatrobot/latest/installation/) 安装 Lovely、Steamodded、DebugPlus 与 BalatroBot。
2. 启动本地服务：

   ```powershell
   uvx balatrobot serve --headless --fast --balatro-path "E:\Software\Steam\steamapps\common\Balatro\Balatro.exe"
   ```

3. 看到服务运行后，重新执行：

   ```powershell
   balatro-cf rpc-health
   ```

本目录不包含任何伪造的 checkpoint、RPC 响应或模型输出。
