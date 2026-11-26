"""Language Registry: the languages the corpus pipeline supports and their profiles.

A profile module provides: CODE, NAME, TARGET (the learner's language), SOURCES (source kinds,
see corpus/sources.py), TOKEN, heads(unit), pattern(unit), sentences(text), quality(sentence, ru),
clean_enough(sentence, ru), pos_ok(unit, sentence, form), ru_matches(target_line, alternatives).
The learning engine (cards) never imports a profile: it only reads verified examples.
"""
from __future__ import annotations

import importlib

LANGUAGES = {"en": "corpus.lang.en"}          # add "de": "corpus.lang.de" etc. — no other code changes


def get(code: str):
    if code not in LANGUAGES:
        raise KeyError(f"language {code!r} is not registered (corpus/lang/__init__.py)")
    return importlib.import_module(LANGUAGES[code])
