"""Language profile: English (learner's language: Russian).

Everything English-specific lives here: word forms, how a phrasal verb may be split ("take it for
granted"), sentence splitting, part-of-speech check, profanity filter, and how a Russian translation
of the source is compared with the unit's meanings. The pipeline (corpus/bulk.py, corpus/search.py)
only calls the functions listed in PROFILE; another language gets its own module with the same names
and its own rules (German: separable prefixes, cases; Romanian: enclitic articles, verb forms…).
"""
from __future__ import annotations

import re

CODE = "en"
NAME = "English"
TARGET = "ru"                                   # translations shown to the learner
SOURCES = ("ted", "sub", "gut", "wn")           # source kinds available for this language (sources.py)
TOKEN = re.compile(r"[a-z]+(?:['’][a-z]+)?(?:-[a-z]+)*")

IRREG = {
    "arise": "arose arisen", "awake": "awoke awoken", "be": "am is are was were been being",
    "bear": "bore borne born", "beat": "beat beaten", "become": "became become", "begin": "began begun",
    "bend": "bent", "bet": "bet", "bind": "bound", "bite": "bit bitten", "bleed": "bled", "blow": "blew blown",
    "break": "broke broken", "breed": "bred", "bring": "brought", "build": "built", "burn": "burnt burned",
    "burst": "burst", "buy": "bought", "catch": "caught", "choose": "chose chosen", "cling": "clung",
    "come": "came come", "cost": "cost", "creep": "crept", "cut": "cut", "deal": "dealt", "dig": "dug",
    "do": "did done does", "draw": "drew drawn", "dream": "dreamt dreamed", "drink": "drank drunk",
    "drive": "drove driven", "eat": "ate eaten", "fall": "fell fallen", "feed": "fed", "feel": "felt",
    "fight": "fought", "find": "found", "flee": "fled", "fly": "flew flown flies", "forbid": "forbade forbidden",
    "forget": "forgot forgotten", "forgive": "forgave forgiven", "freeze": "froze frozen",
    "get": "got gotten", "give": "gave given", "go": "went gone goes", "grind": "ground", "grow": "grew grown",
    "hang": "hung hanged", "have": "has had", "hear": "heard", "hide": "hid hidden", "hit": "hit",
    "hold": "held", "hurt": "hurt", "keep": "kept", "kneel": "knelt", "know": "knew known", "lay": "laid",
    "lead": "led", "lean": "leant leaned", "leap": "leapt leaped", "learn": "learnt learned", "leave": "left",
    "lend": "lent", "let": "let", "lie": "lay lain lying lied", "light": "lit lighted", "lose": "lost",
    "make": "made", "mean": "meant", "meet": "met", "mistake": "mistook mistaken", "pay": "paid",
    "prove": "proved proven", "put": "put", "quit": "quit", "read": "read", "ride": "rode ridden",
    "ring": "rang rung", "rise": "rose risen", "run": "ran run", "say": "said", "see": "saw seen",
    "seek": "sought", "sell": "sold", "send": "sent", "set": "set", "sew": "sewed sewn", "shake": "shook shaken",
    "shine": "shone", "shoot": "shot", "show": "showed shown", "shrink": "shrank shrunk", "shut": "shut",
    "sing": "sang sung", "sink": "sank sunk", "sit": "sat", "sleep": "slept", "slide": "slid",
    "speak": "spoke spoken", "speed": "sped", "spend": "spent", "spill": "spilt spilled", "spin": "spun",
    "spit": "spat", "split": "split", "spread": "spread", "spring": "sprang sprung", "stand": "stood",
    "steal": "stole stolen", "stick": "stuck", "sting": "stung", "stink": "stank stunk", "strike": "struck",
    "strive": "strove striven", "swear": "swore sworn", "sweep": "swept", "swim": "swam swum",
    "swing": "swung", "take": "took taken", "teach": "taught", "tear": "tore torn", "tell": "told",
    "think": "thought", "throw": "threw thrown", "understand": "understood", "undertake": "undertook undertaken",
    "upset": "upset", "wake": "woke woken", "wear": "wore worn", "weep": "wept", "win": "won", "wind": "wound",
    "withdraw": "withdrew withdrawn", "write": "wrote written", "overcome": "overcame overcome",
    "oversee": "oversaw overseen", "overtake": "overtook overtaken", "withstand": "withstood",
    "foresee": "foresaw foreseen", "mislead": "misled", "outgrow": "outgrew outgrown",
}
DOUBLE = re.compile(r"^(?:[^aeiou]*[aeiou])[bdgklmnprt]$")    # stop -> stopping (short one-syllable verbs)


def _ing(v: str) -> str:
    if v.endswith("ie"):
        return v[:-2] + "ying"
    if v.endswith("e") and not v.endswith(("ee", "ye", "oe")):
        return v[:-1] + "ing"
    if DOUBLE.match(v) and len(v) <= 4:
        return v + v[-1] + "ing"
    return v + "ing"


