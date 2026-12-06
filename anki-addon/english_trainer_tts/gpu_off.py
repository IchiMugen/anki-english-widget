"""Anki never uses the video card (owner, 2026-12-06).

Anki draws its interface and the cards with Qt WebEngine (a built-in Chromium); with a hardware video driver it
held 2.5 GB of video memory while sitting in the tray all day, next to ComfyUI. Cards need no GPU: the video
driver is set to «software» (Anki's own setting: Tools → Preferences → Appearance → Video driver, stored in
Anki2/gldriver6). Anki reads it at start, so it takes effect from the next launch. Log: tools/trainer.log.
"""
from __future__ import annotations

from pathlib import Path

from aqt import gui_hooks, mw
from aqt.utils import tooltip

WANT = "software"


def _log(msg: str) -> None:
    try:
        from .trainer import _log as tlog
        tlog("gpu: " + msg)
    except Exception:
        print("gpu:", msg)


def ensure_software() -> None:
    try:
        path = Path(mw.pm.base) / "gldriver6"
        cur = path.read_text(encoding="utf8").strip() if path.exists() else ""
        if cur == WANT:
            return
        path.write_text(WANT, encoding="utf8")
        _log(f"video driver {cur or 'default'} -> {WANT}")
        tooltip("Anki больше не будет занимать видеокарту — со следующего запуска (программная отрисовка).",
                period=6000)
    except Exception as e:
        _log(f"error: {e!r}")


gui_hooks.profile_did_open.append(ensure_software)
