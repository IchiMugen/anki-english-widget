"""Find example translations that say MORE than the English line (owner, 2026-11-30).

A subtitle / TED translator saw the video: "But a lot of people don't love it so much" became
«Но многие не любят смотреть телевизор» — "it" was resolved from the scene. On a card the English line stands
alone, so the Russian must not add what the English does not say.

How: a word-translation table learned from the parallel corpora on disk (TED2020 + OpenSubtitles en-ru,
Dice coefficient over sentence pairs, lemmas: NLTK WordNet / pymorphy3). For each example every Russian content
word must have a partner in the English line. A word with no partner there but one in the neighbouring lines
(before / after) is context brought in from the video — the case above.

    python tools/ctx_check.py            # -> data/corpus/reports/ctx_check.tsv + counts
The table is cached in corpus_raw/ctx_dice.pkl (delete it to rebuild).
"""
from __future__ import annotations

import collections
import json
import pickle
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "data" / "corpus" / "examples.jsonl"
CACHE = ROOT / "corpus_raw" / "ctx_dice.pkl"
OUT = ROOT / "data" / "corpus" / "reports" / "ctx_check.tsv"
TED = ROOT / "corpus_raw" / "ted2020" / "TED2020.en-ru"
SUBS = ROOT / "corpus_raw" / "opensubtitles" / "OpenSubtitles.en-ru"
SUB_LINES = 3_000_000

EN_RE = re.compile(r"[a-z]+(?:'[a-z]+)?")
RU_RE = re.compile(r"[а-яё]+(?:-[а-яё]+)?")
RU_CONTENT = {"NOUN", "INFN", "VERB", "ADJF", "ADJS", "PRTF", "PRTS", "GRND"}

_morph = None
_ru_cache: dict = {}
_en_cache: dict = {}


def ru_lemmas(text: str) -> list[str]:
    global _morph
    if _morph is None:
        import pymorphy3
        _morph = pymorphy3.MorphAnalyzer()
    out = []
    for w in RU_RE.findall(text.lower().replace("ё", "е")):
        r = _ru_cache.get(w)
        if r is None:
            p = _morph.parse(w)[0]
            r = _ru_cache[w] = (p.normal_form.replace("ё", "е") if p.tag.POS in RU_CONTENT else "")
        if r:
            out.append(r)
    return out


def en_lemmas(text: str) -> set[str]:
    from nltk.stem import WordNetLemmatizer
    global _wnl
    try:
        _wnl
    except NameError:
        _wnl = WordNetLemmatizer()
    out = set()
    for w in EN_RE.findall(text.lower()):
        w = w.split("'")[0]
        r = _en_cache.get(w)
        if r is None:
            r = _en_cache[w] = {w, _wnl.lemmatize(w, "n"), _wnl.lemmatize(w, "v"), _wnl.lemmatize(w, "a")}
        out |= r
    return out


def load_examples() -> list[dict]:
    return [json.loads(l) for l in EXAMPLES.open(encoding="utf-8")]


def pairs():
    def read(base, limit=None):
        with open(str(base) + ".en", encoding="utf-8", errors="replace") as fe, \
                open(str(base) + ".ru", encoding="utf-8", errors="replace") as fr:
            for i, (e, r) in enumerate(zip(fe, fr)):
                if limit and i >= limit:
                    return
                yield e, r
    yield from read(TED)
    yield from read(SUBS, SUB_LINES)


def build_table(examples):
    en_v, ru_v = set(), set()
    for x in examples:
        if x.get("ru"):
            en_v |= en_lemmas(" ".join((x["quote"], x.get("before") or "", x.get("after") or "")))
            ru_v |= set(ru_lemmas(x["ru"]))
    fe, fr, co = collections.Counter(), collections.Counter(), collections.Counter()
    for n, (e, r) in enumerate(pairs()):
        if n % 500_000 == 0:
            print("  parallel lines:", n, file=sys.stderr)
        es = en_lemmas(e) & en_v
        rs = set(ru_lemmas(r)) & ru_v
        if not es or not rs or len(es) > 40 or len(rs) > 25:
            continue
        fe.update(es)
        fr.update(rs)
        co.update((a, b) for a in es for b in rs)
    return fe, fr, co


def table(examples):
    if CACHE.exists():
        return pickle.loads(CACHE.read_bytes())
    t = build_table(examples)
    CACHE.write_bytes(pickle.dumps(t))
    return t


def main():
    examples = load_examples()
    fe, fr, co = table(examples)
    by_ru = collections.defaultdict(dict)
    for (e, r), c in co.items():
        if c >= 2:
            by_ru[r][e] = 2 * c / (fe[e] + fr[r])

    def partner(r, ens) -> float:
        d = by_ru.get(r, {})
        return max((d.get(e, 0.0) for e in ens), default=0.0)

    GOOD = 0.04
    rows, cnt = [], collections.Counter()
    for x in examples:
        if not x.get("ru"):
            continue
        q = en_lemmas(x["quote"])
        ctx = en_lemmas((x.get("before") or "") + " " + (x.get("after") or "")) - q
        extra_ctx, extra = [], []
        for r in dict.fromkeys(ru_lemmas(x["ru"])):
            if fr.get(r, 0) < 20:          # too rare to judge
                continue
            sq = partner(r, q)
            if sq >= GOOD:
                continue
            sc = partner(r, ctx)
            if sc >= GOOD and sc > 2 * sq:
                extra_ctx.append(r)
            elif sq < GOOD / 4:
                extra.append(r)
        kind = "context" if extra_ctx else ("loose" if len(extra) >= 2 else "")
        cnt[kind or "ok"] += 1
        if kind:
            rows.append((kind, x["id"], x["word"], ",".join(extra_ctx), ",".join(extra), x["quote"], x["ru"],
                         (x.get("before") or "")[-160:]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        f.write("kind\tid\tword\tfrom_context\tunmatched\tquote\tru\tbefore\n")
        for r in rows:
            f.write("\t".join(s.replace("\t", " ").replace("\n", " ") for s in r) + "\n")
    print(dict(cnt), "->", OUT)


if __name__ == "__main__":
    main()
