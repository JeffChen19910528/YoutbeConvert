import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
import sys

def _ensure_pkg(pkg, import_name=None):
    """執行檔模式下略過自動安裝（套件已打包進去）"""
    if getattr(sys, "frozen", False):
        return
    try:
        __import__(import_name or pkg)
    except ImportError:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

_ensure_pkg("yt-dlp", "yt_dlp")
_ensure_pkg("imageio-ffmpeg", "imageio_ffmpeg")

import yt_dlp
import imageio_ffmpeg


def _get_ffmpeg_path() -> str:
    """
    取得 ffmpeg 執行檔路徑。
    - 一般模式：由 imageio-ffmpeg 套件提供
    - PyInstaller 凍結模式：從打包進去的 _internal 目錄讀取
    """
    if getattr(sys, "frozen", False):
        base = sys._MEIPASS
        binaries_dir = os.path.join(base, "imageio_ffmpeg", "binaries")
        for f in os.listdir(binaries_dir):
            if f.startswith("ffmpeg") and not f.endswith((".md", ".py")):
                return os.path.join(binaries_dir, f)
    return imageio_ffmpeg.get_ffmpeg_exe()


FFMPEG_PATH = _get_ffmpeg_path()


# ── 顏色主題 ─────────────────────────────────────────────
BG        = "#1e1e2e"
SURFACE   = "#2a2a3d"
ACCENT    = "#7c6af7"
ACCENT_HV = "#9b8dff"
TEXT      = "#e0e0f0"
SUBTEXT   = "#9090aa"
SUCCESS   = "#50fa7b"
ERROR     = "#ff5555"
# ─────────────────────────────────────────────────────────


class YoutubeConverterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("YouTube 影片下載器")
        self.geometry("680x500")
        self.resizable(False, False)
        self.configure(bg=BG)

        self._download_thread = None
        self._output_dir = os.path.expanduser("~/Downloads")

        self._build_ui()

    # ── UI 建構 ───────────────────────────────────────────

    def _build_ui(self):
        pad = dict(padx=24, pady=8)

        # 標題
        tk.Label(self, text="YouTube 影片下載器", font=("Segoe UI", 18, "bold"),
                 bg=BG, fg=ACCENT).pack(pady=(28, 4))
        tk.Label(self, text="支援 YouTube、YouTube Music 等平台",
                 font=("Segoe UI", 9), bg=BG, fg=SUBTEXT).pack(pady=(0, 20))

        # ── URL 輸入 ──
        self._section("影片網址")
        url_frame = tk.Frame(self, bg=BG)
        url_frame.pack(fill="x", padx=24, pady=(4, 0))

        self.url_var = tk.StringVar()
        self.url_entry = tk.Entry(url_frame, textvariable=self.url_var,
                                  font=("Segoe UI", 11), bg=SURFACE, fg=TEXT,
                                  insertbackground=TEXT, relief="flat",
                                  bd=0, highlightthickness=2,
                                  highlightcolor=ACCENT,
                                  highlightbackground=SURFACE)
        self.url_entry.pack(side="left", fill="x", expand=True, ipady=8, ipadx=8)

        tk.Button(url_frame, text="貼上", command=self._paste_url,
                  bg=ACCENT, fg="white", font=("Segoe UI", 9, "bold"),
                  relief="flat", bd=0, padx=14, pady=6, cursor="hand2",
                  activebackground=ACCENT_HV, activeforeground="white"
                  ).pack(side="left", padx=(8, 0))

        # ── 格式 / 畫質 ──
        opts_frame = tk.Frame(self, bg=BG)
        opts_frame.pack(fill="x", padx=24, pady=(18, 0))

        # 格式
        fmt_col = tk.Frame(opts_frame, bg=BG)
        fmt_col.pack(side="left", fill="x", expand=True)
        tk.Label(fmt_col, text="格式", font=("Segoe UI", 9, "bold"),
                 bg=BG, fg=SUBTEXT).pack(anchor="w")
        self.fmt_var = tk.StringVar(value="MP4（影片）")
        fmt_box = ttk.Combobox(fmt_col, textvariable=self.fmt_var,
                               values=["MP4（影片）", "MP3（純音訊）", "MKV（最高畫質）"],
                               state="readonly", font=("Segoe UI", 10), width=18)
        fmt_box.pack(anchor="w", pady=(4, 0))
        fmt_box.bind("<<ComboboxSelected>>", self._on_format_change)

        # 畫質
        qual_col = tk.Frame(opts_frame, bg=BG)
        qual_col.pack(side="left", fill="x", expand=True, padx=(24, 0))
        tk.Label(qual_col, text="畫質", font=("Segoe UI", 9, "bold"),
                 bg=BG, fg=SUBTEXT).pack(anchor="w")
        self.qual_var = tk.StringVar(value="最高畫質")
        self.qual_box = ttk.Combobox(qual_col, textvariable=self.qual_var,
                                     values=["最高畫質", "1080p", "720p", "480p", "360p"],
                                     state="readonly", font=("Segoe UI", 10), width=14)
        self.qual_box.pack(anchor="w", pady=(4, 0))

        # ── 儲存資料夾 ──
        tk.Frame(self, bg=BG, height=1).pack(fill="x", padx=24, pady=(18, 0))
        self._section("儲存位置")
        dir_frame = tk.Frame(self, bg=BG)
        dir_frame.pack(fill="x", padx=24, pady=(4, 0))

        self.dir_label = tk.Label(dir_frame, text=self._output_dir,
                                  font=("Segoe UI", 9), bg=SURFACE, fg=TEXT,
                                  anchor="w", padx=8, pady=6)
        self.dir_label.pack(side="left", fill="x", expand=True)

        tk.Button(dir_frame, text="選擇資料夾", command=self._choose_dir,
                  bg=SURFACE, fg=TEXT, font=("Segoe UI", 9),
                  relief="flat", bd=0, padx=12, pady=6, cursor="hand2",
                  activebackground=ACCENT, activeforeground="white"
                  ).pack(side="left", padx=(8, 0))

        # ── 下載按鈕 ──
        self.dl_btn = tk.Button(self, text="⬇  開始下載",
                                command=self._start_download,
                                bg=ACCENT, fg="white",
                                font=("Segoe UI", 12, "bold"),
                                relief="flat", bd=0, pady=12, cursor="hand2",
                                activebackground=ACCENT_HV, activeforeground="white")
        self.dl_btn.pack(fill="x", padx=24, pady=(22, 0))

        # ── 進度條 ──
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Custom.Horizontal.TProgressbar",
                        troughcolor=SURFACE, background=ACCENT,
                        thickness=8, borderwidth=0)

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(self, variable=self.progress_var,
                                            maximum=100,
                                            style="Custom.Horizontal.TProgressbar")
        self.progress_bar.pack(fill="x", padx=24, pady=(14, 0))

        # ── 狀態文字 ──
        self.status_var = tk.StringVar(value="準備就緒")
        tk.Label(self, textvariable=self.status_var,
                 font=("Segoe UI", 9), bg=BG, fg=SUBTEXT).pack(pady=(8, 0))

    def _section(self, title: str):
        tk.Label(self, text=title, font=("Segoe UI", 9, "bold"),
                 bg=BG, fg=SUBTEXT).pack(anchor="w", padx=24)

    # ── 事件處理 ─────────────────────────────────────────

    def _paste_url(self):
        try:
            text = self.clipboard_get()
            self.url_var.set(text.strip())
        except tk.TclError:
            pass

    def _on_format_change(self, _event=None):
        fmt = self.fmt_var.get()
        if "MP3" in fmt:
            self.qual_box.config(state="disabled")
            self.qual_var.set("—")
        else:
            self.qual_box.config(state="readonly")
            self.qual_var.set("最高畫質")

    def _choose_dir(self):
        d = filedialog.askdirectory(initialdir=self._output_dir)
        if d:
            self._output_dir = d
            self.dir_label.config(text=d)

    def _start_download(self):
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("提示", "請輸入影片網址")
            return
        if self._download_thread and self._download_thread.is_alive():
            messagebox.showinfo("提示", "下載中，請稍候...")
            return

        self.dl_btn.config(state="disabled", text="下載中...")
        self.progress_var.set(0)
        self._set_status("正在取得影片資訊...", SUBTEXT)

        self._download_thread = threading.Thread(
            target=self._download, args=(url,), daemon=True)
        self._download_thread.start()

    # ── 下載核心 ─────────────────────────────────────────

    def _build_ydl_opts(self) -> dict:
        fmt = self.fmt_var.get()
        qual = self.qual_var.get()

        if "MP3" in fmt:
            return {
                "format": "bestaudio/best",
                "outtmpl": os.path.join(self._output_dir, "%(title)s.%(ext)s"),
                "ffmpeg_location": FFMPEG_PATH,
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }],
                "progress_hooks": [self._progress_hook],
            }

        if "MKV" in fmt:
            fmt_str = "bestvideo+bestaudio/best"
            merge_fmt = "mkv"
        else:
            # MP4
            quality_map = {
                "最高畫質": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best",
                "1080p": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]",
                "720p":  "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720]",
                "480p":  "bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/best[height<=480]",
                "360p":  "bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/best[height<=360]",
            }
            fmt_str = quality_map.get(qual, quality_map["最高畫質"])
            merge_fmt = "mp4"

        return {
            "format": fmt_str,
            "outtmpl": os.path.join(self._output_dir, "%(title)s.%(ext)s"),
            "ffmpeg_location": FFMPEG_PATH,
            "merge_output_format": merge_fmt,
            "progress_hooks": [self._progress_hook],
        }

    def _download(self, url: str):
        try:
            opts = self._build_ydl_opts()
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
            self.after(0, self._on_success)
        except yt_dlp.utils.DownloadError as e:
            self.after(0, self._on_error, str(e))
        except Exception as e:
            self.after(0, self._on_error, str(e))

    def _progress_hook(self, d: dict):
        status = d.get("status")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate", 0)
            downloaded = d.get("downloaded_bytes", 0)
            speed = d.get("_speed_str", "")
            eta = d.get("_eta_str", "")
            if total:
                pct = downloaded / total * 100
                self.after(0, self.progress_var.set, pct)
            info = f"下載中... {d.get('_percent_str', '').strip()}  速度：{speed}  剩餘：{eta}"
            self.after(0, self._set_status, info, SUBTEXT)
        elif status == "finished":
            self.after(0, self.progress_var.set, 100)
            self.after(0, self._set_status, "後處理中（合併 / 轉換）...", SUBTEXT)

    def _on_success(self):
        self._set_status(f"下載完成！檔案已儲存至：{self._output_dir}", SUCCESS)
        self.dl_btn.config(state="normal", text="⬇  開始下載")
        messagebox.showinfo("完成", f"下載成功！\n儲存位置：{self._output_dir}")

    def _on_error(self, msg: str):
        short = msg.split("\n")[0][:120]
        self._set_status(f"錯誤：{short}", ERROR)
        self.dl_btn.config(state="normal", text="⬇  開始下載")
        messagebox.showerror("下載失敗", f"發生錯誤：\n{short}\n\n請確認網址正確，且已安裝 ffmpeg。")

    def _set_status(self, text: str, color: str = SUBTEXT):
        self.status_var.set(text)
        for w in self.winfo_children():
            if isinstance(w, tk.Label) and w.cget("textvariable") == str(self.status_var):
                w.config(fg=color)
                break


if __name__ == "__main__":
    app = YoutubeConverterApp()
    app.mainloop()
