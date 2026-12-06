# 飞书导出插件（Feishu Copy）

一个 Chrome / Edge 扩展 + 本地原生消息宿主（Native Messaging Host）。
在飞书文档页面点一下，把正文以 Markdown 保存到你自己的飞书「我的文档库」。

> 这是 0.17.0 的**社区重建版**：原定制包已丢失，按保留的后台接口契约重写。仅导出正文 Markdown，不保证原版图片/复杂排版逐处一致。

## 目录结构

```
extension/   浏览器扩展（MV3）
  manifest.json   # 含固定公钥，扩展 ID = ocpmmbngpdekpdpkjciggaebfddjlbca
  background.js   # 注入页面读取正文 + 连接本地宿主
  capture.js      # 图形捕获（预留）
  popup.html/js   # 弹窗 UI
host/        本地原生消息宿主
  host.py         # 协议 ping/prepare/graphic/finish，调用 lark-cli 建文档
  launch.cmd      # 启动脚本
  com.feishu.complete_copy.json  # 宿主清单（安装后由 setup.py 生成绝对路径）
setup.py     一键安装 / 卸载
```

## 前置依赖

- Windows + Python 3.10+（`python` 在 PATH 中）
- [lark-cli](https://github.com/larksuite/cli)（放到 `PATH`、项目 `bin/`、`host/bin/`，或设 `FEISHU_LARK_CLI` 指向 exe）

## 安装

```bat
python setup.py
```

脚本会：
1. 生成 `host/com.feishu.complete_copy.json`（写入本机绝对路径）
2. 在 HKCU 注册 Chrome 与 Edge 的 `com.feishu.complete_copy`

然后：

1. 浏览器打开 `chrome://extensions`（Edge 用 `edge://extensions`）
2. 开启「开发者模式」→「加载已解压的扩展程序」→ 选 `extension` 目录
3. 授权 lark-cli：`lark-cli config init --new`，按提示扫码
4. 打开你有阅读权限的飞书文档 → 点插件 → 导出

卸载：`python setup.py --uninstall`

## 排错

设 `FEISHU_HOST_DEBUG=1` 后重启浏览器，宿主会把诊断写到 `host/host_debug.log`。

| 报错 | 处理 |
|---|---|
| 未找到本地配套程序注册项 | 重跑 `python setup.py`，重启浏览器 |
| 配套程序连接失败 / forbidden | 确认扩展 ID 在 `allowed_origins` 中；用本仓库固定 key 时 ID 固定 |
| lark-cli 尚未配置 | 运行 `lark-cli config init --new` 扫码 |
| 未能读取页面正文 | 确认文档已完全加载且有阅读权限 |

## 许可

MIT
