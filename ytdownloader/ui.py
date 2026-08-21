"""Tkinter 圖形介面。"""

import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from . import theme
from .constants import (
    APP_TITLE,
    FORMAT_MP3,
    FORMAT_OPTIONS,
    QUALITY_BEST,
    QUALITY_DISABLED,
    QUALITY_OPTIONS,
)
from .downloader import VideoDownloader


class YoutubeConverterApp(tk.Tk):
    def __init__(self, downloader: VideoDownloader):
        super().__init__()
        self._downloader = downloader

        self.title(APP_TITLE)
        self.geometry("680x500")
        self.resizable(False, False)
        self.configure(bg=theme.BG)

        self._download_thread: threading.Thread | None = None
        self._output_dir = os.path.expanduser("~/Downloads")

        self._build_ui()

    # ── UI 建構 ───────────────────────────────────────────

    def _build_ui(self):
        tk.Label(self, text=APP_TITLE, font=("Segoe UI", 18, "bold"),
                 bg=theme.BG, fg=theme.ACCENT).pack(pady=(28, 4))
        tk.Label(self, text="支援 YouTube、YouTube Music 等平台",
                 font=("Segoe UI", 9), bg=theme.BG, fg=theme.SUBTEXT).pack(pady=(0, 20))

        self._build_url_section()
        self._build_options_section()
        self._build_output_dir_section()
        self._build_download_section()

    def _section(self, title: str):
        tk.Label(self, text=title, font=("Segoe UI", 9, "bold"),
                 bg=theme.BG, fg=theme.SUBTEXT).pack(anchor="w", padx=24)

    def _build_url_section(self):
        self._section("影片網址")
        url_frame = tk.Frame(self, bg=theme.BG)
        url_frame.pack(fill="x", padx=24, pady=(4, 0))

        self.url_var = tk.StringVar()
        self.url_entry = tk.Entry(url_frame, textvariable=self.url_var,
                                   font=("Segoe UI", 11), bg=theme.SURFACE, fg=theme.TEXT,
                                   insertbackground=theme.TEXT, relief="flat",
                                   bd=0, highlightthickness=2,
                                   highlightcolor=theme.ACCENT,
                                   highlightbackground=theme.SURFACE)
        self.url_entry.pack(side="left", fill="x", expand=True, ipady=8, ipadx=8)

        tk.Button(url_frame, text="貼上", command=self._paste_url,
                  bg=theme.ACCENT, fg="white", font=("Segoe UI", 9, "bold"),
                  relief="flat", bd=0, padx=14, pady=6, cursor="hand2",
                  activebackground=theme.ACCENT_HV, activeforeground="white"
                  ).pack(side="left", padx=(8, 0))

    def _build_options_section(self):
        opts_frame = tk.Frame(self, bg=theme.BG)
        opts_frame.pack(fill="x", padx=24, pady=(18, 0))

        fmt_col = tk.Frame(opts_frame, bg=theme.BG)
        fmt_col.pack(side="left", fill="x", expand=True)
        tk.Label(fmt_col, text="格式", font=("Segoe UI", 9, "bold"),
                 bg=theme.BG, fg=theme.SUBTEXT).pack(anchor="w")
        self.fmt_var = tk.StringVar(value=FORMAT_OPTIONS[0])
        fmt_box = ttk.Combobox(fmt_col, textvariable=self.fmt_var,
                                values=FORMAT_OPTIONS,
                                state="readonly", font=("Segoe UI", 10), width=18)
        fmt_box.pack(anchor="w", pady=(4, 0))
        fmt_box.bind("<<ComboboxSelected>>", self._on_format_change)

        qual_col = tk.Frame(opts_frame, bg=theme.BG)
        qual_col.pack(side="left", fill="x", expand=True, padx=(24, 0))
        tk.Label(qual_col, text="畫質", font=("Segoe UI", 9, "bold"),
                 bg=theme.BG, fg=theme.SUBTEXT).pack(anchor="w")
        self.qual_var = tk.StringVar(value=QUALITY_BEST)
        self.qual_box = ttk.Combobox(qual_col, textvariable=self.qual_var,
                                      values=QUALITY_OPTIONS,
                                      state="readonly", font=("Segoe UI", 10), width=14)
        self.qual_box.pack(anchor="w", pady=(4, 0))

    def _build_output_dir_section(self):
        tk.Frame(self, bg=theme.BG, height=1).pack(fill="x", padx=24, pady=(18, 0))
        self._section("儲存位置")
        dir_frame = tk.Frame(self, bg=theme.BG)
        dir_frame.pack(fill="x", padx=24, pady=(4, 0))

        self.dir_label = tk.Label(dir_frame, text=self._output_dir,
                                   font=("Segoe UI", 9), bg=theme.SURFACE, fg=theme.TEXT,
                                   anchor="w", padx=8, pady=6)
        self.dir_label.pack(side="left", fill="x", expand=True)

        tk.Button(dir_frame, text="選擇資料夾", command=self._choose_dir,
                  bg=theme.SURFACE, fg=theme.TEXT, font=("Segoe UI", 9),
                  relief="flat", bd=0, padx=12, pady=6, cursor="hand2",
                  activebackground=theme.ACCENT, activeforeground="white"
                  ).pack(side="left", padx=(8, 0))

    def _build_download_section(self):
        self.dl_btn = tk.Button(self, text="⬇  開始下載",
                                 command=self._start_download,
                                 bg=theme.ACCENT, fg="white",
                                 font=("Segoe UI", 12, "bold"),
                                 relief="flat", bd=0, pady=12, cursor="hand2",
                                 activebackground=theme.ACCENT_HV, activeforeground="white")
        self.dl_btn.pack(fill="x", padx=24, pady=(22, 0))

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Custom.Horizontal.TProgressbar",
                         troughcolor=theme.SURFACE, background=theme.ACCENT,
                         thickness=8, borderwidth=0)

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(self, variable=self.progress_var,
                                             maximum=100,
                                             style="Custom.Horizontal.TProgressbar")
        self.progress_bar.pack(fill="x", padx=24, pady=(14, 0))

        self.status_var = tk.StringVar(value="準備就緒")
        self.status_label = tk.Label(self, textvariable=self.status_var,
                                      font=("Segoe UI", 9), bg=theme.BG, fg=theme.SUBTEXT)
        self.status_label.pack(pady=(8, 0))

    # ── 事件處理 ─────────────────────────────────────────

    def _paste_url(self):
        try:
            text = self.clipboard_get()
            self.url_var.set(text.strip())
        except tk.TclError:
            pass

    def _on_format_change(self, _event=None):
        fmt = self.fmt_var.get()
        if FORMAT_MP3 in fmt:
            self.qual_box.config(state="disabled")
            self.qual_var.set(QUALITY_DISABLED)
        else:
            self.qual_box.config(state="readonly")
            self.qual_var.set(QUALITY_BEST)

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
        self._set_status("正在取得影片資訊...", theme.SUBTEXT)

        self._download_thread = threading.Thread(
            target=self._run_download, args=(url,), daemon=True)
        self._download_thread.start()

    # ── 下載執行（背景執行緒） ───────────────────────────

    def _run_download(self, url: str):
        import yt_dlp

        try:
            self._downloader.download(
                url=url,
                fmt=self.fmt_var.get(),
                quality=self.qual_var.get(),
                output_dir=self._output_dir,
                progress_hook=self._progress_hook,
            )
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
            self.after(0, self._set_status, info, theme.SUBTEXT)
        elif status == "finished":
            self.after(0, self.progress_var.set, 100)
            self.after(0, self._set_status, "後處理中（合併 / 轉換）...", theme.SUBTEXT)

    def _on_success(self):
        self._set_status(f"下載完成！檔案已儲存至：{self._output_dir}", theme.SUCCESS)
        self.dl_btn.config(state="normal", text="⬇  開始下載")
        messagebox.showinfo("完成", f"下載成功！\n儲存位置：{self._output_dir}")

    def _on_error(self, msg: str):
        short = msg.split("\n")[0][:120]
        self._set_status(f"錯誤：{short}", theme.ERROR)
        self.dl_btn.config(state="normal", text="⬇  開始下載")
        messagebox.showerror("下載失敗", f"發生錯誤：\n{short}\n\n請確認網址正確，且已安裝 ffmpeg。")

    def _set_status(self, text: str, color: str = theme.SUBTEXT):
        self.status_var.set(text)
        self.status_label.config(fg=color)
