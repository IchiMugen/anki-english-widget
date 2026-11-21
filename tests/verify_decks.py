"""Import Advanced, study a card, then import Core — Advanced must stay untouched.

    <venv with anki>\\python tests/verify_decks.py
"""
import tempfile
from pathlib import Path

from anki.collection import Collection, ImportAnkiPackageOptions, ImportAnkiPackageRequest

ROOT = Path(__file__).resolve().parent.parent
col = Collection(tempfile.mkdtemp() + "/c.anki2")


def imp(name):
    col.import_anki_package(ImportAnkiPackageRequest(
        package_path=str(ROOT / "dist" / name), options=ImportAnkiPackageOptions(with_scheduling=False)))


def snapshot(deck):
    did = col.decks.id_for_name(deck)
    out = {}
    for cid in col.find_cards(f"did:{did}"):
        c = col.get_card(cid)
        out[cid] = (tuple(c.note().fields), c.did, c.type, c.queue, c.due, c.ivl, c.reps)
    return out


try:
    imp("English_Trainer.apkg")
    col.set_config("fsrs", True)
    adv = col.decks.id_for_name("English Trainer")
    col.decks.select(adv)
    card = col.sched.getCard()
    col.sched.answerCard(card, 3)  # some progress in Advanced
    before = snapshot("English Trainer")

    imp("English_Core.apkg")
    after = snapshot("English Trainer")
    assert before == after, "Advanced deck changed after importing Core!"
    print(f"Advanced untouched: {len(after)} cards, progress kept (reps={col.get_card(card.id).reps})")

    core = col.decks.id_for_name("English — Core")
    assert core, "Core deck missing"
    nids = col.find_notes(f"did:{core}")
    cids = col.find_cards(f"did:{core}")
    assert len(cids) == 2 * len(nids), "each Core note must have 2 cards"
    nt = {col.get_note(n).note_type()["name"] for n in nids}
    assert nt == {"English Trainer"}, nt
    print(f"Core: {len(nids)} notes, {len(cids)} cards, note type: {nt.pop()} (shared templates/settings)")

    first = sorted(cids, key=lambda c: (col.get_card(c).due, col.get_card(c).ord))[:4]
    print("first new cards:", [col.get_card(c).note()["English"] for c in first])
    assert col.get_card(first[0]).note()["English"] == "to be"

    for cid in cids[:50]:
        c = col.get_card(cid)
        q, a = c.question(), c.answer()
        assert 'id="et-root"' in q and 'data-side="back"' in a and "{{" not in q + a
    print("rendering OK")
    tags = sorted({t for n in nids for t in col.get_note(n).tags})
    print("tags:", tags)
finally:
    col.close()
print("ALL DECK CHECKS PASSED")
