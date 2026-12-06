# AGENTS.md — 给 AI 助手看的执行说明

这份文件是给 **AI 编程助手**（Claude Code / Codex / Cursor / WorkBuddy 等）读的。
目标是：**clone 下来照着本文件一步步跑，就能把插件装好并跑通一次导出**。

用户不需要读这一份，人读的部分在 [README.md](README.md)。

---

## 0. 先判断环境

| 检查项 | 命令 | 期望 |
|---|---|---|
| 操作系统 | `ver`（cmd）/ `$PSVersionTable.OS`（PowerShell） | Windows 10 / 11 |
| Python | `python --version` | 3.10 及以上 |
| lark-cli | `lark-cli --version` | 任意版本；没有则先装 |
| 浏览器 | 存在 Chrome 或 Edge | 二者其一即可 |

任何一项不满足，先补齐再继续。**不要**擅自下载大文件或安装系统级包，先问用户。

---

## 1. 装到本地

```bat
git clone https://github.com/ylele1479-collab/feishu-export-plugin.git
cd feishu-export-plugin
python setup.py
```

验收条件：输出里出现三条 `[OK]`：

1. `[OK] 已生成 ...\host\com.feishu.complete_copy.json`
2. `[OK] 已注册 Software\Google\Chrome\NativeMessagingHosts`
3. `[OK] 已注册 Software\Microsoft\Edge\NativeMessagingHosts`

失败常见原因：

- `找不到 ...\host\launch.cmd` → 没在仓库根目录执行，`cd` 到含 `setup.py` 的目录
- 注册表写入失败 → 被安全软件拦截，请用户手动放行后重跑
- 非 Windows → `setup.py` 会跳过注册表，需按 macOS/Linux 的 hosts 目录自行改写

可选：把 lark-cli 放进 `host/bin/lark-cli.exe`，或设环境变量 `FEISHU_LARK_CLI` 指向它的可执行文件。

---

## 2. 让用户加载扩展（AI 无法代做）

这一步是浏览器 GUI 操作，**AI 必须请用户手动完成**，不要尝试用脚本改浏览器配置。

给用户的原话可以照抄：

> 打开 `chrome://extensions`（Edge 用 `edge://extensions`）→ 打开「开发者模式」→
> 点「加载已解压的扩展程序」→ 选中 `feishu-export-plugin\extension` 目录 →
> 确认卡片上显示的 ID 是 `ocpmmbngpdekpdpkjciggaebfddjlbca`

若 ID 不是上面这串，说明 `extension/manifest.json` 的 `key` 被改动过，
宿主清单里的 `allowed_origins` 会不匹配 —— 让用户恢复原始 `key`，或按新 ID 重跑 `setup.py` 并改 `EXT_ID`。

---

## 3. 配置飞书授权（AI 可代跑前两步）

```bat
lark-cli config init --new
```

会创建/复用应用并给出授权链接。**把链接原样发给用户，让他自己点开确认**（涉及他的账号，AI 不得代点）。

确认应用权限齐全：

```
docx:document
drive:drive
docs:document:import
offline_access
```

缺权限时登录会报「请求不合法」。补权限 → 发布版本 → 重新登录：

```bat
lark-cli auth login --no-wait --json
lark-cli auth login --device-code <上一步返回的 user_code>
```

验收条件：`auth login` 输出成功，且本机配置里存在该账号的用户身份。

---

## 4. 自动验证（不需要打开飞书文档）

直接构造一次宿主调用，验证「Python → lark-cli → 文档库」这一段。
写一个临时脚本，向 `host/host.py` 的 stdin 写一帧 `ping`，读回 `{"ok": true}`：

```python
import json, struct, subprocess, sys

def frame(obj):
    body = json.dumps(obj).encode("utf-8")
    return struct.pack("<I", len(body)) + body

p = subprocess.Popen([sys.executable, "host/host.py"],
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE)
out, _ = p.communicate(frame({"action": "ping"}), timeout=60)
print("raw:", out[:200])
```

- 拿到 `{"ok": true}` → 宿主进程本身没问题
- 无输出 / 进程秒退 → 看 `host/host.py` 的 Python 语法与 `launch.cmd` 里的解释器路径

再进一步，用一小段文本跑真实创建：

```python
out, _ = p.communicate(frame({
    "action": "prepare",
    "url": "https://example.feishu.cn/docx/AAAA",
    "title": "AI 自检文档",
    "content": "这是一次自动自检，可删除。",
}), timeout=180)
```

返回里应包含一个 `docx` 链接。**把这个链接交给用户确认，让他在文档库里删掉这条自检文档。**

---

## 5. 交付给用户

汇报时给三样东西：

1. 扩展 ID 与实际加载成功的截图位置（若有）
2. 一次自检生成的文档链接
3. 后续日常用法一句话：打开有权限的飞书文档 → 点插件 → 导出

---

## 6. 边界

- 不要在仓库里写入任何 token、cookie、`host_debug.log`
- 不要修改 `extension/manifest.json` 的 `key`
- 不要把用户的飞书凭据复制到本文件或任何提交内容里
- 涉及账号确认、扫码、点击授权，一律交给用户本人
