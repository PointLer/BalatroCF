# Balatro-CF Pilot-01 Runtime Check

## Material Passport

| 字段 | 记录 |
|---|---|
| Run ID | `PILOT01-RUNTIME-20260909-190820` |
| 时间 | 2026-09-09 19:07:34–19:08:20（Asia/Shanghai） |
| 类型 | Step 1：真实运行链检查与安装尝试 |
| 数据来源 | 本机文件、注册表、端口状态、官方安装文档；没有 fixture 参与 |
| 状态 | <span style="color:#cf1322;">BLOCKED_BEFORE_G1</span> |

## 检查结果

| 项目 | 结果 | 证据 |
|---|---|---|
| Balatro executable | <span style="color:#389e0d;">存在</span> | `E:\Software\Steam\steamapps\common\Balatro\Balatro.exe`，产品版本 `11.5`，Steam build `17459173` |
| Lovely | <span style="color:#cf1322;">缺失</span> | 游戏目录没有 `version.dll` / `lovely.dll` / `dinput8.dll` |
| Steamodded | <span style="color:#cf1322;">缺失</span> | `%AppData%\Balatro\Mods\smods` 与 `Steamodded` 均不存在 |
| DebugPlus | <span style="color:#cf1322;">缺失</span> | `%AppData%\Balatro\Mods\DebugPlus` 不存在 |
| BalatroBot | <span style="color:#cf1322;">缺失</span> | `%AppData%\Balatro\Mods\balatrobot` 不存在，PATH 中无 `balatrobot` |
| BalatroBot version / commit | 未知 | 本地没有安装目录或包元数据 |
| RPC 12346 | <span style="color:#cf1322;">未监听</span> | `Test-NetConnection` 返回 `False` |
| `balatro-cf rpc-health` | <span style="color:#cf1322;">失败</span> | `ConnectionError`，Windows `10061` |

## 安装尝试

尝试通过官方 GitHub API 获取 BalatroBot release；直连返回“目标计算机积极拒绝”，没有下载或写入任何文件。此前 `uvx` 从 PyPI 获取 BalatroBot 也因网络不可用失败。游戏目录和 `%AppData%\Balatro\Mods` 均未被修改。

## 人工安装步骤

1. 从 [Lovely 官方仓库](https://github.com/ethangreen-dev/lovely-injector)下载 Windows release，解压并把 `version.dll` 放入 Balatro 游戏目录。
2. 按 [Steamodded Windows 安装页](https://docs.smods.dev/)、[BalatroBot 安装说明](https://coder.github.io/balatrobot/latest/installation/)安装 Steamodded，并把 `smods` 放入 `%AppData%\Balatro\Mods`。
3. 将 DebugPlus 与 BalatroBot release 中的对应目录放入 `%AppData%\Balatro\Mods`，目录名保持 `DebugPlus`、`balatrobot`。
4. 启动服务：

   ```powershell
   uvx balatrobot serve --headless --fast --balatro-path "E:\Software\Steam\steamapps\common\Balatro\Balatro.exe"
   ```

5. 确认 `balatro-cf rpc-health` 返回成功后，再通知继续。

## Gate 边界

G1 fidelity = `NOT_STARTED`，不是失败；未创建 dry-run checkpoint、20 个 fidelity checkpoint、真实 replay、intervention audit 或 reference audit。没有任何真实实验数据可报告。
