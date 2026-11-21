"""Due-card snapshot for the desktop reminder widget (tools/reminder.py).

While Anki is open this writes tools/due.json (per machine, not in git) every minute and
after every answer/sync; on close it writes the final state with "alive": false.
The reminder reads it to know when cards fall due — all numbers come from Anki's own
scheduler, nothing is computed here.

(The lesson widget itself lives in trainer.py.)
"""
from __future__ import annotations

import json
import os
import time

from aqt import gui_hooks, mw
from aqt.qt import QTimer

DECK = "English Trainer"
PROJECT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
DUE_FILE = os.path.join(PROJECT, "tools", "due.json")
DAYS_AHEAD = 30


def snapshot(col, alive: bool = True) -> dict | None:
    did = col.decks.id_for_name(DECK)
    if not did:
        return None
    node = next((n for n in col.sched.deck_due_tree().children if n.deck_id == did), None)
    if node is None:
        return None
    today = col.sched.today
    cutoff = col.sched.day_cutoff  # epoch seconds when "today" ends in Anki
    learning = [due for (due,) in col.db.all(
        "select due from cards where did=? and queue=1", did)]
    rev_days = {}
    for queue, due in col.db.all("select queue, due from cards where did=? and queue in (2,3)", did):
        k = max(due - today, 0)
        if k <= DAYS_AHEAD:
            rev_days[k] = rev_days.get(k, 0) + 1
    conf = col.decks.config_dict_for_deck_id(did)
    new_total = col.db.scalar("select count() from cards where did=? and queue=0", did) or 0
    return {
        "written": int(time.time()),
        "alive": alive,
        "day_cutoff": cutoff,
        # counts for the current Anki day, with the deck's daily limits applied
        "today": {"new": node.new_count, "learn": node.learn_count, "review": node.review_count},
        "learning_due": sorted(learning),          # epoch seconds, intraday steps
        "review_by_day": {str(k): v for k, v in sorted(rev_days.items())},  # 0 = today
        "new_per_day": conf["new"]["perDay"],
        "new_total": new_total,
        "learn_ahead": col.get_config("collapseTime", 1200),
    }


def _write(alive: bool = True) -> None:
    if not mw.col:
        return
    try:
        data = snapshot(mw.col, alive)
        if data is None:
            return
        tmp = DUE_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f)
        os.replace(tmp, DUE_FILE)
    except Exception:  # never disturb studying because of the widget
        pass


_timer: QTimer | None = None


def _on_tick() -> None:
    _write()  # heartbeat + fresh numbers


def _on_open() -> None:
    global _timer
    _write()
    if _timer is None:
        _timer = QTimer(mw)
        _timer.timeout.connect(_on_tick)
    _timer.start(60_000)


def _on_close() -> None:
    if _timer:
        _timer.stop()
    _write(alive=False)


gui_hooks.profile_did_open.append(_on_open)
gui_hooks.sync_did_finish.append(_write)
gui_hooks.reviewer_did_answer_card.append(lambda *a: _write())
gui_hooks.profile_will_close.append(_on_close)
