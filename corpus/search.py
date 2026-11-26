"""Find real usages of words in the raw corpora -> candidates for review.

    python corpus/search.py pilot01 "approach" "issue" ...      # by English (as in words.csv)

Writes corpus_raw/candidates/<batch>.jsonl (full records) and <batch>.txt (compact list to review).
Nothing is chosen here: candidates are only ranked (sentence length, a complete sentence, one per
document, the Russian line of a parallel corpus has a sane length). Choosing, the meaning and the
Russian translation where the source has none happen in data/corpus/picks/<batch>.txt.
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.parse
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import units  # noqa: E402
from corpus import sources  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "corpus_raw"
CAND = RAW / "candidates"
PER_SOURCE = {"ted": 10, "sub": 12, "gut": 7, "wn": 6}   # candidates shown per word and source

IRREG = {"come": ["came", "come", "comes", "coming"], "bring": ["brought", "brings", "bringing"],
         "take": ["took", "taken", "takes", "taking"], "cut": ["cuts", "cutting"],
         "be": ["am", "is", "are", "was", "were", "been", "being"], "have": ["has", "had", "having"],
         "get": ["got", "gotten", "gets", "getting"], "go": ["went", "gone", "goes", "going"],
         "make": ["made", "makes", "making"], "give": ["gave", "given", "gives", "giving"]}


# ----------------------------------------------------------------------------- forms
def verb_forms(v: str) -> list[str]:
    if v in IRREG:
        return [v] + IRREG[v]
    if v.endswith("e"):
        return [v, v + "s", v + "d", v[:-1] + "ing"]
    if re.search(r"[^aeiou]y$", v):
        return [v, v[:-1] + "ies", v[:-1] + "ied", v + "ing"]
    return [v, v + "s", v + "ed", v + "ing"]


def noun_forms(n: str) -> list[str]:
    if re.search(r"(s|sh|ch|x|z)$", n):
        return [n, n + "es"]
    if re.search(r"[^aeiou]y$", n):
        return [n, n[:-1] + "ies"]
    return [n, n + "s"]


def pattern(u: dict) -> re.Pattern:
    """A regex for every form; a phrasal verb / phrase may have up to 3 words between verb and rest."""
    en = re.sub(r"^to ", "", u["en"].strip().lower())
    if "-" in en and " " not in en:                            # trade-off / tradeoff / trade off (+s)
        p = re.escape(en).replace(r"\-", "[-‐‑ ]?") + "s?"
        return re.compile(r"(?<![\w'-])" + p + r"(?![\w-])", re.I)
    words = en.split()
    pos = u.get("pos", "")
    first = words[0]
    if pos in ("verb", "phrasal", "phrase") or u["en"].lower().startswith("to "):
        heads = verb_forms(first)
    elif pos == "noun":
        heads = noun_forms(first) if len(words) == 1 else [first]
    else:
        heads = [first]
    heads = set(heads) | {f.split()[0].lower() for f in u.get("forms", []) if f}
    head = "(?:" + "|".join(re.escape(h) for h in sorted(heads, key=len, reverse=True)) + ")"
    if len(words) == 1:
        return re.compile(r"(?<![\w'-])" + head + r"(?![\w-])", re.I)
    rest = r"\s+".join(re.escape(w) for w in words[1:])
    if len(words) > 1 and pos == "noun":                       # trade-off(s)
        rest = rest + "s?"
    if pos in ("phrasal", "phrase"):
        gap = r"(?:\s+[\w']+){0,3}?\s+"
    else:
        gap = r"\s+"
    if "-" in en:                                              # trade-off is one token
        p = re.escape(en).replace(r"\-", "[-‐‑ ]") + "s?"
        return re.compile(r"(?<![\w'-])" + p + r"(?![\w-])", re.I)
    return re.compile(r"(?<![\w'-])" + head + gap + rest + r"(?![\w-])", re.I)


# ----------------------------------------------------------------------------- scoring
def score(s: str, ru: str | None = None) -> float:
    n = len(s.split())
    sc = 0.0
    sc += 3 if 8 <= n <= 22 else 1 if 6 <= n <= 30 else -5
    sc += 1 if re.match(r"^[\"'“‘(]?[A-Z]", s) else -1
    sc += 1 if re.search(r"[.!?][\"'”’)]?$", s) else -2
    if re.search(r"(^-|\s-\s)", s) or "♪" in s or "[" in s or s.isupper():
        sc -= 6                                                # two speakers / song / caption tags
    if re.search(r"\d{3,}", s):
        sc -= 1
    if ru is not None:
        r = len(ru) / max(1, len(s))
        sc += 1 if 0.7 <= r <= 1.8 else -4
        if not ru.strip() or re.search(r"[A-Za-z]{4,}", ru):
            sc -= 5
    return sc


# ----------------------------------------------------------------------------- parallel corpora
def ted_docs() -> list[int]:
    """Line number -> TED talk id, from the alignment XML (one <link> per line, in order)."""
    docs = []
    cur = 0
    with open(RAW / "ted2020" / "TED2020.en-ru.xml", encoding="utf-8") as f:
        for line in f:
            if "<linkGrp" in line:
                cur = int(re.search(r"ted2020-(\d+)\.xml", line).group(1))
            elif "<link " in line:
                docs.append(cur)
    return docs


def scan_parallel(kind: str, pats: dict[str, re.Pattern], cap: int = 3000) -> dict[str, list[dict]]:
    d = RAW / ("ted2020" if kind == "ted" else "opensubtitles")
    stem = "TED2020.en-ru" if kind == "ted" else "OpenSubtitles.en-ru"
    any_pat = re.compile("|".join(f"(?:{p.pattern})" for p in pats.values()), re.I)
    hits = defaultdict(list)                       # guid -> [(line, form)]
    seen = defaultdict(int)
    t = time.time()
    with open(d / f"{stem}.en", encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f):
            if not any_pat.search(line):
                continue
            for g, p in pats.items():
                m = p.search(line)
                if m:
                    seen[g] += 1
                    # reservoir-like thinning: keep every k-th hit once the cap is reached
                    if len(hits[g]) < cap or seen[g] % (seen[g] // cap + 1) == 0:
                        hits[g].append((i, m.group(0)))
    want = {i for v in hits.values() for i, _ in v}
    ctx = {j for i in want for j in (i - 2, i - 1, i + 1, i + 2)}
    en_l, ru_l, ids_l = {}, {}, {}
    for fname, store, keys in ((f"{stem}.en", en_l, want | ctx), (f"{stem}.ru", ru_l, want)):
        with open(d / fname, encoding="utf-8", errors="replace") as f:
            for i, line in enumerate(f):
                if i in keys:
                    store[i] = line.strip()
    if kind == "sub":
        with open(d / f"{stem}.ids", encoding="utf-8", errors="replace") as f:
            for i, line in enumerate(f):
                if i in want or i in ctx:
                    ids_l[i] = line.split("\t")[0]           # en/<year>/<imdb>/<sub>.xml.gz
        doc = lambda i: ids_l.get(i, "").split("/")[2] if ids_l.get(i) else ""
    else:
        tdocs = ted_docs()
        doc = lambda i: str(tdocs[i]) if i < len(tdocs) else ""
    print(f"{kind}: scanned in {time.time() - t:.0f}s")
    out = {}
    for g, v in hits.items():
        rows = []
        for i, form in v:
            dc = doc(i)
            same = lambda j: j in en_l and doc(j) == dc
            rows.append({"kind": kind, "sid": f"{kind}:{dc}", "loc": {"line": i}, "quote": en_l[i], "form": form,
                         "before": " ".join(en_l[j] for j in (i - 2, i - 1) if same(j)),
                         "after": " ".join(en_l[j] for j in (i + 1, i + 2) if same(j)),
                         "ru": ru_l.get(i, ""), "ru_by": "source",
                         "score": score(en_l[i], ru_l.get(i, ""))})
        out[g] = rows
    return out


# ----------------------------------------------------------------------------- books / news
SENT_END = re.compile(r"([.!?][\"'”’)]?)\s+(?=[\"'“‘(]?[A-Z])")
ABBR = re.compile(r"\b(Mr|Mrs|Ms|Dr|St|Mt|Jr|Sr|vs|etc|e\.g|i\.e)\.\x00", re.I)


def sentences(para: str) -> list[str]:
    s = ABBR.sub(lambda m: m.group(0)[:-1] + " ", SENT_END.sub("\\1\x00", para))
    return [x.strip() for x in s.split("\x00") if x.strip()]


def gutenberg_text(gid: int) -> str:
    raw = (RAW / "gutenberg" / f"pg{gid}.txt").read_text(encoding="utf-8-sig", errors="replace")
    a = re.search(r"\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG.*?\*\*\*", raw)
    b = re.search(r"\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG", raw)
    body = raw[a.end() if a else 0: b.start() if b else len(raw)]
    return re.sub(r"_([^_\n]+)_", r"\1", body)        # _italics_ is Gutenberg markup, not text


def paragraphs(text: str) -> list[str]:
    return [" ".join(p.split()) for p in re.split(r"\r?\n\s*\r?\n", text) if p.strip()]


def scan_texts(kind: str, docs: list[tuple[str, str]], pats: dict[str, re.Pattern]) -> dict[str, list[dict]]:
    out = defaultdict(list)
    for sid, text in docs:
        for para in paragraphs(text):
            sents = sentences(para)
            for k, s in enumerate(sents):
                for g, p in pats.items():
                    m = p.search(s)
                    if m:
                        out[g].append({"kind": kind, "sid": sid, "loc": {}, "quote": s, "form": m.group(0),
                                       "before": " ".join(sents[max(0, k - 2):k]),
                                       "after": " ".join(sents[k + 1:k + 3]), "ru": "", "ru_by": "",
                                       "score": score(s)})
    return out


def wikinews_docs(queries: list[str], per_query: int = 12) -> list[tuple[str, str]]:
    d = RAW / "wikinews"
    d.mkdir(parents=True, exist_ok=True)
    api = "https://en.wikinews.org/w/api.php?format=json&formatversion=2&"
    ids = []
    for q in queries:
        url = api + "action=query&list=search&srlimit=%d&srsearch=%s" % (
            per_query, urllib.parse.quote(f'"{q}"'))
        try:
            ids += [r["pageid"] for r in json.loads(sources.get(url))["query"]["search"]]
        except Exception as e:
            print(f"wikinews search failed for {q}: {e}")
        time.sleep(1.5)
    docs = []
    for pid in dict.fromkeys(ids):
        p = d / f"{pid}.json"
        if not p.exists():
            url = api + f"action=query&prop=extracts|revisions&rvprop=ids|timestamp&explaintext=1&pageids={pid}"
            try:
                pg = json.loads(sources.get(url))["query"]["pages"][0]
            except Exception as e:                       # one article is not worth the whole run
                print(f"wikinews page {pid} skipped: {e}")
                continue
            text = pg.get("extract", "")
            first = text.split("\n", 1)[0].strip()
            rec = {"pageid": pid, "title": pg["title"], "revid": pg["revisions"][0]["revid"],
                   "date": first if re.match(r"^\w+day, \w+ \d+, \d{4}$", first) else None, "text": text}
            p.write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
            time.sleep(1.5)
        rec = json.loads(p.read_text(encoding="utf-8"))
        body = re.split(r"\n(?:Sources|Related news|External links)\n", rec["text"])[0]
        docs.append((f"wn:{pid}", body.replace("\n", "\n\n")))
    return docs


# ----------------------------------------------------------------------------- main
def pick_top(rows: list[dict], n: int) -> list[dict]:
    """Best-scored first, at most one per document, deduplicated by text."""
    import hashlib

    def rank(r):
        sc = r["score"]
        if r["kind"] == "sub":                     # the corpus is ordered by year: prefer newer films
            imdb = int(r["sid"].split(":")[1] or 0)
            sc += 1.5 if imdb >= 1000000 else 0.8 if imdb >= 400000 else 0
        tie = hashlib.md5(r["quote"].encode("utf-8")).hexdigest()   # spread ties over the corpus
        return (-sc, tie)

    out, docs, texts = [], set(), set()
    for r in sorted(rows, key=rank):
        key = re.sub(r"\W+", " ", r["quote"].lower()).strip()
        if r["score"] < 2 or r["sid"] in docs or key in texts:
            continue
        out.append(r)
        docs.add(r["sid"])
        texts.add(key)
        if len(out) >= n:
            break
    return out


def main(batch: str, words: list[str]) -> None:
    U = units.load()
    by_en = {u["en"].lower(): u for u in U.values()}
    chosen = [by_en[w.lower()] for w in words]
    pats = {u["guid"]: pattern(u) for u in chosen}
    found = defaultdict(list)
    CAND.mkdir(parents=True, exist_ok=True)
    for kind in ("ted", "sub"):
        cache = CAND / f"{batch}.{kind}.scan.json"           # the subtitle scan takes minutes: keep it
        key = sorted(pats)
        res = None
        if cache.exists():
            c = json.loads(cache.read_text(encoding="utf-8"))
            res = c["rows"] if c["key"] == key else None
        if res is None:
            res = scan_parallel(kind, pats)
            cache.write_text(json.dumps({"key": key, "rows": res}, ensure_ascii=False), encoding="utf-8")
        for g, rows in res.items():
            found[g] += pick_top(rows, PER_SOURCE[kind])
    books = [(f"gut:{gid}", gutenberg_text(gid)) for gid in sources.BOOKS
             if (RAW / "gutenberg" / f"pg{gid}.txt").exists()]
    for g, rows in scan_texts("gut", books, pats).items():
        found[g] += pick_top(rows, PER_SOURCE["gut"])
    news = wikinews_docs([re.sub(r"^to ", "", u["en"]) for u in chosen])
    for g, rows in scan_texts("wn", news, pats).items():
        found[g] += pick_top(rows, PER_SOURCE["wn"])
    CAND.mkdir(parents=True, exist_ok=True)
    recs, lines = [], [f"# candidates {batch}: <cid> [source] quote || RU (source translation) ; ctx"]
    for u in chosen:
        rows = found.get(u["guid"], [])
        lines.append(f"\n@ {u['en']}  ({len(rows)})  meanings: " +
                     " / ".join(f"{m['id']}={';'.join(m.get('ru', []))}" for m in u.get("meanings", [])))
        for k, r in enumerate(rows, 1):
            r = dict(r, cid=f"{r['kind'][0].upper()}{k}", guid=u["guid"], en_word=u["en"])
            recs.append(r)
            ctx = (r["before"][-160:] + " ▶ … ◀ " + r["after"][:120]).strip()
            lines.append(f"{r['cid']} [{r['sid']}] {r['quote']}" + (f" || {r['ru']}" if r["ru"] else "")
                         + f"\n     ctx: {ctx}")
    (CAND / f"{batch}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs),
                                         encoding="utf-8")
    (CAND / f"{batch}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(recs)} candidates for {len(chosen)} words -> corpus_raw/candidates/{batch}.txt")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
