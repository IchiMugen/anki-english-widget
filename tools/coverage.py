"""Vocabulary coverage of the real examples: which words of the card sentences are not in the deck.

    .venv\\Scripts\\python.exe tools\\coverage.py            -> report data/coverage.md + data/coverage_missing.tsv

Rule (owner, 2026-11-28): every word or phrase met in the examples must be in the dictionary, except the
ones left out on purpose — very easy words (EASY: the most frequent NGSL lemmas + basic concrete words)
and transparent cognates (decided by hand when a batch is written; listed in data/coverage_skip.txt).

For each example: tokens → part of speech (NLTK) → lemma (WordNet) → known if the lemma is a deck
headword (single word, "to <verb>", or a word of a phrase entry), easy, skipped, a name or a number.
Also written per example for the cards (units.example_difficulty): how many unknown words it has and how
many deck words that come later in the learning order — the card shows the easiest sentences first.
"""
from __future__ import annotations

import csv
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
import units  # noqa: E402

NGSL = ROOT / "corpus_raw" / "ngsl" / "NGSL_12_stats.csv"
FAMILIES = ROOT / "corpus_raw" / "ngsl" / "NGSL_12_lemmatized_for_teaching.csv"   # head,form,form…
SKIP = ROOT / "data" / "coverage_skip.txt"
EASY_RANK = 300          # the 300 most frequent NGSL lemmas: function words and the most basic vocabulary
EASY_EXTRA = """
ok okay yeah yes no hey hi hello oh uh um ah wow please sorry thanks thank mr mrs ms dr mom mum dad mommy daddy
th de al co non anti semi ndash mph mm huh hmm emily etc ex pro ok
someone somebody anyone anybody everyone everybody noone nobody something anything everything nothing myself yourself himself herself itself ourselves yourselves themselves forever upon per shall
gonna wanna gotta ain't y'all ya cause 'cause till
one two three four five six seven eight nine ten eleven twelve twenty thirty forty fifty hundred thousand
million billion first second third fourth fifth half dozen
""".split()


def families() -> dict[str, str]:
    """form -> NGSL headword (did/didn/done -> do, your/yours -> you, children -> child)."""
    fam = {}
    if FAMILIES.exists():
        for line in FAMILIES.read_text(encoding="utf-8").splitlines():
            if line.startswith("#") or not line.strip():
                continue
            parts = [p.strip().lower() for p in line.split(",") if p.strip()]
            for f in parts:
                fam.setdefault(f, parts[0])
    return fam
TOKEN = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)?")
CONTRACTION = {"n't": None, "'s": None, "'re": None, "'ve": None, "'ll": None, "'d": None, "'m": None}


def _wn():
    from nltk.stem import WordNetLemmatizer
    return WordNetLemmatizer()


def _pos(tag: str) -> str:
    return {"V": "v", "N": "n", "J": "a", "R": "r"}.get(tag[:1], "n")


FAM: dict[str, str] = {}


def deck_lemmas() -> tuple[set[str], dict[str, int]]:
    """Every lemma the deck teaches, and its first position in the learning order (row index)."""
    rows = build.read_rows(build.WORDS) if False else list(csv.DictReader(open(build.WORDS, encoding="utf-8-sig")))
    known, order = set(), {}
    for i, r in enumerate(rows):
        for alt in build.alts(r["English"]):
            words = [w for w in re.findall(r"[a-z]+(?:'[a-z]+)?", alt.lower()) if w not in ("to", "sb", "sth", "one's", "smb")]
            for w in words if len(words) <= 1 else words:
                known.add(w)
                order.setdefault(w, i)
    return known, order


def easy() -> set[str]:
    s = set(EASY_EXTRA)
    if NGSL.exists():
        for k, row in enumerate(csv.DictReader(open(NGSL, encoding="utf-8-sig"))):
            if k < EASY_RANK:
                s.add(row["Lemma"].lower())
    return s


def skipped() -> set[str]:
    if not SKIP.exists():
        return set()
    return {w.lower() for ln in SKIP.read_text(encoding="utf-8").splitlines() for w in ln.split("#")[0].split()}


