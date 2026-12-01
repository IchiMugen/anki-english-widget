"""FSRS «Оптимизировать» for every language deck preset — the same as Deck options → FSRS → Optimize.
Anki must be closed (the add-on does the same thing by itself once a month: anki-addon/.../fsrs_auto.py).

    python tools/fsrs_optimize.py [path/to/collection.anki2]
Backs the collection up first (backups/), writes the new parameters into each «<Language> Trainer» preset that has
at least MIN_REVIEWS answers, checks that no full sync is needed (schema unchanged) and that no card changed.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from anki.collection import Collection

ROOT = Path(__file__).resolve().parent.parent
MIN_REVIEWS = 1000


def collection() -> Path:
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    found = sorted(Path(os.environ["APPDATA"], "Anki2").glob("*/collection.anki2"))
    if len(found) != 1:
        raise SystemExit("Укажи путь к collection.anki2")
    return found[0]


def main() -> None:
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq anki.exe"], capture_output=True, text=True).stdout
    if "anki.exe" in out.lower() and len(sys.argv) < 2:
        raise SystemExit("Anki запущен — закрой его и запусти снова.")
    path = collection()
    bdir = ROOT / "backups"
    bdir.mkdir(exist_ok=True)
    dest = bdir / f"fsrs-{time.strftime('%Y%m%d-%H%M%S')}.anki2"
    shutil.copy2(path, dest)
    print("резервная копия:", dest)
    col = Collection(str(path))
    try:
        scm = col.db.scalar("select scm from col")
        cards = col.db.all("select id, ivl, due, type, queue from cards")
        seen = set()
        for d in col.decks.all_names_and_ids():
            if "::" in d.name or not d.name.endswith(" Trainer"):
                continue
            conf = col.decks.config_dict_for_deck_id(d.id)
            if conf["id"] in seen:
                continue
            seen.add(conf["id"])
            cids = col.find_cards(f'preset:"{conf["name"]}"')
            n = col.db.scalar(f"select count() from revlog where cid in ({','.join(map(str, cids))})") if cids else 0
            if n < MIN_REVIEWS:
                print(f"{conf['name']}: {n} ответов — мало (нужно {MIN_REVIEWS}), пропуск")
                continue
            cur = list(conf.get("fsrsParams6") or conf.get("fsrsParams5") or [])
            r = col._backend.compute_fsrs_params(search=f'preset:"{conf["name"]}" -is:suspended', current_params=cur,
                                                ignore_revlogs_before_ms=0,
                                                num_of_relearning_steps=len(conf["lapse"]["delays"]), health_check=False)
            params = list(r.params)
            if params and params != cur:
                conf["fsrsParams6"] = params
                col.decks.update_config(conf)
                print(f"{conf['name']}: FSRS обучен на {r.fsrs_items} карточках ({n} ответов) — параметры записаны")
            else:
                print(f"{conf['name']}: текущие параметры уже лучшие")
        assert col.db.scalar("select scm from col") == scm, "схема изменилась — нужна полная синхронизация!"
        assert col.db.all("select id, ivl, due, type, queue from cards") == cards, "карточки изменились!"
        print("карточки и расписание не тронуты; полная синхронизация не нужна")
    finally:
        col.close()


if __name__ == "__main__":
    main()
