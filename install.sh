#!/data/data/com.termux/files/usr/bin/bash
# Installer mvp789 CLI.
# Pakai: ./install.sh   (atau PREFIX=/usr/local ./install.sh)
set -euo pipefail

cd "$(dirname "$0")"
PREFIX="${PREFIX:-/data/data/com.termux/files/usr}"

if [ ! -w "$PREFIX/bin" ]; then
    echo "Tidak bisa menulis ke $PREFIX/bin" >&2
    exit 1
fi

install -Dm755 bin/mvp789 "$PREFIX/bin/mvp789"
ln -sf mvp789 "$PREFIX/bin/m789"
mkdir -p "$PREFIX/share/mvp789"
cp completions/mvp789.bash "$PREFIX/share/mvp789/completions.bash"
install -Dm755 server/admin_server.py "$PREFIX/share/mvp789/admin_server.py"
install -Dm644 deploy/mvp789-admin.conf.example "$PREFIX/share/mvp789/mvp789-admin.conf.example"

echo "Terpasang: $PREFIX/bin/mvp789 (+ alias m789)"
echo "Autocomplete: eval \"\$(mvp789 completion bash)\"  # ke ~/.bashrc"
echo "Admin server: python3 $PREFIX/share/mvp789/admin_server.py"
