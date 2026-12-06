#!/data/data/com.termux/files/usr/bin/bash
# Smoke test mvp789 CLI. Jalankan dari root proyek: ./tests/smoke.sh
set -euo pipefail

cd "$(dirname "$0")/.."
CLI="bin/mvp789"
fail=0

t() { # t <deskripsi> <perintah...>
    local desc="$1"; shift
    if "$@" >/dev/null 2>&1; then
        printf '✓ %s\n' "$desc"
    else
        printf '✗ %s\n' "$desc"; fail=1
    fi
}

t "sintaks bash valid"        bash -n "$CLI"
t "help berjalan"            "$CLI" help
t "version berjalan"         "$CLI" version
t "completion berjalan"      "$CLI" completion bash
t "APK terdeteksi"           "$CLI" apk
t "JSON status valid"        bash -c "$CLI --json status | python3 -m json.tool"
t "JSON info valid"          bash -c "$CLI --json info | python3 -m json.tool"
t "doctor lolos"             "$CLI" doctor

exit "$fail"
