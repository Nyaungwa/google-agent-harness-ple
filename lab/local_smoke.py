"""Local end-to-end test of the real harness, with no API key and no Docker.

It starts three things:
  1. A fake model server that speaks the Anthropic Messages API (streaming).
     Turn 1 it asks Pi to run a bash command. Turn 2 it says it is done.
  2. The real `serve.py` (so the real harness.py, taskbridge.py and Pi run).
  3. A fake evaluator that connects over WebSocket, sends one task, and
     answers exec / read_file / write_file against a local temp folder.

Pass means: Pi started, called the (fake) model, ran a tool inside the
"task container", and the harness sent `done`.

Run from the repo root (needs `npm ci` done first, and `pip install websockets`):
    python lab/local_smoke.py
"""
from __future__ import annotations

import asyncio
import base64
import json
import os
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import websockets

ROOT = Path(__file__).resolve().parent.parent
SERVE_PORT = 18765
MODEL_PORT = 18766
CALLS: list[str] = []


def sse(event: str, data: dict) -> bytes:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n".encode()


class FakeAnthropic(BaseHTTPRequestHandler):
    def log_message(self, *a):  # keep output quiet
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        CALLS.append(self.path)
        has_result = any(
            isinstance(m.get("content"), list) and any(b.get("type") == "tool_result" for b in m["content"])
            for m in body.get("messages", [])
        )
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        w = self.wfile.write
        w(sse("message_start", {"type": "message_start", "message": {
            "id": "msg_1", "type": "message", "role": "assistant", "model": body.get("model", "mock"),
            "content": [], "stop_reason": None, "usage": {"input_tokens": 50, "output_tokens": 1}}}))
        if not has_result:
            w(sse("content_block_start", {"type": "content_block_start", "index": 0,
                  "content_block": {"type": "tool_use", "id": "toolu_1", "name": "bash", "input": {}}}))
            cmd = {"command": "mkdir -p output && echo hello-from-mock-model > output/hello.txt && ls"}
            w(sse("content_block_delta", {"type": "content_block_delta", "index": 0,
                  "delta": {"type": "input_json_delta", "partial_json": json.dumps(cmd)}}))
            w(sse("content_block_stop", {"type": "content_block_stop", "index": 0}))
            stop = "tool_use"
        else:
            w(sse("content_block_start", {"type": "content_block_start", "index": 0,
                  "content_block": {"type": "text", "text": ""}}))
            w(sse("content_block_delta", {"type": "content_block_delta", "index": 0,
                  "delta": {"type": "text_delta", "text": "Wrote output/hello.txt."}}))
            w(sse("content_block_stop", {"type": "content_block_stop", "index": 0}))
            stop = "end_turn"
        w(sse("message_delta", {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None},
              "usage": {"output_tokens": 20}}))
        w(sse("message_stop", {"type": "message_stop"}))


async def evaluator(workdir: Path) -> dict:
    """Plays the evaluator's side of the protocol against a local folder."""
    result = {"execs": [], "usage": 0, "logs": 0, "final": None}
    for _ in range(60):  # wait for serve.py to bind
        try:
            ws = await websockets.connect(f"ws://127.0.0.1:{SERVE_PORT}")
            break
        except OSError:
            await asyncio.sleep(1)
    else:
        raise SystemExit("serve.py never started listening")
    await ws.send(json.dumps({
        "type": "task", "protocol": 1, "session": "local0001",
        "instruction": "Create output/hello.txt containing a greeting.",
        "workdir": str(workdir),
        "limits": {"agent_timeout_sec": 300, "exec_timeout_sec": 60,
                   "max_output_bytes": 100000, "max_write_bytes": 10000000},
        "mcp_servers": [],
    }))
    async for raw in ws:
        msg = json.loads(raw)
        t, rid = msg.get("type"), msg.get("id")
        if t == "exec":
            p = subprocess.run(["bash", "-c", msg["command"]], cwd=workdir, capture_output=True, text=True)
            result["execs"].append(msg["command"])
            await ws.send(json.dumps({"type": "result", "id": rid, "ok": True, "exit_code": p.returncode,
                                      "output": p.stdout + p.stderr, "truncated": False, "timed_out": False}))
        elif t == "read_file":
            data = (workdir / msg["path"]).read_bytes()
            await ws.send(json.dumps({"type": "result", "id": rid, "ok": True,
                                      "content_b64": base64.b64encode(data).decode(), "size": len(data), "truncated": False}))
        elif t == "write_file":
            path = workdir / msg["path"]
            path.parent.mkdir(parents=True, exist_ok=True)
            data = base64.b64decode(msg["content_b64"])
            with open(path, "ab" if msg.get("append") else "wb") as f:
                f.write(data)
            await ws.send(json.dumps({"type": "result", "id": rid, "ok": True, "size": len(data)}))
        elif t == "usage":
            result["usage"] += 1
        elif t == "log":
            result["logs"] += 1
        elif t in ("done", "error"):
            result["final"] = msg
            break
    await ws.close()
    return result


def main() -> int:
    srv = ThreadingHTTPServer(("127.0.0.1", MODEL_PORT), FakeAnthropic)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    home = Path(tempfile.mkdtemp(prefix="smoke-home-"))
    workdir = Path(tempfile.mkdtemp(prefix="smoke-task-"))
    env = dict(os.environ)
    env.update(
        PORT=str(SERVE_PORT), HOME=str(home), MODEL_API="google-cloud/claude-opus-5-5", MODEL_NAME="mock-model",
        ANTHROPIC_BASE_URL=f"http://127.0.0.1:{MODEL_PORT}", ANTHROPIC_API_KEY="fake",
        MODEL_BASE_URL=f"http://127.0.0.1:{MODEL_PORT}/v1", MODEL_API_KEY="fake",
        NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost",
    )
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env.pop(k, None)
    log = open(home / "serve.log", "w")
    server = subprocess.Popen([sys.executable, str(ROOT / "serve.py")], cwd=ROOT, env=env, stdout=log, stderr=log)
    try:
        res = asyncio.run(asyncio.wait_for(evaluator(workdir), 120))
    finally:
        server.terminate()
        server.wait(10)
        srv.shutdown()
    hello = workdir / "output" / "hello.txt"
    checks = {
        "fake model was called": len(CALLS) >= 2,
        "tool ran in task folder": hello.exists() and "hello-from-mock-model" in hello.read_text(),
        "harness sent done": bool(res["final"]) and res["final"].get("type") == "done",
        "usage reported": res["usage"] >= 1,
    }
    for name, ok in checks.items():
        print(("PASS  " if ok else "FAIL  ") + name)
    print("model calls:", len(CALLS), "| execs:", len(res["execs"]), "| final:", json.dumps(res["final"])[:200])
    if not all(checks.values()):
        print("--- serve.log tail ---")
        print((home / "serve.log").read_text()[-3000:])
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
