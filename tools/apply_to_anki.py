"""Apply dist/English_Trainer.apkg to the Anki collection (run by update.bat).

* only when Anki is closed (otherwise: tells you to import the package by hand)
* backs up the collection first (keeps the last 5 backups in backups/)
* imports the package: updates existing words by GUID, adds new ones
* removes words that were deleted from data/words.csv (words.csv is the single source)
* keeps every English Trainer card in ONE deck "English Trainer" (removes empty leftovers)
* orders NEW cards like data/words.csv, then mixes in advanced words at the adaptive pace
  (anki-addon/english_trainer_tts/pacing.py); studied cards and their progress are untouched

    .venv/Scripts/python.exe tools/apply_to_anki.py [path/to/collection.anki2]
"""
import csv
import importlib.util
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from anki.collection import Collection, ImportAnkiPackageOptions, ImportAnkiPackageRequest
from anki.import_export_pb2 import ImportAnkiPackageUpdateCondition

UPDATE_ALWAYS = ImportAnkiPackageUpdateCondition.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_ALWAYS

ROOT = Path(__file__).resolve().parent.parent
DECK = "English Trainer"
NOTETYPE = "English Trainer"
KEEP_BACKUPS = 5
_spec = importlib.util.spec_from_file_location(
    "et_pacing", ROOT / "anki-addon" / "english_trainer_tts" / "pacing.py")
pacing = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pacing)
sys.path.insert(0, str(ROOT))


def _row_order() -> dict:
    """GUID -> position in words.csv. From dist/guids.txt (written by build.py; works inside Anki, which has no
    genanki), else computed with build.note_guid."""
    p = ROOT / "dist" / "guids.txt"
    if p.exists():
        return {g: i for i, g in enumerate(p.read_text(encoding="utf-8").split())}
    from build import note_guid  # same GUID as the package: explicit or derived from English
    with open(ROOT / "data" / "words.csv", encoding="utf-8-sig", newline="") as f:
        return {note_guid(r): i for i, r in enumerate(csv.DictReader(f))}

# Deck options, set ONCE when the preset is created (later changes in Anki are kept).
PRESET = "English Trainer"
PRESET_SETTINGS = {
    "new_per_day": 30,        # 10 words x 3 cards (RU→EN, EN→RU, context)
    "reviews_per_day": 9999,  # never cap reviews: a capped queue turns into a backlog
    "bury_siblings": True,    # one card of a word per day: the next one must be real recall
    "desired_retention": 0.90,
    "learning_steps": [1.0, 10.0],
    "relearning_steps": [10.0],
    "leech_fails": 8,
}


def anki_running():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq anki.exe"], capture_output=True, text=True).stdout
    return "anki.exe" in out.lower()


def find_collection():
    found = sorted(Path(os.environ["APPDATA"], "Anki2").glob("*/collection.anki2"))
    if len(found) != 1:
        raise SystemExit(f"Найдено профилей: {len(found)}. Укажи путь к collection.anki2 явно.")
    return found[0]


def backup(path):
    bdir = ROOT / "backups"
    bdir.mkdir(exist_ok=True)
    dest = bdir / f"collection-{time.strftime('%Y%m%d-%H%M%S')}.anki2"
    shutil.copy2(path, dest)
    for ext in ("-wal", "-shm"):  # uncheckpointed changes live here
        side = Path(str(path) + ext)
        if side.exists():
            shutil.copy2(side, Path(str(dest) + ext))
    olds = sorted(bdir.glob("collection-*.anki2"))[:-KEEP_BACKUPS]
    for o in olds:
        for f in (o, Path(str(o) + "-wal"), Path(str(o) + "-shm")):
            f.unlink(missing_ok=True)
    return dest


def ensure_preset(col, did):
    """Give the deck its own options preset (not shared with other decks). Returns a note or ''."""
    conf = col.decks.config_dict_for_deck_id(did)
    if conf["name"] == PRESET:
        return ""
    existing = next((c for c in col.decks.all_config() if c["name"] == PRESET), None)
    if existing is None:
        new = col.decks.add_config_returning_id(PRESET, clone_from=conf)
        c = col.decks.get_config(new)
        st = PRESET_SETTINGS
        c["new"]["perDay"] = st["new_per_day"]
        c["new"]["delays"] = st["learning_steps"]
        c["new"]["bury"] = st["bury_siblings"]
        c["rev"]["perDay"] = st["reviews_per_day"]
        c["rev"]["bury"] = st["bury_siblings"]
        c["buryInterdayLearning"] = st["bury_siblings"]
        c["lapse"]["delays"] = st["relearning_steps"]
        c["lapse"]["leechFails"] = st["leech_fails"]
        c["lapse"]["leechAction"] = 1  # tag only, never suspend
        c["desiredRetention"] = st["desired_retention"]
        col.decks.update_config(c)
        existing = c
    deck = col.decks.get(did)
    deck["conf"] = existing["id"]
    col.decks.save(deck)
    return f"настройки колоды: свой пресет «{PRESET}» (30 новых/день, без лимита повторений, родственные карточки откладываются)"


