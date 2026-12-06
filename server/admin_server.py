#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The mvp789 CLI Authors
"""mvp789 admin server lokal.

Server HTTP kecil untuk mengelola aplikasi MVP789 dari browser atau curl
di perangkat yang sama. Hanya bind ke 127.0.0.1 (loopback).

Konfigurasi (variabel lingkungan):
  MVP789_ADMIN_HOST     alamat bind          (default 127.0.0.1)
  MVP789_ADMIN_PORT     port               (default 8787)
  MVP789_ADMIN_TOKEN    token akses opsional (Bearer / ?token=)
  MVP789_BIN            path skrip CLI      (default: cari di PATH)
  MVP789_ADMIN_TIMEOUT  timeout perintah    (default 60 detik)
"""

import hmac
import json
import os
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HOST = os.environ.get("MVP789_ADMIN_HOST", "127.0.0.1")
PORT = int(os.environ.get("MVP789_ADMIN_PORT", "8787"))
TOKEN = os.environ.get("MVP789_ADMIN_TOKEN", "")
CLI = os.environ.get("MVP789_BIN", "mvp789")
TIMEOUT = int(os.environ.get("MVP789_ADMIN_TIMEOUT", "60"))
VERSION = "1.0.0"

GET_CMDS = {
    "/status": ["status"],
    "/info": ["info"],
    "/doctor": ["doctor"],
    "/version": ["version"],
    "/apk": ["apk"],
}
POST_CMDS = {
    "/start": ["start"],
    "/background": ["background"],
    "/restart": ["restart"],
    "/update": ["update"],
    "/install": ["install"],
    "/settings": ["settings"],
    "/uninstall": ["uninstall"],
}

INDEX_HTML = """<!doctype html>
<html lang="id"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MVP789 Admin</title>
<style>
body{font-family:monospace;margin:1rem;background:#121212;color:#eee}
button{margin:.2rem;padding:.5rem .9rem;border-radius:.4rem;border:1px solid #555;background:#222;color:#eee}
button:active{background:#444}
input{width:100%;padding:.45rem;background:#000;color:#eee;border:1px solid #444}
pre{white-space:pre-wrap;background:#000;padding:.6rem;border:1px solid #333;min-height:8rem}
h1{font-size:1.1rem}
</style></head><body>
<h1>MVP789 Admin <small id="ver"></small></h1>
<p><input id="tok" placeholder="admin token (kosongkan jika tidak diset)"></p>
<p>
<button onclick="go('/status')">status</button>
<button onclick="go('/info')">info</button>
<button onclick="go('/doctor')">doctor</button>
<button onclick="go('/logs?n=50')">logs</button>
<button onclick="post('/start')">start</button>
<button onclick="post('/background')">home</button>
<button onclick="post('/restart')">restart</button>
<button onclick="post('/update')">update</button>
</p>
<pre id="out">siap.</pre>
<script>
const tok = () => document.getElementById('tok').value.trim();
const hdr = () => tok() ? {Authorization: 'Bearer ' + tok()} : {};
const out = document.getElementById('out');
const show = j => out.textContent = JSON.stringify(j, null, 2);
async function go(u){ const r = await fetch(u, {headers: hdr()}); show(await r.json()); }
async function post(u){ const r = await fetch(u, {method:'POST', headers: hdr()}); show(await r.json()); }
fetch('/health').then(r => r.json()).then(j => document.getElementById('ver').textContent = 'v' + j.version);
</script>
</body></html>
"""


def run_cli(args):
    cmd = ["mvp789", *args]
    try:
        p = subprocess.run(
            [CLI, *args], capture_output=True, text=True, timeout=TIMEOUT
        )
        return {"cmd": " ".join(cmd), "code": p.returncode,
                "stdout": p.stdout, "stderr": p.stderr}
    except FileNotFoundError:
        return {"cmd": " ".join(cmd), "code": 127,
                "stdout": "", "stderr": f"CLI tidak ditemukan: {CLI}"}
    except subprocess.TimeoutExpired:
        return {"cmd": " ".join(cmd), "code": 124,
                "stdout": "", "stderr": f"timeout {TIMEOUT}s"}


class Handler(BaseHTTPRequestHandler):
    server_version = "mvp789-admin/" + VERSION

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args), flush=True)

    # ---------- util ----------
    def _authorized(self, qs):
        if not TOKEN:
            return True
        hdr = self.headers.get("Authorization", "")
        if hdr.startswith("Bearer ") and hmac.compare_digest(hdr[7:], TOKEN):
            return True
        tok = (qs.get("token") or [""])[0]
        return bool(tok) and hmac.compare_digest(tok, TOKEN)

    def _send(self, code, body, ctype="application/json"):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _json(self, code, obj):
        self._send(code, json.dumps(obj, ensure_ascii=False))

    def _route(self, method):
        u = urlparse(self.path)
        qs = parse_qs(u.query)
        path = u.path
        if path == "/health":
            return self._json(200, {"ok": True, "version": VERSION})
        if path == "/" and method == "GET":
            return self._send(200, INDEX_HTML, "text/html")
        if not self._authorized(qs):
            return self._json(401, {"error": "token salah atau tidak ada"})
        if method == "GET":
            if path in GET_CMDS:
                return self._json(200, run_cli(GET_CMDS[path]))
            if path == "/logs":
                n = (qs.get("n") or ["50"])[0]
                if not n.isdigit():
                    return self._json(400, {"error": "n harus angka"})
                return self._json(200, run_cli(["logs", n]))
        else:
            if path in POST_CMDS:
                return self._json(200, run_cli(POST_CMDS[path]))
        return self._json(404, {"error": "rute tidak dikenal", "path": path})

    def do_GET(self):
        self._route("GET")

    def do_POST(self):
        self._route("POST")


def main():
    if HOST not in ("127.0.0.1", "localhost", "::1"):
        print(f"PERINGATAN: bind ke {HOST}, bukan loopback!", flush=True)
    if not TOKEN:
        print("PERINGATAN: MVP789_ADMIN_TOKEN kosong; server terbuka untuk "
              "semua aplikasi di perangkat.", flush=True)
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"mvp789-admin v{VERSION} listening on http://{HOST}:{PORT}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
