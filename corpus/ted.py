"""Which TED talk a TED2020 line comes from.

The OPUS moses files (one sentence pair per line) carry no document ids, and their line order does
not follow the alignment XML, so a line is attributed by finding its text in the per-talk English
documents (OPUS TED2020 xml/en.zip: ted2020-<N>.xml, N = the talk id on ted.com/talks/view/id/N).
A quote is attributed only when exactly one talk contains it.
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET   # OPUS files we downloaded; expat does not fetch external entities
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
XML = ROOT / "corpus_raw" / "ted2020" / "xml" / "TED2020" / "xml" / "en"
CACHE = ROOT / "corpus_raw" / "ted2020" / "talks.json"
_DATA = None


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def detok(words: list[str]) -> str:
    s = " ".join(words)
    s = re.sub(r" ([,.!?;:%)\]}'’”]|n't|'s|'re|'ve|'ll|'d|'m)", r"\1", s)
    return re.sub(r"([(\[{“‘$]) ", r"\1", s).replace(" -- ", " — ")


def _load() -> dict:
    global _DATA
    if _DATA is not None:
        return _DATA
    if CACHE.exists():
        raw = json.loads(CACHE.read_text(encoding="utf-8"))
        _DATA = {"talks": {int(k): v for k, v in raw["talks"].items()},
                 "index": {k: set(v) for k, v in raw["index"].items()}}
        return _DATA
    talks, index = {}, {}
    for p in sorted(XML.glob("ted2020-*.xml")):
        tid = int(re.search(r"ted2020-(\d+)", p.name).group(1))
        sents = [detok([w.text or "" for w in s.iter("w")]) for s in ET.parse(p).getroot().iter("s")]
        talks[tid] = {"sents": sents, "flat": "".join(norm(s) for s in sents)}
        for s in sents:
            index.setdefault(norm(s)[:30], set()).add(tid)
    _DATA = {"talks": talks, "index": index}
    CACHE.write_text(json.dumps({"talks": talks, "index": {k: sorted(v) for k, v in index.items()}}),
                     encoding="utf-8")
    return _DATA


def talk_of(quote: str, full: bool = True) -> int | None:
    d = _load()
    q = norm(quote)
    if not q:
        return None
    cands = {t for t in d["index"].get(q[:30], set()) if q in d["talks"][t]["flat"]}
    if not cands and full:                          # the line starts mid-sentence: full scan
        cands = {t for t, v in d["talks"].items() if q in v["flat"]}
    return next(iter(cands)) if len(cands) == 1 else None


def context(talk: int, quote: str, n: int = 2) -> tuple[str, str]:
    """(before, after): up to n sentences around the quote inside the talk."""
    sents = _load()["talks"][talk]["sents"]
    q = norm(quote)
    ns = [norm(s) for s in sents]
    for i in range(len(sents)):
        acc = ""
        for j in range(i, min(i + 6, len(sents))):
            acc += ns[j]
            if acc == q or (j == i and q in acc):
                return " ".join(sents[max(0, i - n):i]), " ".join(sents[j + 1:j + 1 + n])
            if not q.startswith(acc):
                break
    return "", ""
