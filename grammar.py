"""Basic grammar on the card (owner, 2026-11-30): the word studied is «видеть / to see», the example says «saw» —
after the answer the card says which form it is and why: «saw — прошедшее время неправильного глагола see
(see · saw · seen)». Built from the irregular-verb table of corpus/lang/en.py and the regular English rules;
an example whose form is not recognised gets no note (never a guess).

    note("to see", "verb", "saw")  -> "saw — прошедшее время неправильного глагола see (see · saw · seen)"
"""
from __future__ import annotations

import re

from corpus.lang.en import IRREG, noun_forms

VERBISH = {"verb", "phrasal", "linking", "idiom", "phrase", "other"}
PLURAL_IRREG = {"man": "men", "woman": "women", "child": "children", "person": "people", "foot": "feet",
                "tooth": "teeth", "mouse": "mice", "goose": "geese", "life": "lives", "wife": "wives",
                "knife": "knives", "half": "halves", "leaf": "leaves", "wolf": "wolves", "shelf": "shelves",
                "thief": "thieves", "crisis": "crises", "analysis": "analyses", "phenomenon": "phenomena",
                "criterion": "criteria", "medium": "media", "datum": "data"}
COMPARE_IRREG = {"good": ("better", "best"), "well": ("better", "best"), "bad": ("worse", "worst"),
                 "badly": ("worse", "worst"), "far": ("further", "furthest"), "little": ("less", "least"),
                 "much": ("more", "most"), "many": ("more", "most")}
BE = {"am": "настоящее время, я (I am)", "is": "настоящее время, он/она/оно (he is)",
      "are": "настоящее время, мы/вы/они (they are)", "was": "прошедшее время, ед. ч. (I/he was)",
      "were": "прошедшее время, мн. ч. и you (they were)", "been": "3-я форма (have been)",
      "being": "форма на -ing (is being)"}
DOUBLE = re.compile(r"^(?:[^aeiou]*[aeiou])[bdgklmnprt]$")


def _irreg(v: str) -> tuple[str, str] | None:
    """(past, past participle) of an irregular verb."""
    if v not in IRREG or v == "be":
        return None
    toks = [t for t in IRREG[v].split() if not t.endswith("ing")]
    if v in ("have", "do", "go", "fly"):
        toks = [t for t in toks if t not in ("has", "does", "goes", "flies")]
    if v == "lie":
        toks = ["lay", "lain"]
    if not toks:
        return None
    return toks[0], (toks[1] if len(toks) > 1 else toks[0])


def _third(v: str) -> str:
    if v in ("have",):
        return "has"
    if re.search(r"(s|sh|ch|x|z|o)$", v):
        return v + "es"
    if re.search(r"[^aeiou]y$", v):
        return v[:-1] + "ies"
    return v + "s"


def _ing(v: str) -> set[str]:
    out = {v + "ing"}
    if v.endswith("ie"):
        out.add(v[:-2] + "ying")
    if v.endswith("e") and not v.endswith(("ee", "ye", "oe")):
        out.add(v[:-1] + "ing")
    if DOUBLE.match(v):
        out.add(v + v[-1] + "ing")
    return out


def _ed(v: str) -> set[str]:
    out = {v + "ed"}
    if v.endswith("e"):
        out.add(v + "d")
    if re.search(r"[^aeiou]y$", v):
        out.add(v[:-1] + "ied")
    if DOUBLE.match(v):
        out.add(v + v[-1] + "ed")
    return out


def _verb(head: str, f: str) -> str:
    if head == "be":
        return f"{f} — форма глагола be: {BE[f]}" if f in BE else ""
    if f in _ing(head):
        return f"{f} — форма на -ing от {head}: действие в процессе (is {f}) или само действие как существительное"
    if f == _third(head) or (head == "do" and f == "does") or (head == "go" and f == "goes"):
        return f"{f} — настоящее время для he / she / it: {head} → {f}"
    ir = _irreg(head)
    if ir:
        past, pp = ir
        table = f"({head} · {past} · {pp})"
        if f == past and f == pp:
            return f"{f} — прошедшее время и 3-я форма неправильного глагола {head} {table}"
        if f == past:
            return f"{f} — прошедшее время неправильного глагола {head} {table}"
        if f == pp:
            return f"{f} — 3-я форма неправильного глагола {head} {table}: have {f}, was {f}"
        return ""
    if f in _ed(head):
        return f"{f} — прошедшее время или 3-я форма: правильный глагол, + -ed ({head} → {f})"
    return ""


def note(en: str, pos: str | None, target: str) -> str:
    """Russian note on the form of the studied word in an example, or "" (same form / not recognised)."""
    base = re.sub(r"^to\s+", "", (en or "").strip().lower())
    t = (target or "").strip().lower().replace("’", "'")
    if not base or not t or t == base:
        return ""
    bw, tw = base.split(), t.split()
    head, f = bw[0], tw[0]
    pos = (pos or "").lower()
    if pos == "phrasal" and len(bw) == 2 and len(tw) == 3 and tw[2] == bw[1]:
        # bring it up: a short pronoun goes between the verb and its particle
        split = f"{t}: короткое слово (it, him, this…) встаёт между глаголом и частицей ({base} → {t})"
        form = _verb(head, f) if f != head else ""
        return split + ("; " + form if form else "")
    if f == head:
        return ""
    if len(bw) > 1 and len(tw) == len(bw) and tw[1:] != bw[1:]:
        return ""                                   # a different phrase, not just another form of its verb
    is_verb = pos in VERBISH and (en.strip().lower().startswith("to ") or pos in ("verb", "phrasal", "linking"))
    if is_verb:
        return _verb(head, f)
    if len(bw) > 1:
        return ""
    if pos == "noun":
        if PLURAL_IRREG.get(head) == f:
            return f"{f} — множественное число от {head} (особая форма)"
        if f in noun_forms(head):
            return f"{f} — множественное число от {head}"
        return ""
    if pos == "adj" and f in (head + "ly", head[:-1] + "ily", head[:-2] + "ly", head + "ally"):
        return f"{f} — наречие от {head} (+ -ly): отвечает на вопрос «как?»"
    if pos in ("adj", "adv"):
        if head in COMPARE_IRREG:
            c, s = COMPARE_IRREG[head]
            if f == c:
                return f"{f} — сравнительная степень от {head} ({head} · {c} · {s})"
            if f == s:
                return f"{f} — превосходная степень от {head} ({head} · {c} · {s})"
            return ""
        stem = head[:-1] + "i" if re.search(r"[^aeiou]y$", head) else head[:-1] if head.endswith("e") else head
        dbl = head + head[-1] if DOUBLE.match(head) else head
        if f in (stem + "er", dbl + "er", head + "r"):
            return f"{f} — сравнительная степень от {head} («более …»)"
        if f in (stem + "est", dbl + "est", head + "st"):
            return f"{f} — превосходная степень от {head} («самый …»)"
    return ""
