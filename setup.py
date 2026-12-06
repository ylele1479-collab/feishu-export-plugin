"""飞书导出插件 — 一键安装脚本（Windows）

用途：
  1. 根据当前目录生成 host/com.feishu.complete_copy.json（写入绝对路径）
  2. 在 HKCU 注册 Chrome / Edge 的 NativeMessagingHosts
  3. 打印下一步操作

用法：
  python setup.py            # 安装
  python setup.py --uninstall  # 卸载注册表项
"""
import json
import os
import sys

HOST_NAME = "com.feishu.complete_copy"
ROOT = os.path.dirname(os.path.abspath(__file__))
HOST_DIR = os.path.join(ROOT, "host")
MANIFEST = os.path.join(HOST_DIR, HOST_NAME + ".json")
LAUNCH = os.path.join(HOST_DIR, "launch.cmd")
EXT_ID = "ocpmmbngpdekpdpkjciggaebfddjlbca"

REG_PATHS = [
    (r"Software\Google\Chrome\NativeMessagingHosts", HOST_NAME),
    (r"Software\Microsoft\Edge\NativeMessagingHosts", HOST_NAME),
]


def write_manifest():
    data = {
        "name": HOST_NAME,
        "description": "Feishu Complete Copy Native Messaging Host",
        "path": LAUNCH,
        "type": "stdio",
        "allowed_origins": ["chrome-extension://{}/".format(EXT_ID)],
    }
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[OK] 已生成 {}".format(MANIFEST))


def register():
    try:
        import winreg
    except ImportError:
        print("[WARN] 非 Windows，跳过注册表注册")
        return
    for path, name in REG_PATHS:
        winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_SET_VALUE)
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, name, 0, winreg.REG_SZ, MANIFEST)
        print("[OK] 已注册 {}".format(path))


def unregister():
    try:
        import winreg
    except ImportError:
        return
    for path, name in REG_PATHS:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_SET_VALUE) as k:
                winreg.DeleteValue(k, name)
            print("[OK] 已移除 {}".format(path))
        except FileNotFoundError:
            pass


def main():
    if "--uninstall" in sys.argv:
        unregister()
        return
    if not os.path.isfile(LAUNCH):
        print("[ERROR] 找不到 {}".format(LAUNCH))
        sys.exit(1)
    write_manifest()
    register()
    print("""
下一步：
  1. Chrome/Edge 地址栏打开 chrome://extensions 或 edge://extensions
  2. 打开「开发者模式」→「加载已解压的扩展程序」→ 选 extension 目录
  3. 安装并配置 lark-cli：
       pip install lark-cli        # 或按官方方式安装
       lark-cli config init --new  # 扫码授权
  4. 打开有阅读权限的飞书文档 → 点插件 → 导出
""")


if __name__ == "__main__":
    main()
