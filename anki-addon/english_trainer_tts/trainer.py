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
from aqt.qt import (QAction, QEvent, QHBoxLayout, QLabel, QMenu, QObject, QPainterPath, QRectF,
                    QRegion, QSystemTrayIcon, Qt, QTimer, QWidget)

DECK = "English Trainer"
PROJECT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
TRAY_FLAG = os.path.join(PROJECT, "tools", ".start_tray")   # set by tools/reminder.py
QUIT_FLAG = os.path.join(PROJECT, "tools", ".user_quit")    # read by tools/reminder.py

CHECK_MS = 60_000
IDLE_LIMIT = 60            # s without input = away from the computer
GAP_AFTER_LESSON = 10 * 60 # let a few learning cards gather before the next pop-up
SYNC_EVERY = 15 * 60       # background collection sync while in the tray
WIDGET_W, WIDGET_H = 380, 460
MIN_H = 260
RADIUS = 12
HEADER_H = 30

# Compact layout for the widget only (scoped by html.et-w; phone and normal Anki unaffected)
WIDGET_CSS = """
html.et-w, html.et-w body { overflow-x: hidden; }
html.et-w ::-webkit-scrollbar { width: 5px; }
html.et-w ::-webkit-scrollbar-thumb { background: rgba(128,128,128,.35); border-radius: 3px; }
html.et-w ::-webkit-scrollbar-track { background: transparent; }
html.et-w body, html.et-w body.card { margin: 0 !important; padding: 0 !important; }
html.et-w #qa { margin: 0 !important; padding: 0 !important; }
html.et-w .et button { margin: 0 !important; }
html.et-w body:not(.isMac)::-webkit-scrollbar { width: 0 !important; }
html.et-w .et { padding: 6px 12px 14px !important; max-width: none !important; }
html.et-w .et-seg { margin-bottom: 8px !important; padding: 2px !important; border-radius: 11px !important; }
html.et-w .et-seg button { font-size: 12px !important; padding: 6px 4px !important; border-radius: 9px !important; }
html.et-w .et-seg button svg { width: 13px !important; height: 13px !important; }
html.et-w .et-glass { border-radius: 16px !important; }
html.et-w .et-prompt { padding: 12px 14px !important; margin-bottom: 8px !important; }
html.et-w .et-label { font-size: 11.5px !important; margin-bottom: 4px !important; }
html.et-w .et-chip { font-size: 10.5px !important; }
html.et-w .et-word { font-size: 22px !important; line-height: 1.22 !important; letter-spacing: -.01em !important; }
html.et-w .et-qline { font-size: 13px !important; margin-bottom: 4px !important; }
html.et-w .et-hint, html.et-w .et-mask { font-size: 14px !important; }
html.et-w .et-options { gap: 6px !important; }
html.et-w .et-opt { min-height: 42px !important; padding: 8px 12px !important; gap: 10px !important; border-radius: 13px !important; font-size: 15px !important; }
html.et-w .et-opt-text { font-size: 15px !important; font-weight: 600 !important; line-height: 1.25 !important; }
html.et-w .et-opt-key { width: 24px !important; height: 24px !important; border-radius: 8px !important; font-size: 11.5px !important; }
html.et-w .et-type, html.et-w .et-recall { padding: 12px !important; }
html.et-w .et-input { font-size: 17px !important; padding: 10px 12px !important; }
html.et-w .et-row { margin-top: 8px !important; gap: 8px !important; }
html.et-w .et-btn { font-size: 14px !important; padding: 9px 12px !important; }
html.et-w .et-btn-block { margin-top: 8px !important; }
html.et-w .et-kbd { display: none !important; }
html.et-w .et-section { padding: 10px 12px !important; margin-bottom: 8px !important; }
html.et-w .et-section h4 { font-size: 11px !important; margin-bottom: 4px !important; }
html.et-w .et-example { font-size: 15px !important; }
html.et-w .et-expl, html.et-w .et-fb-note { font-size: 13px !important; }
html.et-w .et-fb { margin-top: 8px !important; }
html.et-w .et-fb-line { font-size: 15px !important; }
html.et-w .et-res { padding: 10px 12px !important; }
html.et-w .et-audio-slot .replay-button svg { width: 34px !important; height: 34px !important; }
"""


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


def _night() -> bool:
    try:
        from aqt.theme import theme_manager
        return theme_manager.night_mode
    except Exception:
        return True


def _round_corners(win) -> bool:
    """Windows 11 system-rounded corners (antialiased). False where unsupported (Windows 10)."""
    if sys.platform != "win32" or sys.getwindowsversion().build < 22000:
        return False
    try:
        pref = ctypes.c_int(2)  # DWMWCP_ROUND
        return ctypes.windll.dwmapi.DwmSetWindowAttribute(int(win.winId()), 33, ctypes.byref(pref), 4) == 0
    except Exception:
        return False


def _set_bars_visible(on: bool) -> None:
    for bar in (mw.toolbarWeb, mw.bottomWeb):
        QWidget.setVisible(bar, on)  # plain Qt, bypassing Anki's animated hide()/show()
    if on:
        mw.toolbarWeb.show()
        mw.bottomWeb.show()


def _apply_mask(win) -> None:
    path = QPainterPath()
    path.addRoundedRect(QRectF(win.rect()), RADIUS, RADIUS)
    win.setMask(QRegion(path.toFillPolygon().toPolygon()))


