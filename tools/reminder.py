"""Study reminder widget: a small card in the bottom-right corner when Anki cards are due.

* Data: tools/due.json, written by the Anki add-on (anki-addon/.../due.py) from Anki's own
  scheduler. Phone reviews become visible after Anki syncs, as usual.
* Shown only when: Anki is closed, cards are due now, you are at the computer (input in the
  last minute), nothing runs fullscreen (games, video, presentations), not snoozed.
* It never takes keyboard focus (typing elsewhere can't answer cards by accident).
  «Начать» launches Anki straight into the review; «Позже» = 1 hour; ignored = 20 min.
* Started and kept alive by tools/autosync.py (one instance per machine, port mutex).
"""
import ctypes
import json
import os
import socket
import sys
import time
import tkinter as tk
from ctypes import wintypes
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DUE = ROOT / "tools" / "due.json"
START_FLAG = ROOT / "tools" / ".start_review"
LOG = ROOT / "tools" / "reminder.log"
PORT = 47614

CHECK_MS = 20_000
IDLE_LIMIT = 60          # s without mouse/keyboard = away from the computer
AFTER_CLOSE = 15 * 60    # quiet period after closing Anki
SNOOZE_LATER = 60 * 60
SNOOZE_IGNORED = 20 * 60
SHOW_FOR = 3 * 60 * 1000
SEC_PER_CARD = 12

BG, FG, MUTED, ACCENT, ON_ACCENT, BORDER = "#26272b", "#e7e7ea", "#9a9ba1", "#c4c5ca", "#1d1e21", "#3a3b40"

user32 = ctypes.windll.user32


def log(msg):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}\n")
    except OSError:
        pass


# ---------- what is due ----------
def due_now(d, now):
    if now < d["day_cutoff"]:
        new, review = d["today"]["new"], d["today"]["review"]
    else:  # Anki's day has rolled over since the snapshot
        days = 1 + int((now - d["day_cutoff"]) // 86400)
        review = sum(v for k, v in d["review_by_day"].items() if int(k) <= days)
        new = min(d["new_per_day"], d["new_total"])
    learn = sum(1 for t in d["learning_due"] if t <= now)
    return new + learn + review


def anki_open(d, now):
    return d.get("alive") and now - d["written"] < 150


# ---------- is the user here and free ----------
class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]


def idle_seconds():
    li = LASTINPUTINFO(ctypes.sizeof(LASTINPUTINFO), 0)
    if not user32.GetLastInputInfo(ctypes.byref(li)):
        return 0
    return (ctypes.windll.kernel32.GetTickCount() - li.dwTime) / 1000


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]


def fullscreen_app():
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return True  # locked screen / secure desktop
    cls = ctypes.create_unicode_buffer(64)
    user32.GetClassNameW(hwnd, cls, 64)
    if cls.value in ("Progman", "WorkerW", "Shell_TrayWnd"):
        return False
    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    mi = MONITORINFO(ctypes.sizeof(MONITORINFO))
    user32.GetMonitorInfoW(user32.MonitorFromWindow(hwnd, 2), ctypes.byref(mi))
    m = mi.rcMonitor
    return r.left <= m.left and r.top <= m.top and r.right >= m.right and r.bottom >= m.bottom


def work_area():
    r = wintypes.RECT()
    user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(r), 0)  # SPI_GETWORKAREA
    return r


# ---------- launching Anki ----------
def anki_shortcut():
    dirs = [Path(os.environ.get("ProgramData", r"C:\ProgramData")),
            Path(os.environ.get("APPDATA", ""))]
    for base in dirs:
        menu = base / "Microsoft" / "Windows" / "Start Menu" / "Programs"
        if menu.is_dir():
            for p in menu.rglob("Anki.lnk"):
                return p
    return None


def cards_word(n):
    if n % 10 == 1 and n % 100 != 11:
        return "карточка ждёт"
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return "карточки ждут"
    return "карточек ждут"


