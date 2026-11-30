"""Example Extraction + Context Analysis at library scale (all units at once).

    python corpus/bulk.py scan      # one pass over every corpus -> corpus_raw/bulk/candidates.jsonl.gz
    python corpus/bulk.py select    # choose examples -> data/corpus/examples.jsonl (batch "auto1")
    python corpus/bulk.py scan --new / select --new / sources   # new vocabulary batch only (batch "auto2")

Units whose examples were reviewed by the model (picks files, batch pilotNN…) are left as they are.

Selection rules (no quota: fewer good examples beat many doubtful ones):
  * TED / subtitles: the source's own Russian line must contain a translation of one of the unit's
    meanings (language profile ru_matches) — this both rejects false matches ("bring about 60") and
    tells which meaning it is (checks.meaning = "auto-ru", a signal, not a verification); a line
    matching two meanings of a polysemous unit is skipped as ambiguous;
  * books / news (no Russian): only for one-meaning, one-word units (old books use phrasal verbs
    literally: "came across the room");
  * sentence usable on a card (profile quality), no profanity, POS tagger does not contradict the unit;
  * at most one example per document, no near-duplicates, up to 8 per unit: TED ≤ 3, films ≤ 4,
    books ≤ 1, news ≤ 1, meanings covered first.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import random
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import units  # noqa: E402
from corpus import lang, quality, search, sources, ted  # noqa: E402

RAW = ROOT / "corpus_raw"
OUT = RAW / "bulk"
CAPS = {"sub": 150, "ted": 80, "gut": 40, "wn": 40}
QUOTA = {"ted": 3, "sub": 4, "gut": 0, "wn": 1}   # books: only in model-reviewed batches (old usage ≠ modern meaning)
MAX_PER_UNIT = 8
# --new: only words that have no corpus record yet (a new vocabulary batch); examples of all other
# words stay exactly as they are (scan samples at random, so a full re-run would change them)
NEW = "--new" in sys.argv
BATCH = "auto2" if NEW else "auto1"
CANDS = "candidates_new.jsonl.gz" if NEW else "candidates.jsonl.gz"
L = lang.get("en")


def reviewed(u: dict) -> bool:
    """Read by the model (pilotNN, manualNN… picks): never overwritten by automatic selection."""
    b = str(u.get("corpus", {}).get("batch", ""))
    return bool(b) and not b.startswith("auto")


REDO = "--redo" in sys.argv     # with --new: select again for the units of the last scan (candidates_new)


def todo_units() -> list[dict]:
    return [u for u in units.load().values() if not reviewed(u) and not (NEW and not REDO and "corpus" in u)]


# Owner's rule (2026-12-01): a new word is remembered better when its sentence is one the deck already uses
# for other words, and when the rest of the sentence is vocabulary already learned. REUSE = normalised quotes
# already on cards, KNOWN = deck lemmas + easy words (tools/coverage.py); both only re-rank real quotes.
REUSE: set = set()
KNOWN: set = set()


def _norm(q: str) -> str:
    return re.sub(r"\W+", " ", q.lower()).strip()


def familiarity(quote: str) -> float:
    words = re.findall(r"[a-z]+", quote.lower())
    if not words:
        return 0.0
    def known(w):
        return w in KNOWN or w.rstrip("s") in KNOWN or w[:-2] in KNOWN or w[:-3] in KNOWN
    return sum(1 for w in words if known(w)) / len(words)


def index(us: list[dict]):
    idx, pats, multi = defaultdict(list), {}, set()
    for u in us:
        p = L.pattern(u)
        if not p:
            continue
        pats[u["guid"]] = p
        if " " in re.sub(r"^to ", "", u["en"].strip().lower()) and "-" not in u["en"]:
            multi.add(u["guid"])
        for h in L.heads(u):
            idx[h].append(u["guid"])
    return idx, pats, multi


def prefilter(line: str) -> bool:
    n = len(line)
    return 20 <= n <= 170 and not line.startswith("-") and " - " not in line and "♪" not in line


class Reservoir:
    def __init__(self, cap: int, seed: int = 7):
        self.cap, self.rnd, self.n, self.items = cap, random.Random(seed), defaultdict(int), defaultdict(list)

    def offer(self, g: str, item) -> None:
        self.n[g] += 1
        lst = self.items[g]
        if len(lst) < self.cap:
            lst.append(item)
        else:
            j = self.rnd.randrange(self.n[g])
            if j < self.cap:
                lst[j] = item


def scan_lines(lines, idx, pats, multi, res: Reservoir) -> None:
    for i, line in lines:
        if not prefilter(line):
            continue
        toks = set(L.TOKEN.findall(line.lower().replace("’", "'")))
        seen = set()
        for t in toks:
            for g in idx.get(t, ()):
                if g in seen:
                    continue
                seen.add(g)
                if g in multi and not pats[g].search(line):
                    continue
                res.offer(g, i)


def scan_parallel(kind: str, idx, pats, multi) -> dict[str, list[dict]]:
    d = RAW / ("ted2020" if kind == "ted" else "opensubtitles")
    stem = "TED2020.en-ru" if kind == "ted" else "OpenSubtitles.en-ru"
    res = Reservoir(CAPS[kind])
    t0 = time.time()
    with open(d / f"{stem}.en", encoding="utf-8", errors="replace") as f:
        scan_lines(((i, l.rstrip("\n")) for i, l in enumerate(f)), idx, pats, multi, res)
    print(f"{kind}: pass 1 {time.time() - t0:.0f}s, {sum(len(v) for v in res.items.values())} hits kept", flush=True)
    want = {i for v in res.items.values() for i in v}
    near = {j for i in want for j in (i - 2, i - 1, i + 1, i + 2)} if kind == "sub" else set()
    en, ru, ids = {}, {}, {}
    files = [open(d / f"{stem}.en", encoding="utf-8", errors="replace"),
             open(d / f"{stem}.ru", encoding="utf-8", errors="replace")]
    if kind == "sub":
        files.append(open(d / f"{stem}.ids", encoding="utf-8", errors="replace"))
    for i, row in enumerate(zip(*files)):
        if i in want or i in near:
            en[i] = row[0].strip()
            if i in want:
                ru[i] = row[1].strip()
                if kind == "sub":
                    ids[i] = row[2].split("\t")[0]
    for f in files:
        f.close()
    print(f"{kind}: pass 2 {time.time() - t0:.0f}s", flush=True)
    out = defaultdict(list)
    for g, lst in res.items.items():
        for i in lst:
            m = pats[g].search(en[i])
            if not m:
                continue
            doc = ids[i].split("/")[2] if kind == "sub" and ids.get(i) else ""
            same = lambda j: kind == "sub" and j in en and ids.get(j, ids[i]) == ids[i]
            out[g].append({"kind": kind, "line": i, "quote": en[i], "form": m.group(0), "ru": ru.get(i, ""),
                           "doc": doc, "before": " ".join(en[j] for j in (i - 2, i - 1) if same(j)),
                           "after": " ".join(en[j] for j in (i + 1, i + 2) if same(j))})
    return out


def scan_texts(kind: str, docs, idx, pats, multi) -> dict[str, list[dict]]:
    res = Reservoir(CAPS[kind], seed=11)
    store = {}
    k = 0
    for sid, text in docs:
        for para in search.paragraphs(text):
            sents = L.sentences(para)
            for j, s in enumerate(sents):
                store[k] = (sid, s, " ".join(sents[max(0, j - 2):j]), " ".join(sents[j + 1:j + 3]))
                k += 1
    scan_lines(((i, v[1]) for i, v in store.items()), idx, pats, multi, res)
    out = defaultdict(list)
    for g, lst in res.items.items():
        for i in lst:
            sid, s, b, a = store[i]
            m = pats[g].search(s)
            if m:
                out[g].append({"kind": kind, "sid": sid, "quote": s, "form": m.group(0), "ru": "",
                               "before": b, "after": a})
    print(f"{kind}: {sum(len(v) for v in out.values())} hits kept", flush=True)
    return out


def wikinews_docs():
    for line in open(RAW / "wikinews_dump" / "articles.jsonl", encoding="utf-8"):
        a = json.loads(line)
        yield f"wn:{a['pageid']}", a["text"]


def cmd_scan() -> None:
    us = todo_units()
    idx, pats, multi = index(us)
    OUT.mkdir(parents=True, exist_ok=True)
    allc = defaultdict(list)
    for kind in ("ted", "sub"):
        for g, rows in scan_parallel(kind, idx, pats, multi).items():
            allc[g] += rows
    books = [(f"gut:{gid}", search.gutenberg_text(gid)) for gid in sources.BOOKS
             if (RAW / "gutenberg" / f"pg{gid}.txt").exists()]
    for g, rows in scan_texts("gut", books, idx, pats, multi).items():
        allc[g] += rows
    for g, rows in scan_texts("wn", wikinews_docs(), idx, pats, multi).items():
        allc[g] += rows
    with gzip.open(OUT / CANDS, "wt", encoding="utf-8") as f:
        for g, rows in allc.items():
            for r in rows:
                f.write(json.dumps(dict(r, guid=g), ensure_ascii=False) + "\n")
    print(f"candidates for {len(allc)} of {len(us)} units -> {OUT / CANDS}")


# ----------------------------------------------------------------------------- select
HOLES = re.compile(r"\(\s*\)|\s,|,,|\bthe (of|and|in)\b|\s\.$")


def h(s: str, n: int = 8) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:n]


def pick(u: dict, rows: list[dict]) -> list[dict]:
    ms = u.get("meanings") or [{"id": "m1", "ru": []}]
    one_word = " " not in re.sub(r"^to ", "", u["en"].strip()) and u.get("pos") not in ("phrasal", "phrase", "idiom")
    cands = []
    pat = L.pattern(u)
    for r in rows:
        if HOLES.search(r["quote"]) or not L.clean_enough(r["quote"], r.get("ru", "")):
            continue
        mt = pat.search(r["quote"]) if pat else None     # re-check with the current rules of the profile
        if not mt:
            continue
        r = dict(r, form=mt.group(0))
        if r["kind"] in ("ted", "sub"):
            hit = [m["id"] for m in ms if m.get("ru") and L.ru_matches(r["ru"], m["ru"])]
            if len(hit) != 1:
                continue                                 # no evidence of the meaning / ambiguous
            sc = L.quality(r["quote"], r["ru"])
            m = hit[0]
        else:
            if len(ms) != 1 or not one_word:
                continue
            sc = L.quality(r["quote"])
            m = ms[0]["id"]
        if sc < 3:
            continue
        if r["kind"] == "sub":
            imdb = int(r.get("doc") or 0)
            sc += 1.5 if imdb >= 1000000 else 0.8 if imdb >= 400000 else 0
        n = len(r["quote"].split())
        sc += 0.5 if 8 <= n <= 16 else 0
        sc += 4 if _norm(r["quote"]) in REUSE else 0
        sc += 3 * familiarity(r["quote"])
        cands.append((-sc, h(r["quote"]), m, r))
    cands.sort(key=lambda x: (x[0], x[1]))
    chosen, docs, texts, per_kind = [], set(), set(), defaultdict(int)
    # pass 1: one example per meaning first, pass 2: fill up
    for want_new_meaning in (True, False):
        for _, _, m, r in cands:
            if len(chosen) >= MAX_PER_UNIT:
                break
            if want_new_meaning and any(c[0] == m for c in chosen):
                continue
            key = re.sub(r"\W+", " ", r["quote"].lower()).strip()
            doc = r.get("sid") or f"{r['kind']}:{r.get('doc') or r.get('line')}"
            if key in texts or per_kind[r["kind"]] >= QUOTA[r["kind"]] or (r["kind"] != "ted" and doc in docs):
                continue
            if L.pos_ok(u, r["quote"], r["form"]) is False:
                continue
            if r["kind"] == "ted":
                talk = ted.talk_of(r["quote"])
                if talk is None:
                    continue
                doc = f"ted:{talk}"
                if doc in docs:
                    continue
                r = dict(r, sid=doc)
                r["before"], r["after"] = ted.context(talk, r["quote"])
            elif r["kind"] == "sub":
                r = dict(r, sid=f"sub:{int(r['doc'])}" if r.get("doc") else "")
                if not r["sid"]:
                    continue
            chosen.append((m, r))
            docs.add(doc)
            texts.add(key)
            per_kind[r["kind"]] += 1
    return chosen


def record(u: dict, m: str, r: dict) -> dict:
    ug = h(u["guid"], 5)
    eid = f"{r['kind']}-{r['line']}-{ug}" if r["kind"] in ("ted", "sub") else f"{r['sid'].replace(':', '-')}-{h(r['quote'])}-{ug}"
    pos = L.pos_ok(u, r["quote"], r["form"])
    checks = {"source": "script", "context": None, "meaning": "auto-ru" if r["kind"] in ("ted", "sub") else None,
              "translation": None, "grammar": "auto-pos" if pos else None, "human": False}
    e = {"id": eid, "lang": "en", "guid": u["guid"], "word": u["en"], "m": m, "quote": r["quote"], "t": L.card_target(u, r["form"]),
         "before": r.get("before", ""), "after": r.get("after", ""), "ru": r.get("ru", ""),
         "ru_by": "source" if r.get("ru") else "", "src": r["sid"],
         "loc": {"line": r["line"]} if "line" in r else {}, "checks": checks,
         "status": quality.status(checks), "batch": BATCH}
    return e


def cmd_select() -> None:
    from corpus import collect
    U = units.load()
    rows = defaultdict(list)
    todo = {u["guid"] for u in todo_units()}
    with gzip.open(OUT / CANDS, "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            rows[r.pop("guid")].append(r)
    if REDO:
        todo &= set(rows)
    ex = {k: v for k, v in collect.load_examples().items()
          if (NEW or v.get("batch") != BATCH) and not (REDO and v.get("guid") in todo)}
    sys.path.insert(0, str(ROOT / "tools"))
    import coverage
    REUSE.update(_norm(v["quote"]) for v in ex.values() if v.get("quote"))
    KNOWN.update(coverage.deck_lemmas()[0] | coverage.easy() | coverage.skipped())
    # sentences already on cards are candidates too (they may be missing from the random scan sample)
    idx, pats, _ = index([u for u in U.values() if u["guid"] in todo])
    seen = defaultdict(set)
    for g, rs in rows.items():
        seen[g] = {_norm(r["quote"]) for r in rs}
    added = 0
    for v in list(ex.values()):
        kind, _, sid = str(v.get("src", "")).partition(":")
        if kind not in ("sub", "ted") or not v.get("ru") or not v.get("quote"):
            continue
        q = v["quote"]
        for g in {g for w in set(re.findall(r"[a-z']+", q.lower())) for g in idx.get(w, ())}:
            if _norm(q) in seen[g] or not pats[g].search(q):
                continue
            seen[g].add(_norm(q))
            rows[g].append({"kind": kind, "line": (v.get("loc") or {}).get("line"), "quote": q, "ru": v["ru"],
                            "form": "", "doc": sid if kind == "sub" else "", "before": "", "after": ""})
            added += 1
    print(f"deck sentences added as candidates: {added}")
    t0 = time.time()
    done = 0
    for u in U.values():
        if u["guid"] not in todo:
            continue
        chosen = pick(u, rows.get(u["guid"], []))
        ids = []
        for m, r in chosen:
            e = record(u, m, r)
            ex[e["id"]] = e
            ids.append(e["id"])
        u["corpus"] = {"batch": BATCH, "examples": ids, "notes": [] if ids else ["реальных примеров не найдено"],
                       "rejected": []}
        done += 1
        if done % 100 == 0:
            print(f"  {done} units, {time.time() - t0:.0f}s", flush=True)
    collect.save_examples(ex)
    units.save(U, list(units.load()))
    print(f"selected: {sum(1 for e in ex.values() if e['batch'] == BATCH)} examples for {done} units")


def wikinews_page(pid: int) -> dict | None:
    global _WN
    if "_WN" not in globals():
        _WN = {}
        for line in open(RAW / "wikinews_dump" / "articles.jsonl", encoding="utf-8"):
            a = json.loads(line)
            _WN[a["pageid"]] = a
    return _WN.get(pid)


def cmd_sources() -> None:
    """Source Registry: resolve every source an example points to (TED page, Wikidata/IMDb, book, news)."""
    from corpus import collect
    src = sources.load()
    ex = collect.load_examples()
    need = {e["src"] for e in ex.values()} - set(src)
    print(f"sources to resolve: {len(need)}", flush=True)
    subs = sorted(s.split(":")[1] for s in need if s.startswith("sub:"))
    src.update(sources.subtitles(subs))
    sources.save(src)
    for s in sorted(need):
        kind, key = s.split(":")
        if kind == "gut":
            src[s] = sources.book(int(key))
        elif kind == "wn":
            p = wikinews_page(int(key)) or json.loads((RAW / "wikinews" / f"{key}.json").read_text(encoding="utf-8"))
            src[s] = sources.wikinews(p)
    sources.save(src)
    teds = sorted((s for s in need if s.startswith("ted:")), key=lambda x: int(x.split(":")[1]))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as pool:                 # 6 at a time, each with its own 1 s pause
        for k, rec in enumerate(pool.map(lambda s: sources.ted(int(s.split(":")[1])), teds), 1):
            src[rec["id"]] = rec
            if k % 100 == 0:
                sources.save(src)
                print(f"  ted {k}/{len(teds)}", flush=True)
    for e in ex.values():
        e["register"] = src.get(e["src"], {}).get("register", "")
    sources.save(src)
    collect.save_examples(ex)
    print(f"sources: {len(src)} registered, unresolved titles: "
          f"{sum(1 for v in src.values() if 'not resolved' in (v.get('title') or ''))}")


if __name__ == "__main__":
    {"scan": cmd_scan, "select": cmd_select, "sources": cmd_sources}[sys.argv[1]]()
