# -*- mode: python ; coding: utf-8 -*-
#
# PyInstaller spec 檔 — YouTube 影片下載器
# 建置指令：pyinstaller app.spec

import os
import imageio_ffmpeg

# 取得 ffmpeg 二進位檔所在目錄
ffmpeg_exe   = imageio_ffmpeg.get_ffmpeg_exe()
ffmpeg_dir   = os.path.dirname(ffmpeg_exe)

# 將整個 imageio_ffmpeg/binaries 目錄打包進去
datas = [
    (ffmpeg_dir, os.path.join("imageio_ffmpeg", "binaries")),
]

a = Analysis(
    ["app.py"],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[
        "yt_dlp",
        "yt_dlp.extractor",
        "imageio_ffmpeg",
        "ytdownloader",
        "ytdownloader.main",
        "ytdownloader.ui",
        "ytdownloader.downloader",
        "ytdownloader.job",
        "ytdownloader.validation",
        "ytdownloader.ffmpeg_utils",
        "ytdownloader.constants",
        "ytdownloader.theme",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="YouTube下載器",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,           # UPX 壓縮容易觸發防毒誤判
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,       # 不顯示黑色命令視窗
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon="icon.ico",   # 取消註解並放入 icon.ico 可自訂圖示
)
