#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The mvp789 CLI Authors
"""Monitor admin server mvp789.

- Cek /health tiap INTERVAL detik dan catat transisi UP/DOWN.
- Awasi log admin server untuk kemunculan ID target (default 2390650)
  dan catat setiap hit dengan timestamp.

Konfigurasi (variabel lingkungan):
  MVP789_ADMIN_URL        URL admin server (default http://127.0.0.1:8787)
  MVP789_MONITOR_TARGET   ID yang dipantau (default 2390650)
  MVP789_MONITOR_LOG      log sumber (default /var/log/supervisor/mvp789-admin.log)
  MVP789_MONITOR_STATE    file offset log (default /var/lib/mvp789-monitor/offset)
  MVP789_MONITOR_HITS     file hasil (default /var/lib/mvp789-monitor/hits.log)
  MVP789_MONITOR_INTERVAL interval detik (default 15)
"""

import os
import time
import urllib.request
from datetime import datetime, timezone

URL = os.environ.get("MVP789_ADMIN_URL", "http://127.0.0.1:8787").rstrip("/")
TARGET = os.environ.get("MVP789_MONITOR_TARGET", "2390650")
SRC = os.environ.get("MVP789_MONITOR_LOG", "/var/log/supervisor/mvp789-admin.log")
STATE = os.environ.get("MVP789_MONITOR_STATE", "/var/lib/mvp789-monitor/offset")
OUT = os.environ.get("MVP789_MONITOR_HITS", "/var/lib/mvp789-monitor/hits.log")
INTERVAL = int(os.environ.get("MVP789_MONITOR_INTERVAL", "15"))


def ts():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def record(kind, detail=""):
    line = f"{ts()} [{kind}] {detail}".rstrip()
    print(line, flush=True)
    try:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError as e:
        print(f"gagal menulis {OUT}: {e}", flush=True)


def health():
    try:
        with urllib.request.urlopen(URL + "/health", timeout=5) as r:
            return r.status == 200
    except Exception:
        return False


def scan_log():
    if not os.path.exists(SRC):
        return
    try:
        size = os.path.getsize(SRC)
        off = 0
        if os.path.exists(STATE):
            with open(STATE, encoding="utf-8") as f:
                off = int(f.read().strip() or 0)
        if size < off:  # log dirotasi
            off = 0
        if size == off:
            return
        with open(SRC, "rb") as f:
            f.seek(off)
            data = f.read(size - off)
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        with open(STATE, "w", encoding="utf-8") as f:
            f.write(str(size))
        for raw in data.decode("utf-8", "replace").splitlines():
            if TARGET in raw:
                record("HIT", raw[:300])
    except (OSError, ValueError) as e:
        record("ERR", f"baca log gagal: {e}")


def main():
    record("START", f"monitor {URL} target={TARGET} interval={INTERVAL}s")
    up = None
    while True:
        ok = health()
        if up is None or ok != up:
            record("UP" if ok else "DOWN", URL)
        up = ok
        scan_log()
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
