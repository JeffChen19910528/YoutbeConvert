#!/bin/bash
# YouTube 下載器 — macOS / Linux 打包腳本
# 用法：bash build_unix.sh

set -e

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

# 確認套件
echo "[1/3] 安裝套件..."
$PY -m pip install yt-dlp imageio-ffmpeg pyinstaller -q

# 清除舊版本
echo "[2/3] 清除舊版本..."
rm -rf dist build

# 打包
echo "[3/3] 開始打包..."

# macOS 打包為 .app
if [[ "$OSTYPE" == "darwin"* ]]; then
    $PY -m PyInstaller app.spec \
        --name "YouTube下載器" \
        --windowed \
        --onefile \
        --collect-all imageio_ffmpeg
    echo
    echo "===================================="
    echo " 打包完成！"
    echo " 執行檔：dist/YouTube下載器"
    echo " (macOS 可另用 --windowed 產生 .app)"
    echo "===================================="
else
    # Linux
    $PY -m PyInstaller app.spec \
        --name "YouTube下載器" \
        --onefile \
        --collect-all imageio_ffmpeg
    echo
    echo "===================================="
    echo " 打包完成！"
    echo " 執行檔：dist/YouTube下載器"
    echo "===================================="
fi
