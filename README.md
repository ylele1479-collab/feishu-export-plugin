<div align="center">
  <img src="docs/banner.svg" alt="飞书导出插件" width="100%">
</div>

<h1 align="center">飞书导出插件</h1>

<p align="center">
把有阅读权限的飞书文档，一键另存为一份属于自己的飞书文档。
</p>

<p align="center">
  <img alt="Manifest V3" src="https://img.shields.io/badge/Manifest-V3-3370FF?style=flat-square&logo=googlechrome&logoColor=white">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="Platform" src="https://img.shields.io/badge/Platform-Windows-0078D4?style=flat-square&logo=windows&logoColor=white">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-2F9E52?style=flat-square">
  <img alt="Last commit" src="https://img.shields.io/github/last-commit/ylele1479-collab/feishu-export-plugin?style=flat-square">
</p>

<p align="center">
  <a href="#一分钟看懂">一分钟看懂</a> ·
  <a href="#功能">功能</a> ·
  <a href="#安装">安装</a> ·
  <a href="#使用方法">使用方法</a> ·
  <a href="#交给-ai-安装">交给 AI 安装</a> ·
  <a href="#排错">排错</a> ·
  <a href="#许可">许可</a>
</p>

---

## 一分钟看懂

| 问题 | 答案 |
|---|---|
| 它做什么 | 打开一篇飞书文档，点一下，在你自己的「我的文档库」里生成一份 Markdown 副本 |
| 谁都能用吗 | 能。插件不绑定任何账号，**谁装谁用自己的飞书账号授权，文档就落到谁自己的库里** |
| 需要装什么 | Python 3.10+、`lark-cli`、Chrome 或 Edge。不需要管理员权限 |
| 要多久 | 命令两条 + 浏览器点两下，约 3 分钟 |
| 会不会动我的账号 | 不会。令牌存在本机 `lark-cli` 配置里，扩展拿不到，也不上传任何地方 |
| 导出效果如何 | 正文转 Markdown，文字、标题、列表、表格文字正常；**图片、多维表格、画板不跟随** |

## 功能

| 能力 | 怎么触发 | 结果 | 限制 |
|---|---|---|---|
| 另存文档 | 飞书文档页点插件 → 「导出」 | 我的文档库里出现同名新文档，弹窗给出链接 | 只处理 `wiki` / `docx` / `docs` 三种路径 |
| 正文抽取 | 自动执行 | 取 `document.title` 与 `body.innerText`，转 Markdown | 需要页面渲染完成且有阅读权限 |
| 一键复制链接 | 自动 | 状态框里直接显示可点链接 | 仅在成功时出现 |
| 域名校验 | 自动 | 只认 `feishu.cn` / `larksuite.com` / `larkoffice.com` | 自建域名需改 `background.js` 的正则 |
| 多浏览器共存 | 装一次 | Chrome、Edge 及 Chromium 内核浏览器共用同一扩展 ID | 需各自在注册表登记（`setup.py` 已含 Chrome 与 Edge） |
| 链路自检 | `ping` 动作 | 返回 `{"ok": true}`，验证宿主活着 | 需命令行触发，弹窗里没有按钮 |

**它不做什么**（避免误会）：

| 不做 | 原因 |
|---|---|
| 导出图片 / 附件 / 多维表格 | 当前只搬纯文本，图形捕获能力已预留但未启用 |
| 批量导出整个知识库 | 一次一篇，批量需自己写脚本循环 |
| 绕过阅读权限 | 只复制你本来就能读的内容；读不到就是读不到 |
| 修改原文档 | 全程只读原页，写入发生在你自己的文档库 |

## 界面

<div align="center">
  <img src="docs/ui-preview.svg" alt="工具栏弹窗界面示意" width="100%">
</div>

点地址栏右侧的图标打开。状态框会如实告诉你卡在哪一步：