class _DragStrip(QWidget):
    """Top strip of the frameless widget: drag it to move the window."""

    def mousePressEvent(self, event) -> None:
        handle = self.window().windowHandle()
        if event.button() == Qt.MouseButton.LeftButton and handle:
            handle.startSystemMove()


FIT_JS = r'''<script>
document.documentElement.classList.add('et-w');
(function () {
  var last = 0, t = null;
  function report() {
    var et = document.querySelector('.et');
    if (!et) return;
    var h = Math.ceil(et.getBoundingClientRect().bottom + window.scrollY);
    if (Math.abs(h - last) > 2 && window.pycmd) { last = h; pycmd('etw:h:' + h); }
  }
  function soon() { clearTimeout(t); t = setTimeout(report, 60); }
  new MutationObserver(soon).observe(document.documentElement, {childList: true, subtree: true, attributes: true});
  window.addEventListener('load', soon);
  setInterval(report, 1000);
})();
</script>'''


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
        self.header: QWidget | None = None
        self.counts: QLabel | None = None
        self.tray: QSystemTrayIcon | None = None
        self.timer = QTimer(mw)
        self.timer.timeout.connect(self.tick)
        mw.installEventFilter(self)
        self.use_mask = False
        self.filters_on_bars = False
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
        if self.widget and obj in (getattr(mw, "bottomWeb", None), getattr(mw, "toolbarWeb", None)):
            if event.type() == QEvent.Type.Show:
                QTimer.singleShot(0, lambda: QWidget.setVisible(obj, False))  # re-shown by the reviewer
            return False
        if obj is mw and self.widget and event.type() == QEvent.Type.Resize and self.use_mask:
            _apply_mask(mw)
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
        mw.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
        mw.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        mw.form.menubar.setVisible(False)
        # Anki's bars override hide() (CSS class / height animation) and keep their space —
        # hide them at the Qt level instead; the card has its own buttons
        _set_bars_visible(False)
        self.ensure_header().show()
        if not self.filters_on_bars:
            mw.bottomWeb.installEventFilter(self)
            mw.toolbarWeb.installEventFilter(self)
            self.filters_on_bars = True
        area = mw.screen().availableGeometry()
        w, h = min(WIDGET_W, area.width()), min(WIDGET_H, area.height() - 40)
        mw.setGeometry(area.right() - w - 16, area.bottom() - h - 16, w, h)
        mw.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, not activate)
        mw.showNormal()
        self.use_mask = not _round_corners(mw)  # Windows 10 has no system rounding -> window mask
        if self.use_mask:
            _apply_mask(mw)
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
        mw.web.eval("document.documentElement.classList.remove('et-w')")
        mw.clearMask()
        mw.setWindowFlag(Qt.WindowType.FramelessWindowHint, False)
        mw.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, False)
        mw.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, False)
        mw.form.menubar.setVisible(True)
        _set_bars_visible(True)
        if self.header:
            self.header.hide()
        if self.saved_geometry:
            mw.restoreGeometry(self.saved_geometry)

    # --- widget chrome: drag strip with the counts ---
    def ensure_header(self) -> QWidget:
        if self.header:
            return self.header
        bg, muted = ("#1a1a1c", "#8d92ad") if _night() else ("#f1f1f2", "#676c8a")
        h = _DragStrip()
        h.setFixedHeight(HEADER_H)
        h.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        h.setStyleSheet(f"background:{bg}; color:{muted}; font-size:12px; font-weight:600;")
        lay = QHBoxLayout(h)
        lay.setContentsMargins(14, 0, 14, 0)
        title = QLabel("English Trainer")
        self.counts = QLabel("")
        lay.addWidget(title)
        lay.addStretch(1)
        lay.addWidget(self.counts)
        for lbl in (title, self.counts):
            lbl.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        mw.mainLayout.insertWidget(0, h)
        self.header = h
        return h

    def on_card_shown(self, *_args) -> None:
        if not self.widget:
            return
        QTimer.singleShot(0, lambda: _set_bars_visible(False))
        try:
            new, lrn, rev = mw.col.sched.counts()
            sep = '<span style="color:#666"> · </span>'
            self.counts.setText(f'<span style="color:#7aa2f7">{new}</span>{sep}'
                                f'<span style="color:#ff6b70">{lrn}</span>{sep}'
                                f'<span style="color:#3ddc97">{rev}</span>')
        except Exception:
            pass

    def on_js(self, handled, message, context):
        if not isinstance(message, str) or not message.startswith("etw:h:"):
            return handled
        if self.widget:
            try:
                self.fit_height(int(message[6:]))
            except ValueError:
                pass
        return (True, None)

    def fit_height(self, content_h: int) -> None:
        area = mw.screen().availableGeometry()
        h = max(MIN_H, min(content_h + HEADER_H + 2, area.height() - 32))
        g = mw.geometry()
        if abs(g.height() - h) < 3:
            return
        bottom = g.y() + g.height()
        y = max(area.top() + 16, min(bottom, area.bottom() - 16) - h)
        mw.setGeometry(g.x(), y, g.width(), h)

    def on_webview(self, web_content, context) -> None:
        if type(context).__name__ != "Reviewer":
            return
        web_content.head += f"<style>{WIDGET_CSS}</style>"
        if self.widget:
            web_content.head += FIT_JS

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
gui_hooks.reviewer_did_show_question.append(TRAINER.on_card_shown)
gui_hooks.reviewer_did_show_answer.append(TRAINER.on_card_shown)
gui_hooks.webview_will_set_content.append(TRAINER.on_webview)
gui_hooks.webview_did_receive_js_message.append(TRAINER.on_js)