# ---------- widget ----------
class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.win = None
        self.next_allowed = 0.0
        self.root.after(3000, self.check)

    def check(self):
        try:
            self._check()
        except Exception as e:
            log(f"error: {e}")
        self.root.after(CHECK_MS, self.check)

    def _check(self):
        now = time.time()
        try:
            d = json.loads(DUE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return
        if anki_open(d, now):
            self.hide()
            return
        if self.win or now < self.next_allowed or now - d["written"] < AFTER_CLOSE:
            return
        n = due_now(d, now)
        if n <= 0 or idle_seconds() > IDLE_LIMIT or fullscreen_app():
            return
        self.show(n)

    def show(self, n):
        w = tk.Toplevel(self.root, bg=BORDER)
        w.withdraw()
        w.overrideredirect(True)
        w.attributes("-topmost", True)
        body = tk.Frame(w, bg=BG, padx=18, pady=14)
        body.pack(padx=1, pady=1)
        tk.Label(body, text="English Trainer", bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")
        mins = max(1, round(n * SEC_PER_CARD / 60))
        tk.Label(body, text=f"{n} {cards_word(n)}", bg=BG, fg=FG,
                 font=("Segoe UI Semibold", 13)).pack(anchor="w", pady=(2, 0))
        tk.Label(body, text=f"примерно {mins} мин", bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")
        row = tk.Frame(body, bg=BG)
        row.pack(anchor="e", pady=(12, 0), fill="x")
        for text, cmd, bg, fg in (("Позже", self.later, BG, MUTED), ("Начать", self.start, ACCENT, ON_ACCENT)):
            b = tk.Label(row, text=text, bg=bg, fg=fg, font=("Segoe UI Semibold", 10),
                         padx=14, pady=5, cursor="hand2")
            b.bind("<Button-1>", lambda e, c=cmd: c())
            b.pack(side="right", padx=(8, 0))
        w.update_idletasks()
        wa = work_area()
        x = wa.right - w.winfo_reqwidth() - 16
        y = wa.bottom - w.winfo_reqheight() - 16
        w.geometry(f"+{x}+{y}")
        hwnd = user32.GetParent(w.winfo_id()) or w.winfo_id()
        # tool window (no taskbar button) that never takes focus
        GWL_EXSTYLE, WS_EX_NOACTIVATE, WS_EX_TOOLWINDOW, WS_EX_TOPMOST = -20, 0x08000000, 0x80, 0x8
        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW | WS_EX_TOPMOST)
        user32.ShowWindow(hwnd, 4)  # SW_SHOWNOACTIVATE
        user32.SetWindowPos(hwnd, -1, x, y, 0, 0, 0x0001 | 0x0010)  # TOPMOST, NOSIZE|NOACTIVATE
        self.win = w
        self.timeout = self.root.after(SHOW_FOR, self.ignored)
        log(f"shown: {n} due")

    def hide(self):
        if self.win:
            self.root.after_cancel(self.timeout)
            self.win.destroy()
            self.win = None

    def ignored(self):
        self.win.destroy()
        self.win = None
        self.next_allowed = time.time() + SNOOZE_IGNORED

    def later(self):
        self.hide()
        self.next_allowed = time.time() + SNOOZE_LATER
        log("later")

    def start(self):
        self.hide()
        self.next_allowed = time.time() + SNOOZE_IGNORED
        lnk = anki_shortcut()
        if not lnk:
            log("Anki shortcut not found in Start menu")
            return
        START_FLAG.write_text(str(time.time()), encoding="utf-8")
        os.startfile(lnk)
        log("start")


def main():
    try:
        mutex = socket.socket()
        mutex.bind(("127.0.0.1", PORT))
    except OSError:
        return  # already running on this machine
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    log("started")
    app = App()
    if "--demo" in sys.argv:  # show the card once right away (for checking the look)
        app.root.after(500, lambda: app.show(int(sys.argv[-1]) if sys.argv[-1].isdigit() else 23))
    app.root.mainloop()


if __name__ == "__main__":
    sys.exit(main())
