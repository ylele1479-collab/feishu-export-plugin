# 把这句交给 AI，让它替你装

复制下面整段，粘给任何能操作本机命令行的 AI 助手（Claude Code、Codex、Cursor、WorkBuddy 等）。
它会按 [AGENTS.md](../AGENTS.md) 的步骤装好插件、跑一次自检、把结果回报给你。

---

```text
请在这台 Windows 机器上安装并验证一个 Chrome/Edge 扩展：
https://github.com/ylele1479-collab/feishu-export-plugin

背景：这是一个「飞书文档另存为我的文档」的插件，由浏览器扩展 + Python 原生消息宿主组成。
它需要 Chrome Native Messaging，注册表写在 HKCU，不需要管理员权限。

请按仓库里的 AGENTS.md 执行，具体做到：

1. 检查环境：Windows 版本、python --version（需 3.10+）、lark-cli 是否可用、有无 Chrome 或 Edge。
   缺什么先告诉我，不要擅自下载大文件或装系统级软件。

2. clone 仓库到 D 盘（不要放 C 盘），cd 进目录，运行 python setup.py，
   确认输出里有三条 [OK]：生成宿主清单、注册 Chrome、注册 Edge。

3. 用一个小脚本向 host/host.py 的 stdin 发送一帧 ping，
   验证返回 {"ok": true}；再发一次 prepare（标题「AI 自检文档」、正文一句话），
   拿到返回的 docx 链接给我。

4. 需要我本人操作的步骤（加载扩展、飞书扫码授权），请把原始链接和精确点击路径发给我，
   不要代替我点。

5. 全部完成后，一句话告诉我：扩展 ID 是多少、自检文档链接是多少、日常怎么用。
   如果中途失败，直接说卡在哪一步、报错原文是什么，不要自己编结论。

注意：不要改 extension/manifest.json 里的 key 字段；不要把任何 token、cookie、
host_debug.log 写进仓库或提交。
```

---

## 为什么要这么写

| 要求 | 目的 |
|---|---|
| 指定 AGENTS.md | 让 AI 读结构化的步骤，而不是自由发挥 |
| 环境检查先做 | 避免它在缺 Python 的机器上乱装东西 |
| 要求回报三条 [OK] | 把「装好了」变成可核对的证据 |
| 要求 ping 自检 | 不依赖 GUI，就能验证宿主链路是通的 |
| 明确人工步骤 | 加载扩展和扫码授权涉及账号，AI 不该代做 |
| 禁止改 key | 改了扩展 ID 就变，宿主清单全部失配 |

## 装完长什么样

- 地址栏右侧多一个蓝色文档图标
- 点开显示「就绪」，底下是扩展 ID `ocpmmbngpdekpdpkjciggaebfddjlbca`
- 打开任意有阅读权限的飞书文档，点「导出 / 保存当前飞书文档」
- 几秒后状态框里出现新文档链接，点开就是一份自己的副本

细节与排错见 [README.md](../README.md)。
