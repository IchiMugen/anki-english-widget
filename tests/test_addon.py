"""Load the TTS add-on against the real aqt/anki modules (no GUI) and check:
player ranking, persistent worker, priority (on-demand beats background),
text collection from a real collection.

    <venv with aqt>\\python tests/test_addon.py
"""
import importlib.util
import os
import sys
import tempfile
import time
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADDON = ROOT / "anki-addon" / "english_trainer_tts"
CFG = {"enabled": True, "python": str(ROOT / ".venv" / "Scripts" / "python.exe"),
       "model": str(ROOT / "voices" / "en_US-lessac-high.onnx"), "speed": 1.0}

from aqt.qt import QApplication  # noqa: E402

app = QApplication.instance() or QApplication(sys.argv)
import aqt  # noqa: E402
from anki.collection import Collection, ImportAnkiPackageOptions, ImportAnkiPackageRequest  # noqa: E402
from anki.sound import TTSTag  # noqa: E402

aqt.mw = types.SimpleNamespace(
    addonManager=types.SimpleNamespace(getConfig=lambda name: CFG),
    taskman=types.SimpleNamespace(run_in_background=lambda *a, **k: None, run_on_main=lambda f: f()),
    col=None,
)
spec = importlib.util.spec_from_file_location("english_trainer_tts", ADDON / "__init__.py",
                                              submodule_search_locations=[str(ADDON)])
mod = importlib.util.module_from_spec(spec)
sys.modules["english_trainer_tts"] = mod
spec.loader.exec_module(mod)
mod.CACHE = tempfile.mkdtemp()

from aqt.sound import av_player  # noqa: E402

try:
    player = av_player.players[-1]
    assert isinstance(player, mod.PiperPlayer), "player not registered"
    tag = lambda text, lang="en_US": TTSTag(field_text=text, lang=lang, voices=[], speed=1.0, other_args=[])
    assert player.rank_for_tag(tag("x")) == 50 and player.rank_for_tag(tag("x", "ru_RU")) is None
    print("ranking OK: English -> Piper (50), other languages untouched")

    t0 = time.time()
    player._play(tag("to come up with; придумать"))
    print(f"first word (starts worker, loads model): {time.time() - t0:.2f}s")
    t0 = time.time()
    player._play(tag("reluctant"))
    print(f"next word (worker already running): {time.time() - t0:.2f}s")

    col = Collection(tempfile.mkdtemp() + "/c.anki2")
    col.import_anki_package(ImportAnkiPackageRequest(package_path=str(ROOT / "dist" / "English_Trainer.apkg"),
                                                     options=ImportAnkiPackageOptions()))
    texts = mod._collect_texts(col)
    col.close()
    print(f"collected {len(texts)} texts from the deck")
    texts = texts[:60]  # a sample is enough to test the queue
    for t in texts:  # background pre-generation
        mod.ENGINE.request(t, mod.BACKGROUND)
    time.sleep(0.5)
    t0 = time.time()
    path, ev = mod.ENGINE.request("this word was not in the queue", mod.NOW)
    ev.wait(30)
    dt = time.time() - t0
    print(f"on-demand word while {len(texts)} are queued in background: {dt:.2f}s")
    assert os.path.exists(path) and dt < 3, "on-demand request was not prioritised"

    t0 = time.time()
    _, last = mod.ENGINE.request(texts[-1], mod.BACKGROUND)
    last.wait(600)
    missing = [t for t in texts if not os.path.exists(mod._cache_path(t))]
    print(f"background pre-generation of {len(texts)} words: {time.time() - t0:.1f}s, missing {len(missing)}")
    assert not missing
    t0 = time.time()
    player._play(tag(texts[5]))
    print(f"cached word: {(time.time() - t0) * 1000:.0f} ms")
finally:
    mod.ENGINE.shutdown()
print("ALL ADDON CHECKS PASSED")
