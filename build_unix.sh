#!/bin/bash
# YouTube 下載器 — macOS / Linux 打包腳本
# 用法：bash build_unix.sh

set -e
# 一定要先切到腳本所在目錄，下面的 rm -rf 才不會刪到別處的 dist／build
cd "$(dirname "$0")"

echo "===================================="
echo " YouTube 下載器 — 打包工具 (Unix)"
echo "===================================="
echo

# 偵測 Python
if command -v python3 &>/dev/null; then
    PY="python3"
elif command -v python &>/dev/null; then
    PY="python"
else
    echo "找不到 Python，請先安裝 Python 3.10+"
    exit 1
fi

echo "使用 Python：$($PY --version)"
echo

echo "[1/3] 安裝套件..."
[ -x .venv/bin/python ] || $PY -m venv .venv
.venv/bin/python -m pip install -q -U -r requirements.txt pyinstaller

echo "[2/3] 清除舊版本..."
rm -rf dist build

# 打包設定全部在 app.spec（使用 spec 檔時 PyInstaller 不接受 --onefile 等參數）
echo "[3/3] 開始打包..."
.venv/bin/python -m PyInstaller app.spec

echo
echo "===================================="
echo " 打包完成！執行檔：dist/YouTube下載器"
echo "===================================="