def progress(col, nt_id):
    """Studied cards and their scheduling — must not change."""
    rows = col.db.all(f"select c.id, c.type, c.queue, c.ivl, c.reps, c.lapses from cards c "
                      f"join notes n on c.nid = n.id where n.mid = {nt_id} and c.type != 0")
    return {r[0]: tuple(r[1:]) for r in rows}


def remove_deleted_words(col, keep_guids):
    """Delete notes of our note type whose GUID is no longer in words.csv. Returns their card ids."""
    nids = col.find_notes(f'"note:{NOTETYPE}"')
    gone = [n for n in nids if col.get_note(n).guid not in keep_guids]
    if not gone:
        return []
    if len(gone) > max(30, len(nids) // 4):  # looks like a GUID mismatch, not a deliberate deletion
        print(f"ВНИМАНИЕ: {len(gone)} слов в Anki нет в words.csv — слишком много, ничего не удаляю.")
        return []
    words = sorted(col.get_note(n)["English"] for n in gone)
    cids = [c for n in gone for c in col.card_ids_of_note(n)]
    col.remove_notes(gone)
    print(f"удалено слов, которых больше нет в words.csv: {len(gone)} ({', '.join(words[:12])}"
          f"{' …' if len(words) > 12 else ''})")
    return cids


def apply_to(col) -> str:
    """Import dist/English_Trainer.apkg into an open collection (from apply() or from the add-on inside Anki)."""
    msgs = []

    def say(*a):
        msgs.append(" ".join(str(x) for x in a))

    nt = col.models.by_name(NOTETYPE)
    before = progress(col, nt["id"]) if nt else {}
    n_before = len(col.find_notes(f'"note:{NOTETYPE}"')) if nt else 0
    schema_before = col.db.scalar("select scm from col")
    col.import_anki_package(ImportAnkiPackageRequest(
        package_path=str(ROOT / "dist" / "English_Trainer.apkg"),
        # words.csv is the single source: notes and templates are always updated from it
        # (with "if newer" a note-type change bumps every note's mtime and the import skips them all)
        options=ImportAnkiPackageOptions(with_scheduling=False, merge_notetypes=True,
                                         update_notes=UPDATE_ALWAYS, update_notetypes=UPDATE_ALWAYS)))
    nt = col.models.by_name(NOTETYPE)
    did = col.decks.id_for_name(DECK)

    cids = list(col.find_cards(f'"note:{NOTETYPE}"'))
    # a filtered deck («Ещё занятие») is emptied the proper way (cards go home with their schedule) and kept
    for d in {col.get_card(c).did for c in cids} - {did}:
        if col.decks.get(d, default=False) and col.decks.get(d).get("dyn"):
            col.sched.empty_filtered_deck(d)
    old_decks = {col.get_card(c).did for c in cids} - {did}
    col.set_deck(cids, did)
    for d in old_decks:
        if not col.find_cards(f"did:{d}") and not col.decks.get(d).get("dyn"):
            col.decks.remove([d])
    preset_note = ensure_preset(col, did)

    order = _row_order()
    removed = remove_deleted_words(col, set(order))
    for c in removed:
        before.pop(c, None)
    new = [col.get_card(c) for c in col.find_cards(f'"note:{NOTETYPE}" is:new')]
    new.sort(key=lambda c: (order.get(c.note().guid, 10**6), c.ord))
    col.sched.reposition_new_cards([c.id for c in new], starting_from=0, step_size=1,
                                   randomize=False, shift_existing=False)
    pace = pacing.apply(col)
    new.sort(key=lambda c: col.get_card(c.id).due)

    after = progress(col, nt["id"])
    changed = [c for c in before if before[c] != after.get(c)]
    assert not changed, "progress changed!"
    n_after = len(col.find_notes(f'"note:{NOTETYPE}"'))
    nxt = []
    for c in new:
        w = c.note()["English"]
        if w not in nxt:
            nxt.append(w)
        if len(nxt) == 5:
            break
    say(f"колода '{DECK}': {n_after} слов ({n_after - n_before:+d}), изучается {len(after)} карточек — прогресс сохранён")
    say("следующие новые слова:", ", ".join(nxt))
    if pace:
        say(f"сложные слова (B2-C1): примерно каждое {pace['every']}-е новое"
              f"{' (приторможено: сейчас даются тяжело)' if pace['braked'] else ''}")
    if preset_note:
        say(preset_note)
    if col.db.scalar("select scm from col") != schema_before:
        say("")
        say("!!! Изменилась структура карточек (новый шаблон/поле). При следующей синхронизации")
        say("!!! Anki спросит направление: на КОМПЬЮТЕРЕ выбери «Отправить в AnkiWeb»,")
        say("!!! затем на ТЕЛЕФОНЕ — «Загрузить из AnkiWeb».")
    return chr(10).join(msgs)


def apply(path):
    path = Path(path)
    print("резервная копия:", backup(path))
    col = Collection(str(path))
    try:
        print(apply_to(col))
    finally:
        col.close()


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if anki_running() and "--ignore-running" not in sys.argv:
        print("Anki открыт — коллекцию не трогаю.")
        print("Либо импортируй вручную: Файл → Импорт → dist\\English_Trainer.apkg")
        print("Либо выйди из Anki (значок Anki в трее → «Выход») и запусти update.bat ещё раз (тогда и порядок новых слов обновится).")
        sys.exit(0)
    apply(args[0] if args else find_collection())
