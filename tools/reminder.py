"""Keeps Anki running in the tray so its lesson widget can pop up (see the add-on's trainer.py).

* If Anki isn't running and English Trainer cards are due (tools/due.json, written by the
  add-on from Anki's scheduler), you are at the computer and nothing runs fullscreen,
  it starts Anki hidden in the tray (tools/.start_tray); the add-on then shows the widget.
* If you left Anki via the tray menu «Выход», it is not restarted until the next logon.
* Started and kept alive by tools/autosync.py (one instance per machine, port mutex).
"""
import ctypes
import json
import os
import socket
import sys
import time
from ctypes import wintypes
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DUE = ROOT / "tools" / "due.json"
TRAY_FLAG = ROOT / "tools" / ".start_tray"
QUIT_FLAG = ROOT / "tools" / ".user_quit"
LOG = ROOT / "tools" / "reminder.log"
PORT = 47614

CHECK = 30
IDLE_LIMIT = 60
RETRY_AFTER_LAUNCH = 5 * 60

user32 = ctypes.windll.user32


def log(msg):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}\n")
    except OSError:
        pass


def due_now(d, now):
    if now < d["day_cutoff"]:
        new, review = d["today"]["new"], d["today"]["review"]
    else:  # Anki's day has rolled over since the snapshot
        days = 1 + int((now - d["day_cutoff"]) // 86400)
        review = sum(v for k, v in d["review_by_day"].items() if int(k) <= days)
        new = min(d["new_per_day"], d["new_total"])
    learn = sum(1 for t in d["learning_due"] if t <= now)
    return new + learn + review


def anki_running(d, now):
    return d.get("alive") and now - d["written"] < 150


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
        return True  # locked screen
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


def anki_shortcut():
    for base in (os.environ.get("ProgramData", r"C:\ProgramData"), os.environ.get("APPDATA", "")):
        menu = Path(base) / "Microsoft" / "Windows" / "Start Menu" / "Programs"
        if menu.is_dir():
            for p in menu.rglob("Anki.lnk"):
                return p
    return None


def main():
    try:
        mutex = socket.socket()
        mutex.bind(("127.0.0.1", PORT))
    except OSError:
        return  # already running on this machine
    started = time.time()
    log("started")
    next_try = 0.0
    while True:
        time.sleep(CHECK)
        try:
            now = time.time()
            if now < next_try:
                continue
            if QUIT_FLAG.exists() and QUIT_FLAG.stat().st_mtime > started:
                continue  # user quit Anki on purpose — leave it until next logon
            try:
                d = json.loads(DUE.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue  # Anki with the add-on hasn't run on this machine yet
            if anki_running(d, now) or due_now(d, now) <= 0:
                continue
            if idle_seconds() > IDLE_LIMIT or fullscreen_app():
                continue
            lnk = anki_shortcut()
            if not lnk:
                log("Anki shortcut not found in Start menu")
                next_try = now + 3600
                continue
            TRAY_FLAG.write_text(str(now), encoding="utf-8")
            os.startfile(lnk)
            log("Anki started in tray")
            next_try = now + RETRY_AFTER_LAUNCH
        except Exception as e:
            log(f"error: {e}")


if __name__ == "__main__":
    sys.exit(main())