def analyse(sentence: str, wn, tagger) -> list[tuple[str, str, str]]:
    """[(surface, tag, lemma)] for the content tokens of a sentence (names and numbers dropped)."""
    toks = TOKEN.findall(sentence.replace("’", "'"))
    def base(t):
        lt = t.lower()
        if lt in ("can't", "won't", "shan't"):
            return {"can't": "can", "won't": "will", "shan't": "shall"}[lt]
        if lt.endswith("n't"):
            return t[:-3]
        return t.split("'")[0] if lt.endswith(("'s", "'re", "'ve", "'ll", "'d", "'m")) else t
    toks = [base(t) for t in toks]
    tagged = tagger(toks)
    out = []
    for i, (w, tag) in enumerate(tagged):
        if not w or tag in ("NNP", "NNPS") or (w[0].isupper() and i > 0 and tag.startswith("NN")):
            continue
        lw = w.lower()
        lem = FAM.get(lw) or wn.lemmatize(lw, _pos(tag))
        out.append((w, tag, FAM.get(lem, lem)))
    return out


def main() -> int:
    from nltk import pos_tag
    wn = _wn()
    FAM.update(families())
    known, order = deck_lemmas()
    known |= {FAM.get(w, w) for w in list(known)}
    order.update({FAM.get(w, w): i for w, i in list(order.items()) if FAM.get(w, w) not in order})
    ez, sk = easy(), skipped()
    U = units.load()
    Q = units.load_corpus()
    rows = list(csv.DictReader(open(build.WORDS, encoding="utf-8-sig")))
    pos_of_word = {build.note_guid(r): i for i, r in enumerate(rows)}
    miss = collections.Counter()
    miss_ex = {}
    per_example = {}
    full = total = 0
    for g, xs in Q.items():
        p = pos_of_word.get(g, 10 ** 6)
        for x in xs:
            total += 1
            unknown, later = [], 0
            target = set(re.findall(r"[a-z]+", (x.get("t") or "").lower()))
            for w, tag, lem in analyse(x["en"], wn, pos_tag):
                lw = w.lower()
                if lw in target or lem in target:
                    continue
                if lem in known or lw in known:
                    if order.get(lem, order.get(lw, 0)) > p:
                        later += 1
                    continue
                if lem in ez or lw in ez or lem in sk or lw in sk or len(lem) < 2:
                    continue
                unknown.append(lem)
                miss[lem] += 1
                miss_ex.setdefault(lem, x["en"])
            per_example[x["id"]] = {"u": len(unknown), "l": later}
            full += not unknown
    out = ROOT / "data" / "coverage_missing.tsv"
    with open(out, "w", encoding="utf-8", newline="") as f:
        f.write("lemma\texamples\tsample\n")
        for lem, n in miss.most_common():
            f.write(f"{lem}\t{n}\t{miss_ex[lem]}\n")
    (ROOT / "data" / "corpus" / "difficulty.json").write_text(json.dumps(per_example, separators=(",", ":")), encoding="utf-8")
    md = [f"# Покрытие примеров словарём",
          "",
          "Создаётся `tools/coverage.py`. Слово считается известным, если оно есть в колоде (или лёгкое / "
          "однокоренное — их список: топ-" + str(EASY_RANK) + " NGSL, `EASY_EXTRA`, `data/coverage_skip.txt`).",
          "",
          f"- примеров в карточках: {total}",
          f"- полностью понятных (все слова, кроме изучаемого, в колоде или лёгкие): {full} ({full * 100 // max(total, 1)}%)",
          f"- разных отсутствующих слов: {len(miss)}; встречаются в 3+ примерах: {sum(1 for n in miss.values() if n >= 3)}",
          "",
          "| слово | в примерах | пример |", "|---|---|---|"]
    md += [f"| {lem} | {n} | {miss_ex[lem][:90]} |" for lem, n in miss.most_common(150)]
    (ROOT / "data" / "coverage.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"examples {total}, fully understandable {full} ({full * 100 // max(total, 1)}%), "
          f"missing lemmas {len(miss)} (3+ examples: {sum(1 for n in miss.values() if n >= 3)}) -> data/coverage.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