def verb_forms(v: str) -> set[str]:
    if v == "be":
        return {"be"} | set(IRREG["be"].split())
    out = {v, _ing(v)}
    if v in ("have", "do", "go"):                       # has / does / goes come from IRREG
        return out | set(IRREG[v].split())
    out.add(v + "es" if re.search(r"(s|sh|ch|x|z|o)$", v) else v[:-1] + "ies" if re.search(r"[^aeiou]y$", v) else v + "s")
    if v in IRREG:
        out |= set(IRREG[v].split())
    else:
        if v.endswith("e"):
            out.add(v + "d")
        elif re.search(r"[^aeiou]y$", v):
            out.add(v[:-1] + "ied")
        elif DOUBLE.match(v) and len(v) <= 4:
            out.add(v + v[-1] + "ed")
        else:
            out.add(v + "ed")
    return out


def noun_forms(n: str) -> set[str]:
    if re.search(r"(s|sh|ch|x|z)$", n):
        return {n, n + "es"}
    if re.search(r"[^aeiou]y$", n):
        return {n, n[:-1] + "ies"}
    if n.endswith("f"):
        return {n, n + "s", n[:-1] + "ves"}
    if n.endswith("fe"):
        return {n, n + "s", n[:-2] + "ves"}
    return {n, n + "s"}


def _clean(en: str) -> str:
    en = re.sub(r"\(.*?\)", "", en.lower())
    en = re.split(r"[/;,]", en)[0]
    en = re.sub(r"\b(sth|smth|sb|someone's|something|somebody|someone|one's)\b", " ", en)
    return " ".join(re.sub(r"^to ", "", en.strip()).split())


def is_verbal(u: dict) -> bool:
    return u["en"].lower().startswith("to ") or u.get("pos") in ("verb", "phrasal")


def heads(u: dict) -> set[str]:
    """Forms of the first word (index keys for the scan)."""
    en = _clean(u["en"])
    if not en:
        return set()
    words = en.split()
    first = words[0]
    if "-" in first and len(words) == 1:
        return {first, first.replace("-", ""), first + "s"}
    if is_verbal(u):
        hs = verb_forms(first)
    elif u.get("pos") == "noun" and len(words) == 1:
        hs = noun_forms(first)
    else:
        hs = {first}
    hs |= {f.split()[0].lower() for f in u.get("forms", []) if f}
    return {h for h in hs if h}


def pattern(u: dict) -> re.Pattern | None:
    """Regex for every form; phrasal verbs / phrases may have up to 3 words inside ("take it for granted")."""
    en = _clean(u["en"])
    if not en:
        return None
    if "-" in en and " " not in en:                            # trade-off / tradeoff / trade off (+s)
        p = re.escape(en).replace(r"\-", "[-‐‑ ]?") + "s?"
        return re.compile(r"(?<![\w'-])" + p + r"(?![\w-])", re.I)
    words = en.split()
    head = "(?:" + "|".join(re.escape(h) for h in sorted(heads(u), key=len, reverse=True)) + ")"
    if len(words) == 1:
        return re.compile(r"(?<![\w'-])" + head + r"(?![\w-])", re.I)
    # "a/the deadline": any determiner; the rest of the expression word by word
    rest = r"\s+".join("(?:" + DET + ")" if w in ("a", "an", "the") else re.escape(w) for w in words[1:])
    if u.get("pos") == "noun":
        rest += "s?"
    obj_slot = bool(re.search(r"\b(sb|sth|smb|someone|somebody|something)\b", u["en"].lower()))
    gap = (r"(?:\s+(?:" + OBJ + r"|" + ADV + r"|(?:" + DET + r")\s+[\w'-]+))?\s+"
           if is_verbal(u) and (u.get("pos") in ("phrasal", "phrase", "idiom") or obj_slot) else r"\s+")
    if first_is_be(u):                                     # I'm / you're / he's fed up with
        head = r"(?:" + head + r"|(?<=[a-z])['’](?:m|re|s))"
        return re.compile(head + gap + rest + r"(?![\w-])", re.I)
    return re.compile(r"(?<![\w'-])" + head + gap + rest + r"(?![\w-])", re.I)


def first_is_be(u: dict) -> bool:
    return _clean(u["en"]).split()[:1] == ["be"]


OBJ = r"it|them|him|her|me|us|you|this|that|these|those|everything|something|anything|nothing|things|one"
DET = r"the|a|an|my|your|his|her|its|our|their|this|that|some|any|no|every"
ADV = r"not|n't|really|so|very|too|always|never|just|still|already|completely|totally|all"


# ----------------------------------------------------------------------------- sentences
SENT_END = re.compile(r"([.!?][\"'”’)]?)\s+(?=[\"'“‘(]?[A-Z])")
ABBR = re.compile(r"\b(Mr|Mrs|Ms|Dr|St|Mt|Jr|Sr|vs|etc|e\.g|i\.e|U\.S|No)\.\x00", re.I)


