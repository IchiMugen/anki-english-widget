"""Import dist/English_Trainer.apkg into a throw-away collection with the official
`anki` module and check structure, rendering and FSRS scheduling.

    pip install anki        (in a separate venv)
    python tests/verify_apkg.py [out_dir_for_rendered_html]
"""
import re
import sys
import tempfile
from pathlib import Path

from anki.collection import Collection, ImportAnkiPackageRequest, ImportAnkiPackageOptions

ROOT = Path(__file__).resolve().parent.parent
APKG = ROOT / "dist" / "English_Trainer.apkg"
out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else None
PLAY = ('<a class="replay-button soundLink" href="#"><svg class="playImage" viewBox="0 0 64 64">'
        '<circle cx="32" cy="32" r="29"/><path d="M56.502,32.301l-37.502,20.101l0.329,-40.804l37.173,20.703Z"/></svg></a>')

tmp = Path(tempfile.mkdtemp())
col = Collection(str(tmp / "collection.anki2"))
try:
    col.import_anki_package(ImportAnkiPackageRequest(
        package_path=str(APKG), options=ImportAnkiPackageOptions(with_scheduling=False)))

    nt = col.models.by_name("English Trainer")
    assert nt, "note type missing"
    fields = [f["name"] for f in nt["flds"]]
    assert fields == ["English", "Russian", "Example", "Audio", "WrongEN", "WrongRU", "Explanation", "Hint", "Data"], fields
    assert [t["name"] for t in nt["tmpls"]] == ["RU → EN", "EN → RU", "Контекст"]
    did = col.decks.id_for_name("English Trainer")
    cids = col.find_cards(f"did:{did}")
    nids = col.find_notes(f"did:{did}")
    print(f"note type OK, deck OK: {len(nids)} notes, {len(cids)} cards")
    import csv
    rows_csv = list(csv.DictReader(open(ROOT / "data" / "words.csv", encoding="utf-8-sig")))
    n_ex = len(rows_csv)   # build.py always fills Example (a real quote or "—"), so every word has its context card
    assert len(nids) == len(rows_csv) and len(cids) == 2 * len(nids) + n_ex, (len(cids), len(nids), n_ex)

    # Rendering through Anki's real template engine
    for cid in cids:
        c = col.get_card(cid)
        q, a = c.question(), c.answer()
        assert "{{" not in q and "{{" not in a, "unrendered field tag"
        assert 'id="et-root"' in q and 'data-side="front"' in q
        assert 'data-side="back"' in a
        en_ru = c.template()["name"] == "EN → RU"
        assert bool(c.question_av_tags()) == en_ru, "front audio must only be on EN→RU"
        assert c.answer_av_tags(), "back must have audio"
    print("rendering OK (both sides, both directions, audio placement)")

    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        css = nt["css"]
        for i, cid in enumerate(cids[:4]):
            c = col.get_card(cid)
            for side, html in (("front", c.question()), ("back", c.answer())):
                html = re.sub(r"\[anki:play:\w:\d+\]", PLAY, html)
                (out_dir / f"anki_{i}_{side}.html").write_text(
                    f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                    f'<style>{css}</style><body class="card card{c.ord + 1}">{html}</body>', encoding="utf-8")
        print(f"rendered HTML written to {out_dir}")

    # FSRS: enable and answer a card through the normal scheduler
    col.set_config("fsrs", True)
    col.sched.extend_limits(0, 0)
    col.decks.select(did)
    card = col.sched.getCard()
    assert card, "no card due"
    states = col._backend.get_scheduling_states(card.id)
    col.sched.answerCard(card, 3)  # Good
    card.load()
    print(f"FSRS OK: answered Good -> type={card.type}, due in queue {card.queue}, "
          f"memory_state={'yes' if card.memory_state else 'no'}")
    assert card.memory_state is not None, "FSRS memory state not set"
finally:
    col.close()
print("ALL CHECKS PASSED")
