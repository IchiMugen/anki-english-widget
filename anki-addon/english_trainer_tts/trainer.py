"""Persistent trainer: Anki lives in the tray and pops up as a floating lesson widget.

* Closing the main window hides Anki to the tray (real exit: tray menu «Выход»).
* Every minute, while Anki sits in the tray: if English Trainer cards are due (Anki's own
  scheduler), you are at the computer and nothing runs fullscreen, it syncs and then shows
  the main window as a compact always-on-top widget straight in the review.
* The widget cannot be closed or minimised until the lesson is over: when the reviewer
  leaves while cards are still due (Esc, deck screen…), it goes back to the review.
  When nothing is due any more it syncs and hides to the tray again.
* It never takes keyboard focus when it pops up — click it to start answering.
* Normal Anki is one click away: tray menu «Открыть Anki».

Grading, intervals and sync are Anki's own; this module only shows/hides the window.
"""
from __future__ import annotations

import ctypes
import os
import sys
import time

from aqt import gui_hooks, mw
from aqt.qt import QAction, QEvent, QMenu, QObject, QSystemTrayIcon, Qt, QTimer

DECK = "English Trainer"
PROJECT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
TRAY_FLAG = os.path.join(PROJECT, "tools", ".start_tray")   # set by tools/reminder.py
QUIT_FLAG = os.path.join(PROJECT, "tools", ".user_quit")    # read by tools/reminder.py

CHECK_MS = 60_000
IDLE_LIMIT = 60            # s without input = away from the computer
GAP_AFTER_LESSON = 10 * 60 # let a few learning cards gather before the next pop-up
SYNC_EVERY = 15 * 60       # background collection sync while in the tray
WIDGET_W, WIDGET_H = 360, 560
WIDGET_ZOOM = 0.85


# ---------- Windows helpers (no-ops elsewhere) ----------
def _idle_seconds() -> float:
    if sys.platform != "win32":
        return 0

    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint32)]

    li = LASTINPUTINFO(ctypes.sizeof(LASTINPUTINFO), 0)
    if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(li)):
        return 0
    return (ctypes.windll.kernel32.GetTickCount() - li.dwTime) / 1000


def _fullscreen_app() -> bool:
    if sys.platform != "win32":
        return False
    from ctypes import wintypes
    u = ctypes.windll.user32
    hwnd = u.GetForegroundWindow()
    if not hwnd:
        return True  # locked screen
    cls = ctypes.create_unicode_buffer(64)
    u.GetClassNameW(hwnd, cls, 64)
    if cls.value in ("Progman", "WorkerW", "Shell_TrayWnd"):
        return False

    class MONITORINFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                    ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]

    r = wintypes.RECT()
    u.GetWindowRect(hwnd, ctypes.byref(r))
    mi = MONITORINFO(ctypes.sizeof(MONITORINFO))
    u.GetMonitorInfoW(u.MonitorFromWindow(hwnd, 2), ctypes.byref(mi))
    m = mi.rcMonitor
    return r.left <= m.left and r.top <= m.top and r.right >= m.right and r.bottom >= m.bottom


# ---------- scheduler ----------
def _deck_id():
    return mw.col.decks.id_for_name(DECK) if mw.col else None


def due_count() -> int:
    did = _deck_id()
    if not did:
        return 0
    for n in mw.col.sched.deck_due_tree().children:
        if n.deck_id == did:
            return n.new_count + n.learn_count + n.review_count
    return 0


