#!/data/data/com.termux/files/usr/bin/bash
# Test server admin mvp789. Jalankan dari root proyek: ./tests/test_admin_server.sh
set -euo pipefail

cd "$(dirname "$0")/.."
PORT=$(( 20000 + RANDOM % 20000 ))
TOKEN="test-$$"

MVP789_ADMIN_PORT="$PORT" MVP789_ADMIN_TOKEN="$TOKEN" \
    MVP789_BIN="$(command -v mvp789)" \
    python3 server/admin_server.py >/dev/null 2>&1 &
PID=$!
trap 'kill "$PID" 2>/dev/null || true' EXIT

sleep 1

curl -fsS "localhost:$PORT/health" | grep -q '"ok": true'
echo "✓ /health"

code=$(curl -s -o /dev/null -w '%{http_code}' "localhost:$PORT/status")
[ "$code" = "401" ] && echo "✓ /status tanpa token = 401"

curl -fsS -H "Authorization: Bearer $TOKEN" "localhost:$PORT/status" \
    | grep -q 'com.mvp789.com2'
echo "✓ /status dengan token"

curl -fsS "localhost:$PORT/version?token=$TOKEN" >/dev/null
echo "✓ token via query"

echo "Semua test admin server lolos."
