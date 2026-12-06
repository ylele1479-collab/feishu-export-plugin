<div align="center">
  <img src="docs/banner.svg" alt="飞书导出插件" width="100%">
</div>

<h1 align="center">飞书导出插件</h1>

<p align="center">
把你有阅读权限的飞书文档，一键另存为一份属于你自己的飞书文档。
</p>

<p align="center">
  <img alt="Manifest V3" src="https://img.shields.io/badge/Manifest-V3-3370FF?style=flat-square&logo=googlechrome&logoColor=white">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="Platform" src="https://img.shields.io/badge/Platform-Windows-0078D4?style=flat-square&logo=windows&logoColor=white">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-2F9E52?style=flat-square">
  <img alt="Last commit" src="https://img.shields.io/github/last-commit/ylele1479-collab/feishu-export-plugin?style=flat-square">
</p>

<p align="center">
  <a href="#快速开始">快速开始</a> ·
  <a href="#工作原理">工作原理</a> ·
  <a href="#排错">排错</a> ·
  <a href="#许可">许可</a>
</p>

---

## 这是什么

一个 Chrome / Edge 扩展，加一个跑在本机的 Python 原生消息宿主（Native Messaging Host）。

在飞书文档页面点一下，正文会被抽出成 Markdown，交给本机的 `lark-cli`，
在你自己的「我的文档库」里新建一份同名文档，并把链接返回回来。

**它解决的事**：别人的文档只能看、不能带走；截图再 OCR 又丢失结构。
这个插件把「阅读权限」变成「一份可编辑的自己的副本」。

> [!NOTE]
> 这是 `0.17.0` 的**社区重建版**：原定制包已丢失，按保留的后台接口契约重写。
> 只导出正文 Markdown，**不保证**原版图片、多维表格、嵌入块的逐处还原。

## 界面

<div align="center">
  <img src="docs/ui-preview.svg" alt="工具栏弹窗界面示意" width="100%">
</div>

点地址栏右侧的扩展图标，看到的就是这个面板：状态、导出按钮、当前扩展 ID。
成功时状态框里直接出现新文档的链接。

## 工作原理

<div align="center">
  <img src="docs/architecture.svg" alt="架构与数据流向" width="100%">
</div>

| 环节 | 位置 | 职责 |
|---|---|---|
| 正文抽取 | 扩展 `background.js` | `chrome.scripting.executeScript` 注入只读函数，取 `title` / `innerText` |
| 进程间通信 | `chrome.runtime.connectNative` | 4 字节小端长度前缀 + UTF-8 JSON |
| 写操作 | 宿主 `host.py` | 调 `lark-cli docs +create --content -`，正文走 stdin |
| 凭据 | `lark-cli` 本地配置 | 令牌不进浏览器、不进扩展 storage |

浏览器侧全程**没有**飞书 OpenAPI 调用，也不存任何 secret。
扩展能做的只有「读当前页」「发消息」，落盘和出网都由本机进程完成。

## 快速开始

**前置**

