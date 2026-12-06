import json
import os
import shutil
import struct
import subprocess
import sys
import uuid
from datetime import datetime

HOST_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(HOST_DIR)
LOG_PATH = os.path.join(HOST_DIR, "host_debug.log")
JOBS = {}
DEBUG = os.environ.get("FEISHU_HOST_DEBUG", "").lower() in ("1", "true", "yes")


def log(text):
    if not DEBUG:
        return
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write("[{}] {}\n".format(datetime.now().strftime("%Y-%m-%d %H:%M:%S"), text))
    except Exception:
        pass


def find_lark_cli():
    """Find lark-cli: env override > local bin > PATH."""
    candidates = [
        os.environ.get("FEISHU_LARK_CLI", ""),
        os.path.join(HOST_DIR, "bin", "lark-cli.exe" if os.name == "nt" else "lark-cli"),
        os.path.join(ROOT_DIR, "bin", "lark-cli.exe" if os.name == "nt" else "lark-cli"),
    ]
    for p in candidates:
        if p and os.path.isfile(p):
            return p
    return shutil.which("lark-cli")


def read_msg():
    raw_len = sys.stdin.buffer.read(4)
    if not raw_len or len(raw_len) < 4:
        return None
    msg_len = struct.unpack("<I", raw_len)[0]
    data = sys.stdin.buffer.read(msg_len)
    return json.loads(data.decode("utf-8"))


def send_msg(obj):
    encoded = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    sys.stdout.buffer.write(struct.pack("<I", len(encoded)))
    sys.stdout.buffer.write(encoded)
    sys.stdout.buffer.flush()


def extract_url(obj):
    if isinstance(obj, dict):
        for key in ("url", "document_url", "share_url", "link", "obj_url"):
            v = obj.get(key)
            if isinstance(v, str) and v.startswith(("http://", "https://")):
                return v
        for v in obj.values():
            found = extract_url(v)
            if found:
                return found
    elif isinstance(obj, list):
        for v in obj:
            found = extract_url(v)
            if found:
                return found
    return None


def cli_error_text(proc):
    text = (proc.stderr or "") + "\n" + (proc.stdout or "")
    text = " | ".join(line.strip() for line in text.splitlines() if line.strip())
    if "not_configured" in text or "not configured" in text.lower():
        return "lark-cli 未配置。请先运行 lark-cli config init --new 并完成扫码授权。"
    return text[:600] or "lark-cli 调用失败"


def handle(msg):
    req_id = msg.get("id")
    op = msg.get("op")
    args = msg.get("args") or {}
    cli = find_lark_cli()

    log("op={} id={}".format(op, req_id))

    if op == "ping":
        return {
            "id": req_id,
            "ok": True,
            "data": {
                "version": "0.17.0",
                "cli_available": bool(cli),
                "cli_path": cli or "",
                "host_file": __file__,
                "features": [
                    "attachment_source_preview",
                    "registered_host_identity",
                    "deferred_graphics",
                ],
            },
        }

    if not cli:
        return {
            "id": req_id,
            "ok": False,
            "error": "未找到 lark-cli。请安装后放到 host/bin/、加入 PATH，或设置环境变量 FEISHU_LARK_CLI。",
        }

    if op == "prepare":
        job = str(uuid.uuid4())
        url = args.get("url", "")
        title = (args.get("title") or "飞书文档导出").strip()[:150]
        content = args.get("content") or ""
        if not content.strip():
            return {
                "id": req_id,
                "ok": False,
                "error": "未能读取页面正文。请确认飞书文档已完全加载、你有阅读权限，然后重试。",
            }

        body = "来源：{}\n\n{}".format(url, content)
        cmd = [
            cli,
            "docs",
            "+create",
            "--doc-format",
            "markdown",
            "--title",
            title,
            "--parent-position",
            "my_library",
            "--content",
            "-",
        ]
        try:
            proc = subprocess.run(
                cmd,
                input=body,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=180,
            )
        except Exception as exc:
            return {"id": req_id, "ok": False, "error": "调用 lark-cli 失败：{}".format(exc)}

        payload = None
        try:
            payload = json.loads(proc.stdout)
        except Exception:
            pass

        api_error = payload.get("error") if isinstance(payload, dict) else None
        if proc.returncode != 0 or api_error:
            return {"id": req_id, "ok": False, "error": cli_error_text(proc)}

        destination_url = extract_url(payload) or ""
        JOBS[job] = {
            "url": url,
            "title": title,
            "destination_url": destination_url,
        }
        return {
            "id": req_id,
            "ok": True,
            "data": {
                "job": job,
                "url": url,
                "anchors": [],
                "graphics": [],
                "source": {"graphics": 0},
                "destination_url": destination_url,
            },
        }

    if op == "graphic":
        return {"id": req_id, "ok": True, "data": {"saved": True}}

    if op == "finish":
        job = args.get("job", "")
        info = JOBS.pop(job, {})
        destination_url = info.get("destination_url", "")
        message = "已保存到我的文档库。"
        if destination_url:
            message += " " + destination_url
        return {
            "id": req_id,
            "ok": True,
            "data": {
                "passed": True,
                "message": message,
                "destination_url": destination_url,
            },
        }

    return {"id": req_id, "ok": False, "error": "未知操作: {}".format(op)}


def main():
    log("HOST STARTED pid={} exe={}".format(os.getpid(), sys.executable))
    while True:
        msg = read_msg()
        if msg is None:
            break
        try:
            resp = handle(msg)
        except Exception as exc:
            log("HANDLE ERROR: {}".format(repr(exc)))
            resp = {"id": msg.get("id"), "ok": False, "error": str(exc)}
        send_msg(resp)


if __name__ == "__main__":
    main()
