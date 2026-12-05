"""Language decks update themselves (English too): no update.bat, no closing Anki.

The language projects live next to this one (<drive>:/Anki/Romanian, /Korean ...). The auto-sync daemon
(tools/autosync.py) pulls them and rebuilds their deck (dist/<Name>_Trainer.apkg). Here, inside the running Anki,
a newer build is applied with the project's own tools/apply_lessons.py → apply_to(col): notes and templates
updated, new cards in lesson order, studied cards never touched (it checks that progress did not change).
Before applying, Anki makes a backup. Only between lessons (deck list / deck screen), never during a review.
Checked when the profile opens and every few minutes. Log: tools/trainer.log («lang: …»).
"""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

from aqt import gui_hooks, mw
from aqt.qt import QTimer
from aqt.utils import tooltip

ADDON = __name__.split(".")[0]
EVERY_MS = 5 * 60 * 1000
PROJECT = Path(__file__).resolve().parents[2]     # <drive>:/Anki/English (the add-on folder is a link into it)


def _log(msg: str) -> None:
    try:
        from .trainer import _log as tlog
        tlog("lang: " + msg)
    except Exception:
        print("lang:", msg)


def _cfg() -> dict:
    return mw.addonManager.getConfig(ADDON) or {}


def _set_applied(name: str, stamp: float) -> None:
    cfg = _cfg()
    cfg.setdefault("lang_applied", {})[name] = stamp
    mw.addonManager.writeConfig(ADDON, cfg)


# code is run only from our own language projects (same allowlist as tools/autosync.py)
TRUSTED_URL = re.compile(r"^https://github\.com/IchiMugen/[a-z]+-trainer(\.git)?$")


def _origin_url(repo: Path) -> str:
    """remote.origin.url read from .git/config as text — no git process, no repo hooks."""
    try:
        text = (repo / ".git" / "config").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    m = re.search(r'\[remote "origin"\][^\[]*?^\s*url\s*=\s*(\S+)\s*$', text, re.M | re.S)
    return m.group(1) if m else ""


def projects() -> list[tuple[str, Path, Path]]:
    """(name, apply_lessons.py, newest apkg) for every built language project next to this one."""
    out = []
    # this project itself (English): the daemon builds dist/English_Trainer.apkg after new commits
    own = PROJECT / "dist" / "English_Trainer.apkg"
    if own.exists() and (PROJECT / "tools" / "apply_to_anki.py").exists():
        out.append((PROJECT.name, PROJECT / "tools" / "apply_to_anki.py", own))
    try:
        dirs = sorted(PROJECT.parent.iterdir())
    except OSError:
        return out
    for d in dirs:
        tool = d / "tools" / "apply_lessons.py"
        if d == PROJECT or not tool.exists() or not TRUSTED_URL.match(_origin_url(d)):
            continue
        apkgs = sorted((d / "dist").glob("*_Trainer.apkg"), key=lambda p: p.stat().st_mtime)
        if apkgs:
            out.append((d.name, tool, apkgs[-1]))
    return out


def _busy() -> bool:
    if not mw.col or mw.state not in ("deckBrowser", "overview") or mw.progress.busy():
        return True
    try:
        from .trainer import TRAINER
        return bool(TRAINER.lesson)
    except Exception:
        return False


def check() -> None:
    try:
        if _busy():
            return
        applied = _cfg().get("lang_applied", {})
        todo = [(n, t, a) for n, t, a in projects() if a.stat().st_mtime > float(applied.get(n, 0)) + 1]
        if not todo:
            return
        try:
            mw.create_backup_now()
        except Exception as e:
            _log(f"backup: {e}")
        done = []
        for name, tool, apkg in todo:
            stamp = apkg.stat().st_mtime
            try:
                spec = importlib.util.spec_from_file_location(f"et_apply_{name.lower()}", tool)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                report = mod.apply_to(mw.col)
                _log(f"{name}: {report}")
                done.append(name)
            except BaseException as e:      # SystemExit from the tool, an import error ... — never break Anki
                _log(f"{name}: not applied: {e!r}")
            _set_applied(name, stamp)       # a failed build is not retried every few minutes; the next build is
        if done:
            mw.reset()
            tooltip("Колода обновлена: " + ", ".join(done), period=4000)
    except Exception as e:
        _log(f"check: {e!r}")


_timer: QTimer | None = None


def _on_open() -> None:
    global _timer
    QTimer.singleShot(20_000, check)
    if _timer is None:
        _timer = QTimer(mw)
        _timer.timeout.connect(check)
        _timer.start(EVERY_MS)


gui_hooks.profile_did_open.append(_on_open)