- Windows（注册表走 `HKCU`，不需要管理员）
- Python 3.10+，`python` 在 `PATH` 中
- [lark-cli](https://github.com/larksuite/cli)：放 `PATH`、项目 `bin/`、`host/bin/`，或设 `FEISHU_LARK_CLI` 指向 exe

**三步装好**

```bat
git clone https://github.com/ylele1479-collab/feishu-export-plugin.git
cd feishu-export-plugin
python setup.py
```

`setup.py` 会生成宿主的绝对路径清单，并把 `com.feishu.complete_copy` 写进
`HKCU\Software\Google\Chrome\NativeMessagingHosts` 与
`HKCU\Software\Microsoft\Edge\NativeMessagingHosts`。

**加载扩展**

1. 打开 `chrome://extensions`（Edge 用 `edge://extensions`）
2. 打开右上角「开发者模式」
3. 「加载已解压的扩展程序」→ 选本仓库的 `extension` 目录
4. 确认显示的 ID 是 `ocpmmbngpdekpdpkjciggaebfddjlbca`

**授权 lark-cli**

```bash
lark-cli config init --new              # 建应用 + 扫码，首次用
lark-cli auth login --no-wait --json    # 需要重新登录时
```

应用需开通以下权限，否则创建文档会报「请求不合法」：

```
docx:document
drive:drive
docs:document:import
```

**导出**

打开一篇你有阅读权限的飞书文档 → 点插件图标 → 「导出 / 保存当前飞书文档」。

卸载注册表项：`python setup.py --uninstall`

## 目录结构

```
feishu-export-plugin/
├── extension/                 浏览器扩展（Manifest V3）
│   ├── manifest.json          固定公钥 → 三端 ID 一致
│   ├── background.js          注入页面取正文 / 连接原生宿主
│   ├── capture.js             图形捕获（预留，未启用）
│   ├── popup.html             弹窗 UI
│   ├── popup.js               状态轮询与按钮事件
│   └── icons/                 16 / 32 / 48 / 128 图标
├── host/                      本地原生消息宿主
│   ├── host.py                协议实现 + 调 lark-cli
│   ├── launch.cmd             由浏览器拉起的入口
│   └── com.feishu.complete_copy.json   清单模板
├── docs/                      README 配图（SVG 源码，可直接改）
├── tools/
│   └── make_icons.py          纯标准库生成 PNG 图标
├── setup.py                   一键安装 / 卸载
└── LICENSE
```

扩展使用了 `key` 字段固定 RSA 公钥，因此**无论装在 Chrome、Edge 还是第三方 Chromium
内核浏览器，扩展 ID 都是同一个**，宿主清单的 `allowed_origins` 只需写一次。

## 协议

宿主走 Chrome Native Messaging 标准的二进制帧：4 字节小端长度 + UTF-8 JSON。

| 操作 | 入参 | 返回 |
|---|---|---|
| `ping` | — | `{"ok": true}`，用于自检链路 |
| `prepare` | `url` / `title` / `content` | `{"ok": true, "destination_url": "..."}` |
| `graphic` | 图片数据（预留） | 占位 |
| `finish` | — | 收尾 |

宿主清单字段只支持 `name` / `description` / `path` / `type` / `allowed_origins`。
**不支持 `arguments`**——要带命令行参数，就得像 `launch.cmd` 这样包一层脚本。

## 排错

先开调试日志，再复现一次：

```bat
set FEISHU_HOST_DEBUG=1
```

重启浏览器，宿主会把每一步写到 `host/host_debug.log`。

| 现象 | 原因 | 处理 |
|---|---|---|
| Specified native messaging host not found | 注册表没写成功，或浏览器没重启 | 重跑 `python setup.py`，完全退出浏览器再开 |
| 配套程序连接失败 / Access to the specified native messaging host is forbidden | 扩展 ID 不在 `allowed_origins` | 用本仓库自带的 `key`，ID 固定为 `ocpmmbngpdekpdpkjciggaebfddjlbca` |
| 请求不合法 | 飞书应用未开通 `docx:document` 等权限 | 开放平台补权限后重新走 `auth login` |
| `--file is outside the built-in allowlist` | lark-cli 只允许 cwd / temp / files 三个根目录 | 本项目已改用 `--content -` 走 stdin，无需临时文件 |
| 未能读取页面正文 | 文档未加载完，或账号无阅读权限 | 等页面渲染完再点，确认自己能读到内容 |
| 弹窗显示旧状态 | service worker 被回收后状态丢失 | 点一下按钮重跑即可 |

## 已知限制

- 只导正文 Markdown：图片、附件、多维表格、画板、评论不会跟随
- 依赖 `lark-cli` 的账号态，换账号需重新授权
- 仅在 Windows 验证；macOS / Linux 需自行改写 `setup.py` 的注册表部分
- 图标由 `tools/make_icons.py` 生成，纯标准库，无 Pillow 依赖；改配色直接改脚本常量再跑一次

## 贡献

Issue 和 PR 都欢迎。改动请保持两点：

1. `extension/manifest.json` 的 `key` 不要动——动了所有人扩展 ID 都会变
2. 不要在仓库里提交任何 token、cookie、`host_debug.log`

## 许可

[MIT](LICENSE)
