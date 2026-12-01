"""FSRS «Оптимизировать» by itself, once a month, for every language deck («<Language> Trainer»).

The same thing as Deck options → FSRS → Optimize (Anki's own compute_fsrs_params on the preset's review history):
the new parameters are written into the deck preset (fsrsParams6). Anki keeps the current parameters when the
new ones do not fit the history better. Runs in the background a minute after the profile opens; a preset is
optimized when it has at least MIN_REVIEWS answers and was last optimized EVERY_DAYS ago (or never).
Grades and intervals are not touched here — only the model FSRS uses for future intervals.
Log: tools/trainer.log («fsrs: …»).
"""
from __future__ import annotations

import time

from aqt import gui_hooks, mw
from aqt.operations import QueryOp
from aqt.qt import QTimer

MIN_REVIEWS = 1000
EVERY_DAYS = 30
ADDON = __name__.split(".")[0]


def _log(msg: str) -> None:
    try:
        from .trainer import _log as tlog
        tlog("fsrs: " + msg)
    except Exception:
        print("fsrs:", msg)


def _cfg() -> dict:
    return mw.addonManager.getConfig(ADDON) or {}


def _presets(col) -> list[dict]:
    """Presets used by the language decks (one entry per preset)."""
    seen, out = set(), []
    for d in col.decks.all_names_and_ids():
        if "::" in d.name or not d.name.endswith(" Trainer"):
            continue
        conf = col.decks.config_dict_for_deck_id(d.id)
        if conf["id"] not in seen:
            seen.add(conf["id"])
            out.append(conf)
    return out


def reviews(col, conf) -> int:
    return col.db.scalar(
        "select count() from revlog r join cards c on c.id = r.cid where c.did in "
        "(select id from decks where json_extract(cast(common as text), '$') is not null) and 0") or \
        len(col.find_cards(f'preset:"{conf["name"]}" rated:36500')) and \
        col.db.scalar(f"select count() from revlog where cid in ({','.join(map(str, col.find_cards(f'preset:\"{conf[\"name\"]}\"')))} )")


def _review_count(col, conf) -> int:
    cids = col.find_cards(f'preset:"{conf["name"]}"')
    if not cids:
        return 0
    return col.db.scalar(f"select count() from revlog where cid in ({','.join(map(str, cids))})") or 0


def due_presets(col) -> list[dict]:
    done = _cfg().get("fsrs_optimized", {})
    now = time.time()
    return [c for c in _presets(col)
            if now - float(done.get(c["name"], 0)) > EVERY_DAYS * 86400 and _review_count(col, c) >= MIN_REVIEWS]


def optimize(col, conf) -> list[float]:
    cur = list(conf.get("fsrsParams6") or conf.get("fsrsParams5") or [])
    ignore = conf.get("ignoreRevlogsBeforeDate") or "1970-01-01"
    ms = int(time.mktime(time.strptime(ignore, "%Y-%m-%d")) * 1000) if ignore > "1970-01-01" else 0
    r = col._backend.compute_fsrs_params(search=f'preset:"{conf["name"]}" -is:suspended', current_params=cur,
                                        ignore_revlogs_before_ms=ms,
                                        num_of_relearning_steps=len(conf["lapse"]["delays"]), health_check=False)
    return list(r.params)


def run() -> None:
    if not mw.col or not mw.col.get_config("fsrs", False):
        return
    todo = due_presets(mw.col)
    if not todo:
        return

    def work(col):
        out = []
        for conf in todo:
            try:
                out.append((conf["id"], conf["name"], optimize(col, conf)))
            except Exception as e:
                out.append((conf["id"], conf["name"], e))
        return out

    def done(results):
        cfg = _cfg()
        stamps = cfg.setdefault("fsrs_optimized", {})
        for cid, name, params in results:
            if isinstance(params, Exception):
                _log(f"{name}: error {params}")
                continue
            conf = mw.col.decks.get_config(cid)
            if params and params != list(conf.get("fsrsParams6") or []):
                conf["fsrsParams6"] = params
                mw.col.decks.update_config(conf)
                _log(f"{name}: optimized ({len(params)} params)")
            else:
                _log(f"{name}: parameters unchanged")
            stamps[name] = time.time()
        mw.addonManager.writeConfig(ADDON, cfg)

    QueryOp(parent=mw, op=work, success=done).without_collection().run_in_background() if False else \
        QueryOp(parent=mw, op=work, success=done).run_in_background()


def _on_open() -> None:
    QTimer.singleShot(60_000, lambda: _safe_run())


def _safe_run() -> None:
    try:
        run()
    except Exception as e:
        _log(f"error {e}")


gui_hooks.profile_did_open.append(_on_open)