| 状态文字 | 含义 | 你该做什么 |
|---|---|---|
| 就绪 | 页面已识别为飞书文档 | 可以点导出 |
| 正在启动导出… | 已发给宿主，等 `lark-cli` 返回 | 等，按钮此时置灰 |
| 已保存到「我的文档库」+ 链接 | 成功 | 点链接验收 |
| 配套程序连接失败 | 原生宿主没被找到 | 重跑 `python setup.py` 后重启浏览器 |
| 请打开飞书文档再导出 | 当前标签不是 wiki / docx / docs | 切到文档页再点 |
| 未能读取页面正文 | 页面没加载完或无阅读权限 | 等渲染完，确认自己能读到 |

扩展图标按 128 / 48 / 32 / 16 四个尺寸随场景自动切换：

<p>
  <img src="extension/icons/icon-128.png" width="128" alt="128">
  <img src="extension/icons/icon-48.png" width="48" alt="48">
  <img src="extension/icons/icon-32.png" width="32" alt="32">
  <img src="extension/icons/icon-16.png" width="16" alt="16">
</p>

## 工作原理

<div align="center">
  <img src="docs/architecture.svg" alt="架构与数据流向" width="100%">
</div>

浏览器只负责「读当前页」和「发消息」，**所有出网与落盘动作都在本机 Python 进程里**。
扩展没有飞书 OpenAPI 的调用权限，也接触不到令牌。

<div align="center">
  <img src="docs/protocol-frame.svg" alt="消息帧格式与调用时序" width="100%">
</div>

宿主支持四个动作：

| 动作 | 入参 | 返回 | 说明 |
|---|---|---|---|
| `ping` | — | `{"ok": true}` | 自检链路，不产生任何副作用 |
| `prepare` | `url` / `title` / `content` | `{"ok": true, "destination_url": "..."}` | 主流程，调用 `lark-cli docs +create` |
| `graphic` | 图片数据 | 占位 | 预留，尚未实现 |
| `finish` | — | 收尾 | 清临时状态 |

宿主清单只接受 `name` / `description` / `path` / `type` / `allowed_origins` 五个字段，
**不支持 `arguments`** —— 要带命令行参数，必须像 `host/launch.cmd` 那样包一层脚本，这是本项目踩过的坑。

## 安装

<div align="center">
  <img src="docs/install-flow.svg" alt="安装四步流程" width="100%">
</div>

### 环境要求

