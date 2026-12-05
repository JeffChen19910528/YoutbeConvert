"""Tkinter 圖形介面。"""

import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from . import theme
from .constants import (
    APP_TITLE,
    CLOSE_TIMEOUT_SECONDS,
    FORMAT_MP3,
    FORMAT_OPTIONS,
    QUALITY_BEST,
    QUALITY_DISABLED,
    QUALITY_OPTIONS,
    UI_POLL_MS,
)
from .downloader import VideoDownloader
from .job import DownloadJob, DownloadRequest, Progress, describe_progress

_DOWNLOAD_TEXT = "⬇  開始下載"
_CANCEL_TEXT = "✕  取消下載"


class YoutubeConverterApp(tk.Tk):
    def __init__(self, downloader: VideoDownloader):
        super().__init__()
        self._downloader = downloader

        self.title(APP_TITLE)
        self.geometry("680x500")
        self.resizable(False, False)
        self.configure(bg=theme.BG)

        self._job: DownloadJob | None = None
        self._shown_progress: Progress | None = None
        self._output_dir = os.path.expanduser("~/Downloads")

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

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
        self.dl_btn = tk.Button(self, text=_DOWNLOAD_TEXT,
                                 command=self._on_download_button,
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

    def _on_download_button(self):
        if self._job:
            self._cancel_download()
        else:
            self._start_download()

    def _start_download(self):
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("提示", "請輸入影片網址")
            return

        # Tk 變數只在主執行緒讀取，工作拿到的是不可變快照
        request = DownloadRequest(url, self.fmt_var.get(), self.qual_var.get(), self._output_dir)
        self._job = DownloadJob(self._downloader, request)
        self._shown_progress = None

        self.dl_btn.config(text=_CANCEL_TEXT)
        self.progress_var.set(0)
        self._set_status("正在取得影片資訊...", theme.SUBTEXT)

        self._job.start()
        self.after(UI_POLL_MS, self._poll_job)

    def _cancel_download(self):
        self._job.cancel()
        self.dl_btn.config(state="disabled", text="取消中...")
        self._set_status("正在取消下載...", theme.SUBTEXT)

    # ── 進度輪詢（主執行緒） ─────────────────────────────

    def _poll_job(self):
        job = self._job
        if job is None:
            return
        if job.done:
            self._finish_job(job)
            return
        progress = job.progress
        if progress is not self._shown_progress and not job.cancelled:
            self._show_progress(progress)
        self.after(UI_POLL_MS, self._poll_job)

    def _show_progress(self, progress: Progress):
        self._shown_progress = progress
        if progress.percent is not None:
            self.progress_var.set(progress.percent)
        self._set_status(describe_progress(progress), theme.SUBTEXT)

    def _finish_job(self, job: DownloadJob):
        self._job = None
        self.dl_btn.config(state="normal", text=_DOWNLOAD_TEXT)
        if job.cancelled:
            self.progress_var.set(0)
            self._set_status("已取消下載", theme.SUBTEXT)
        elif job.error:
            self._on_error(job.error)
        else:
            self._on_success(job.request.output_dir)

    def _on_success(self, output_dir: str):
        self.progress_var.set(100)
        self._set_status(f"下載完成！檔案已儲存至：{output_dir}", theme.SUCCESS)
        messagebox.showinfo("完成", f"下載成功！\n儲存位置：{output_dir}")

    def _on_error(self, msg: str):
        self._set_status(f"錯誤：{msg}", theme.ERROR)
        messagebox.showerror("下載失敗", f"發生錯誤：\n{msg}\n\n請確認網址正確，且 yt-dlp 為最新版本。")

    # ── 關閉視窗 ─────────────────────────────────────────

    def _on_close(self):
        if self._job is None:
            self.destroy()
            return
        if not messagebox.askyesno("確認", "下載尚未完成，確定要取消並關閉嗎？"):
            return
        job = self._job
        if job is None:  # 詢問期間工作剛好結束
            self.destroy()
            return
        self._cancel_download()
        self._close_when_stopped(job, time.monotonic() + CLOSE_TIMEOUT_SECONDS)

    def _close_when_stopped(self, job: DownloadJob, deadline: float):
        if job.done or time.monotonic() >= deadline:
            self.destroy()
        else:
            self.after(UI_POLL_MS, self._close_when_stopped, job, deadline)

    def _set_status(self, text: str, color: str = theme.SUBTEXT):
        self.status_var.set(text)
        self.status_label.config(fg=color)
