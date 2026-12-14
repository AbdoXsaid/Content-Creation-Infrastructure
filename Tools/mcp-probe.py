#!/usr/bin/env python3
"""mcp-probe.py — يتأكد إن سيرفر MCP بيرد فعلًا.

الاستخدام:
    python mcp-probe.py npx -y @upstash/context7-mcp
    python mcp-probe.py --call resolve-library-id '{"libraryName":"nextjs","query":"routing"}' npx -y @upstash/context7-mcp

بيعمل initialize ثم tools/list، وبيطبع عدد الأدوات وأسماءها.
كود الخروج 0 معناه السيرفر رد، و1 معناه فشل.
"""
import json
import subprocess
import sys
import threading
import time

WAIT = 25.0


def probe(cmd, call=None, wait=WAIT):
    p = subprocess.Popen(
        cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, bufsize=1,
    )

    def feed():
        p.stdin.write(json.dumps({
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "mcp-probe", "version": "1.0"}},
        }) + "\n")
        p.stdin.flush()
        time.sleep(2.0)
        p.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        p.stdin.flush()
        if call:
            p.stdin.write(json.dumps({
                "jsonrpc": "2.0", "id": 2, "method": "tools/call",
                "params": {"name": call[0], "arguments": json.loads(call[1])},
            }) + "\n")
        else:
            p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}) + "\n")
        p.stdin.flush()
        time.sleep(wait)
        try:
            p.stdin.close()
        except Exception:
            pass

    threading.Thread(target=feed, daemon=True).start()

    server, tools, call_out = None, None, None
    for line in p.stdout:
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("id") == 1:
            info = d.get("result", {}).get("serverInfo", {})
            server = info.get("name") or info.get("title")
        elif d.get("id") == 2:
            r = d.get("result") or {}
            if "tools" in r:
                tools = [t.get("name") for t in r["tools"]]
            else:
                call_out = json.dumps(r)[:400]
            break
    try:
        p.kill()
    except Exception:
        pass

    if server is None:
        return False, "مفيش رد على initialize"
    if tools is not None:
        return True, f"{server} · {len(tools)} أداة: {', '.join(tools[:6])}{'…' if len(tools) > 6 else ''}"
    if call_out is not None:
        return True, f"{server} · نتيجة الأداة: {call_out[:200]}"
    return False, f"{server} · مفيش رد على tools/list"


def main():
    args = sys.argv[1:]
    call = None
    if args and args[0] == "--call":
        call = (args[1], args[2])
        args = args[3:]
    if not args:
        print("usage: mcp-probe.py [--call TOOL JSON] CMD [ARGS...]", file=sys.stderr)
        return 2
    good, msg = probe(args, call)
    print(("PASS " if good else "FAIL ") + msg)
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