class Trainer(QObject):
    def __init__(self) -> None:
        super().__init__(mw)
        self.widget = False       # lesson widget on screen
        self.quitting = False
        self.last_lesson_end = 0.0
        self.last_sync = time.time()
        self.saved_geometry = None
        self.saved_zoom = 1.0
        self.tray: QSystemTrayIcon | None = None
        self.timer = QTimer(mw)
        self.timer.timeout.connect(self.tick)
        mw.installEventFilter(self)
        # Windows logoff/shutdown: let Anki close normally
        mw.app.commitDataRequest.connect(lambda *_: setattr(self, "quitting", True))

    # --- tray ---
    def setup_tray(self) -> None:
        if self.tray or not QSystemTrayIcon.isSystemTrayAvailable():
            return
        self.tray = QSystemTrayIcon(mw.windowIcon(), mw)
        self.tray.setToolTip("Anki — English Trainer")
        menu = QMenu(mw)
        for text, slot in (("Занятие сейчас", self.lesson_now), ("Открыть Anki", self.open_anki),
                           ("Синхронизировать", self.sync), (None, None), ("Выход", self.quit)):
            if text is None:
                menu.addSeparator()
                continue
            act = QAction(text, menu)
            act.triggered.connect(slot)
            menu.addAction(act)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self.on_tray_click)
        self.tray.show()

    def on_tray_click(self, reason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.lesson_now() if due_count() else self.open_anki()

    def open_anki(self) -> None:
        if self.widget:
            self.leave_widget()
        mw.show()
        mw.activateWindow()
        mw.raise_()

    def quit(self) -> None:
        self.quitting = True
        try:
            with open(QUIT_FLAG, "w", encoding="utf-8") as f:
                f.write(str(time.time()))
        except OSError:
            pass
        if self.tray:
            self.tray.hide()
        mw.close()  # Anki's normal exit: sync on close, backup, unload

    def hide_to_tray(self) -> None:
        if self.widget:
            self.leave_widget()
        mw.hide()
        self.sync()

    # --- window events ---
    def eventFilter(self, obj, event) -> bool:
        if obj is mw and not self.quitting and mw.col and self.tray:
            et = event.type()
            if et == QEvent.Type.Close:
                event.ignore()
                if not self.widget:  # during a lesson the widget stays
                    self.hide_to_tray()
                return True
            if et == QEvent.Type.WindowStateChange and self.widget and mw.isMinimized():
                QTimer.singleShot(0, mw.showNormal)
        return False

    # --- sync ---
    def sync(self) -> None:
        try:
            if mw.col and mw.pm.sync_auth() and mw.state != "review":
                self.last_sync = time.time()
                mw.on_sync_button_clicked()
        except Exception:
            pass

    # --- lesson widget ---
    def tick(self) -> None:
        try:
            if self.widget or mw.isVisible() or not mw.col:
                return
            now = time.time()
            if now - self.last_lesson_end < GAP_AFTER_LESSON:
                return
            if _idle_seconds() > IDLE_LIMIT or _fullscreen_app():
                return
            if now - self.last_sync > SYNC_EVERY:
                self.sync()  # phone reviews first; due cards are checked on the next tick
                return
            if due_count() > 0:
                self.enter_widget()
        except Exception:
            pass

    def lesson_now(self) -> None:
        if due_count() > 0:
            self.enter_widget(activate=True)
        else:
            self.open_anki()

    def enter_widget(self, activate: bool = False) -> None:
        self.widget = True
        self.saved_geometry = mw.saveGeometry()
        mw.hide()
        mw.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        mw.setWindowFlag(Qt.WindowType.WindowMinimizeButtonHint, False)
        mw.setWindowFlag(Qt.WindowType.WindowCloseButtonHint, False)
        mw.form.menubar.setVisible(False)
        mw.toolbarWeb.hide()
        mw.bottomWeb.hide()  # the card has its own buttons
        self.saved_zoom = mw.web.zoomFactor()
        mw.web.setZoomFactor(WIDGET_ZOOM)
        area = mw.screen().availableGeometry()
        w, h = min(WIDGET_W, area.width()), min(WIDGET_H, area.height() - 40)
        mw.setGeometry(area.right() - w - 16, area.bottom() - h - 16, w, h)
        mw.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, not activate)
        mw.showNormal()
        if activate:
            mw.activateWindow()
        self.start_review()

    def start_review(self) -> None:
        did = _deck_id()
        if not did:
            return
        mw.col.decks.select(did)
        mw.col.startTimebox()
        mw.moveToState("review")

    def leave_widget(self) -> None:
        self.widget = False
        mw.hide()
        mw.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, False)
        mw.setWindowFlag(Qt.WindowType.WindowMinimizeButtonHint, True)
        mw.setWindowFlag(Qt.WindowType.WindowCloseButtonHint, True)
        mw.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, False)
        mw.form.menubar.setVisible(True)
        mw.toolbarWeb.show()
        mw.bottomWeb.show()
        mw.web.setZoomFactor(self.saved_zoom)
        if self.saved_geometry:
            mw.restoreGeometry(self.saved_geometry)

    def on_state(self, new_state, old_state) -> None:
        if not self.widget or new_state not in ("overview", "deckBrowser"):
            return
        if due_count() > 0:
            QTimer.singleShot(300, self.start_review)  # the lesson isn't over yet
        else:
            self.last_lesson_end = time.time()
            self.leave_widget()
            self.sync()

    # --- profile ---
    def on_open(self) -> None:
        self.quitting = False
        self.setup_tray()
        self.timer.start(CHECK_MS)
        try:
            if os.path.exists(TRAY_FLAG):
                fresh = time.time() - os.path.getmtime(TRAY_FLAG) < 600
                os.remove(TRAY_FLAG)
                if fresh:  # started in the background by tools/reminder.py
                    QTimer.singleShot(0, mw.hide)
                    QTimer.singleShot(5000, self.tick)
        except OSError:
            pass

    def on_close(self) -> None:
        self.timer.stop()
        if self.widget:
            self.leave_widget()


TRAINER = Trainer()
gui_hooks.profile_did_open.append(TRAINER.on_open)
gui_hooks.profile_will_close.append(TRAINER.on_close)
gui_hooks.state_did_change.append(TRAINER.on_state)