| 项 | 要求 | 检测命令 | 缺失怎么办 |
|---|---|---|---|
| 操作系统 | Windows 10 / 11 | `ver` | macOS / Linux 需改写 `setup.py` 的注册表部分 |
| Python | 3.10 及以上 | `python --version` | 装 Python，勾选 Add to PATH |
| lark-cli | 任意版本 | `lark-cli --version` | 见 [lark-cli 仓库](https://github.com/larksuite/cli)，或放到 `host/bin/` |
| 浏览器 | Chrome 或 Edge | — | 二者其一即可，其他 Chromium 内核浏览器同理 |

### 第 1 步：跑安装脚本

```bat
git clone https://github.com/ylele1479-collab/feishu-export-plugin.git
cd feishu-export-plugin
python setup.py
```

<div align="center">
  <img src="docs/terminal-setup.svg" alt="setup.py 终端输出" width="100%">
</div>

脚本只做两件事：按当前目录生成带绝对路径的宿主清单，把 `com.feishu.complete_copy` 写进
`HKCU\Software\Google\Chrome\NativeMessagingHosts` 与 `HKCU\Software\Microsoft\Edge\NativeMessagingHosts`。
**只写当前用户，不碰 HKLM，不需要 UAC 提权。**

### 第 2 步：加载扩展（必须人工）

1. 打开 `chrome://extensions`（Edge 用 `edge://extensions`）
2. 打开右上角「开发者模式」
3. 点「加载已解压的扩展程序」，选仓库里的 `extension` 目录
4. 确认卡片上的 ID 是 `ocpmmbngpdekpdpkjciggaebfddjlbca`

> 浏览器不开放命令行装载未打包扩展，这一步只能本人点。
> 扩展 ID 由 `manifest.json` 里的固定公钥决定，所以三个浏览器装出来是同一个 ID，宿主清单只需写一次。

### 第 3 步：授权飞书账号

<div align="center">
  <img src="docs/lark-auth.svg" alt="lark-cli 授权流程" width="100%">
</div>

```bat
lark-cli config init --new
```

- 终端会给出授权链接，**你自己点开确认**，完成后回来继续
- 应用权限必须包含下面四项，缺一个都可能报「请求不合法」：

| 权限 | 作用 |
|---|---|
| `docx:document` | 创建与编辑文档 |
| `drive:drive` | 写入云空间、定位「我的文档库」 |
| `docs:document:import` | 以 Markdown 导入 |
| `offline_access` | 长期刷新令牌，避免天天重登 |

改了权限要重新登录才会生效：

```bat
lark-cli auth login --no-wait --json
lark-cli auth login --device-code <上一步返回的 user_code>
```

### 第 4 步：验收

| 检查点 | 通过标准 |
|---|---|
| 宿主清单 | `host/com.feishu.complete_copy.json` 里的 `path` 是本机真实绝对路径 |
| 注册表 | `reg query HKCU\Software\Google\Chrome\NativeMessagingHosts\com.feishu.complete_copy` 有输出 |
| 扩展 | 扩展管理页无红色报错，ID 与预期一致 |
| 弹窗 | 打开后状态显示「就绪」，底部显示扩展 ID |
| 端到端 | 任选一篇文档导出，状态框出现 docx 链接且能打开 |

## 使用方法

### 日常导出（一步）

打开一篇你有阅读权限的飞书文档 → 点工具栏插件图标 → 点「导出 / 保存当前飞书文档」→ 等状态框出现链接。

- 成功后新文档落在**你的**「我的文档库」，标题与原文一致
- 首次导出可能需要十几秒（要拉起 Python 与 `lark-cli`），之后会快

### 导出别人的文档

前提只有一个：**你在飞书里能正常读到它**（分享链接、群文档、企业知识库都算）。
插件只复制你读得到的内容，不做任何越权动作。

### 别人用这个项目（账号不是仓库作者的）

这是设计上就支持的用法：

| 环节 | 谁负责 |
|---|---|
| 扩展本体 | 所有人共用同一份，ID 固定 |
| 飞书应用与授权 | **每个人用自己的账号建、自己授权** |
| 文档落点 | 授权者的「我的文档库」，与他人无关 |
| 令牌存放 | 各自本机 `lark-cli` 配置，互不可见 |

所以把仓库发给同事，他 clone 下来照「安装」三步走一遍即可，作者不需要参与，也不需要交出任何凭据。

### 换账号 / 换电脑

| 场景 | 操作 |
|---|---|
| 同一台电脑换飞书账号 | `lark-cli auth login --no-wait --json` 重新授权，扩展无需重装 |
| 换一台电脑 | 重新走「安装」全流程，`setup.py` 会按新路径重写清单 |
| 换浏览器 | 新浏览器加载一次 `extension` 目录，注册表已由 `setup.py` 写好（Chrome 与 Edge） |
| 改了仓库位置 | 重跑 `python setup.py`，清单里的绝对路径会更新 |

### 升级

```bat
git pull
```

改了 `extension/` 下的文件 → 扩展管理页点该扩展的刷新按钮；只改 `host/` → 无需操作，下次导出自动生效。

### 卸载

```bat
python setup.py --uninstall
```

然后在扩展管理页移除该扩展。文档库里已有的副本不受影响。

### 关于批量

当前版本一次只处理一篇。需要批量时，用脚本循环调用宿主即可，协议见上文「工作原理」，不需要改扩展。

## 交给 AI 安装

仓库自带两份给机器看的文件：

| 文件 | 给谁 | 内容 |
|---|---|---|
| [AGENTS.md](AGENTS.md) | AI 助手 | 分步执行清单：环境检查、安装、自检脚本、失败分支、边界 |
| [docs/AI-SETUP.md](docs/AI-SETUP.md) | 你 | 一段可直接粘给 AI 的提示词，加上每句要求的用意 |

直接把下面这段丢给能执行命令的 AI（Claude Code、Codex、Cursor、WorkBuddy 均可）：

```text
请在这台 Windows 机器上安装并验证这个 Chrome/Edge 扩展：
https://github.com/ylele1479-collab/feishu-export-plugin

按仓库里的 AGENTS.md 执行：
1. 检查 Windows 版本、python --version（需 3.10+）、lark-cli 是否可用、有无 Chrome 或 Edge；
   缺什么先告诉我，不要擅自下载大文件或装系统级软件。
2. clone 到 D 盘，cd 进去，运行 python setup.py，确认输出三条 [OK]。
3. 用脚本向 host/host.py 的 stdin 发一帧 ping，验证返回 {"ok": true}；
   再发一次 prepare（标题「AI 自检文档」），把返回的 docx 链接给我。
4. 需要我本人做的（加载扩展、飞书扫码授权）请把链接和精确点击路径发给我，不要代替我点。
5. 完成后一句话说明：扩展 ID、自检文档链接、日常怎么用。失败就说卡在哪一步、原文报错是什么。

不要改 extension/manifest.json 的 key 字段，不要把 token、cookie、host_debug.log 提交进仓库。
```

分工边界，先说清楚免得 AI 白费力气：

| 步骤 | AI 能做 | 必须人来 |
|---|---|---|
| 环境检查、clone、`setup.py` | 可以 | — |
| 注册表写入 | 可以（HKCU） | 安全软件拦截时放行 |
| 加载未打包扩展 | **不行**，浏览器无此接口 | 扩展管理页点一次 |
| 飞书扫码 / 设备码确认 | **不行**，涉及账号 | 本人点开链接确认 |
| 宿主 `ping` / `prepare` 自检 | 可以 | — |

## 排错

<div align="center">
  <img src="docs/troubleshoot-flow.svg" alt="排错决策树" width="100%">
</div>

先开调试日志再复现一次：

```bat
set FEISHU_HOST_DEBUG=1
```

重启浏览器，宿主会把每一步写到 `host/host_debug.log`。

| 现象 | 根因 | 处理 |
|---|---|---|
| `Specified native messaging host not found` | 注册表没写成功，或浏览器没重启 | 重跑 `python setup.py`，完全退出浏览器（含后台进程）再开 |
| `Access to the specified native messaging host is forbidden` | 扩展 ID 不在 `allowed_origins` | 用仓库自带的 `key`，ID 固定为 `ocpmmbngpdekpdpkjciggaebfddjlbca` |
| 请求不合法 | 应用没开 `docx:document` 等权限 | 补权限 → 发布版本 → 重新登录 |
| `--file is outside the built-in allowlist` | lark-cli 只允许 cwd / temp / files 三个根目录 | 本项目已改走 `--content -`，无需临时文件 |
| 弹出「请打开飞书文档再导出」 | 当前标签不是 wiki / docx / docs | 切到文档页 |
| 成功但文档没内容 | 正文是图片 / 多维表格 / 画板 | 先用截图存档 |
| 弹窗状态是旧的 | service worker 被回收 | 重开弹窗或点一次导出 |
| 浏览器更新后失效 | 注册表项被清理 | 重跑 `python setup.py` |

## 兼容性

| 浏览器 | 状态 | 备注 |
|---|---|---|
| Chrome | 已验证 | 原生消息走 `Software\Google\Chrome\NativeMessagingHosts` |
| Edge | 已验证 | 走 `Software\Microsoft\Edge\NativeMessagingHosts` |
| Chromium / 第三方内核（如 EgoLite） | 可用 | 需按该浏览器实际读取的注册表路径补登记 |
| Firefox | 不支持 | 原生消息清单格式与 API 均不同 |

| 系统 | 状态 |
|---|---|
| Windows 10 / 11 | 已验证 |
| macOS / Linux | 未验证，需改写 `setup.py` 的注册表段与 `launch.cmd` |

## 安全与隐私

| 关注点 | 实际情况 |
|---|---|
| 扩展权限 | `activeTab` / `tabs` / `storage` / `nativeMessaging` / `scripting`，无网络请求权限 |
| 令牌 | 只存在本机 `lark-cli` 配置，扩展读不到 |
| 数据去向 | 只发往两项：本机 stdin（宿主）、你自己的飞书文档库 |
| 第三方服务器 | 无 |
| 存储 | 扩展只存一次状态字符串，用于弹窗显示 |
| 撤销 | 卸载注册表项 + 移除扩展 + `lark-cli` 里删除应用，三步彻底断干净 |

## 已知限制

- 只导正文 Markdown：图片、附件、多维表格、画板、评论不跟随
- 依赖 `lark-cli` 的账号态，换账号要重授权
- 一次一篇，无批量界面
- 仅在 Windows 上验证
- 图标由 `tools/make_icons.py` 生成，纯标准库（无 Pillow），改配色改脚本里的常量再跑一次

## 目录结构

```
feishu-export-plugin/
├── extension/                 浏览器扩展（Manifest V3）
│   ├── manifest.json          固定公钥 → 各浏览器 ID 一致
│   ├── background.js          注入页面取正文 / 连接原生宿主
│   ├── capture.js             图形捕获（预留，未启用）
│   ├── popup.html             弹窗 UI
│   ├── popup.js               状态轮询与按钮事件
│   └── icons/                 16 / 32 / 48 / 128 图标
├── host/                      本地原生消息宿主
│   ├── host.py                协议实现 + 调 lark-cli
│   ├── launch.cmd             浏览器拉起的入口
│   └── com.feishu.complete_copy.json   清单模板
├── docs/                      README 配图与 AI 安装提示词
│   ├── banner.svg             顶部横幅
│   ├── architecture.svg       架构与数据流
│   ├── protocol-frame.svg     帧格式与调用时序
│   ├── ui-preview.svg         弹窗界面示意
│   ├── install-flow.svg       安装四步
│   ├── terminal-setup.svg     终端输出示例
│   ├── lark-auth.svg          授权流程
│   ├── troubleshoot-flow.svg  排错决策树
│   └── AI-SETUP.md            可粘给 AI 的提示词
├── tools/
│   └── make_icons.py          纯标准库生成 PNG 图标
├── AGENTS.md                  给 AI 的执行说明书
├── setup.py                   一键安装 / 卸载
└── LICENSE
```

## 开发

| 想改什么 | 改哪里 | 注意 |
|---|---|---|
| 弹窗文案与样式 | `extension/popup.html` / `popup.js` | 宽度固定 320px，别撑破弹窗 |
| 抽取逻辑 | `extension/background.js` 的 `readPage()` | 只读注入，不要往页面写东西 |
| 宿主行为 | `host/host.py` | 保持「4 字节长度 + JSON」不变，否则协议不兼容 |
| 图标配色 | `tools/make_icons.py` 顶部的 `BLUE` / `BLUE_DEEP` | 改完 `python tools/make_icons.py` 重新生成四个尺寸 |
| 配图 | `docs/*.svg` | 纯手写 SVG，无外部依赖，直接用编辑器改 |

## FAQ

| 问 | 答 |
|---|---|
| 需要飞书付费版吗 | 不需要，个人版也能建应用、写自己的文档库 |
| 会把文档发到第三方吗 | 不会，唯一的外部目标是飞书自己的 OpenAPI |
| 同事也能用吗 | 能，各自授权各自的账号，互不影响 |
| 为什么不用现成的「导出为 Word」 | 飞书自带导出受企业权限限制；本插件走你个人应用的身份，不受那份限制 |
| 会改原文档吗 | 不会，全程只读 |
| 支持团队空间吗 | 支持，落到授权者自己的「我的文档库」；要落到别处需改 `--parent-position` |

## 贡献

1. `extension/manifest.json` 的 `key` 不要动，动了所有人的扩展 ID 都会变
2. 不要在仓库里提交 token、cookie、`host_debug.log`
3. 新增能力请同时更新 `AGENTS.md`，让 AI 安装路径保持可用

## 许可

[MIT](LICENSE)