def sentences(para: str) -> list[str]:
    s = ABBR.sub(lambda m: m.group(0)[:-1] + " ", SENT_END.sub("\\1\x00", para))
    return [x.strip() for x in s.split("\x00") if x.strip()]


def quality(s: str, ru: str | None = None) -> float:
    """Usability of a sentence as a card example (not its truth)."""
    n = len(s.split())
    sc = 3.0 if 7 <= n <= 20 else 1.0 if 5 <= n <= 28 else -5.0
    sc += 1 if re.match(r"^[\"'“‘(]?[A-Z]", s) else -1
    sc += 1 if re.search(r"[.!?][\"'”’)]?$", s) else -2
    if re.search(r"(^-|\s-\s)", s) or "♪" in s or "[" in s or s.isupper() or re.match(r"^[A-Z]{2,}\s?:", s):
        sc -= 6                                   # two speakers / song / caption tags / "MS:" speaker labels
    if re.search(r"\(\s*(Laughter|Applause)", s, re.I):
        sc -= 3
    if re.search(r"\d{3,}|https?:|www\.", s):
        sc -= 1
    if "..." in s or "…" in s:
        sc -= 1
    if s.count('"') % 2 or s.count("“") != s.count("”"):
        sc -= 2                                   # cut out of a longer quotation
    if ru is not None:
        r = len(ru) / max(1, len(s))
        sc += 1 if 0.7 <= r <= 1.8 else -4
        if not ru.strip() or re.search(r"(?<![A-Za-z])[a-z]{4,}", ru) or re.search(r"[€ѕћЋќљњџЏ‚„]", ru):
            sc -= 5                               # untranslated / mis-encoded (cp1251 mojibake) subtitle
    return sc


PROFANITY = re.compile(r"\b(fuck\w*|shit\w*|cunt\w*|nigg\w*|fag\w*|retard\w*|whore\w*|slut\w*|bitch\w*|"
                       r"dick\w*|cock\w*|pussy\w*|motherf\w*|asshole\w*|bastard\w*)\b", re.I)


def clean_enough(s: str, ru: str = "") -> bool:
    return not PROFANITY.search(s) and not re.search(r"(бля|хуй|хуе|пизд|ебан|ебат|сук[аи]\b|мудак|шлюх)", ru, re.I)


# ----------------------------------------------------------------------------- part of speech
POS_TAGS = {"noun": ("NN",), "verb": ("VB",), "phrasal": ("VB",)}
NOT_ADJ = ("VB", "VBP", "VBZ", "VBD")           # an adjective unit used as a finite verb ("they clean it")
_TAGGER = None


def pos_ok(u: dict, sentence: str, form: str) -> bool | None:
    """True / False when the tagger can judge the head word's part of speech; None = not checked."""
    want = POS_TAGS.get(u.get("pos"))
    if u.get("pos") == "adj":
        want = None
    elif not want or " " in form and u.get("pos") not in ("phrasal",):
        return None
    global _TAGGER
    if _TAGGER is None:
        import nltk
        _TAGGER = nltk
    toks = _TAGGER.word_tokenize(sentence)
    tags = _TAGGER.pos_tag(toks)
    head = form.split()[0].lower()
    for w, t in tags:
        if w.lower() == head:
            if want is None:                       # adjective: only a finite verb contradicts it
                return t not in NOT_ADJ
            return t.startswith(want)
    return None


# ----------------------------------------------------------------------------- the learner's translation
def _ru_norm(s: str) -> str:
    return s.lower().replace("ё", "е")


def ru_stems(alt: str) -> list[str]:
    """Content-word stems of one Russian alternative ("в конце концов" -> ["конц", "конц"])."""
    alt = re.sub(r"\(.*?\)|…|\.\.\.", " ", _ru_norm(alt))
    words = [w for w in re.findall(r"[а-я]+", alt) if len(w) >= 3 and w not in RU_STOP]
    return [w if len(w) <= 4 else w[:max(4, len(w) - 2)] for w in words]


RU_STOP = {"что", "как", "это", "или", "для", "при", "под", "над", "без", "его", "она", "они", "оно", "чем",
           "кто", "так", "тот", "эта", "эти", "быть", "себя", "кого", "чего", "кому", "чему", "свой"}


def ru_matches(ru_line: str, alternatives: list[str]) -> bool:
    """Does the source's Russian line contain (the stems of) one of the meaning's translations?"""
    line = _ru_norm(ru_line)
    for alt in alternatives:
        st = ru_stems(alt)
        if st and all(re.search(r"(?<![а-я])" + re.escape(x), line) for x in st):
            return True
    return False


def card_target(u: dict, form: str) -> str:
    """The part of the matched text the card hides. For "to be …" expressions: the words after be
    ("we're swamped" -> "swamped", "I'm not keen on" -> "keen on"), not the contraction."""
    if not first_is_be(u):
        return form
    rest = _clean(u["en"]).split()[1:]
    m = re.search(r"\s+".join(re.escape(w) for w in rest), form, re.I) if rest else None
    return m.group(0) if m else form
