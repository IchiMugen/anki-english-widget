"""Turn reviewed picks into authentic examples (data/corpus/examples.jsonl) and refresh the sources.

    python corpus/collect.py pilot01

Picks file data/corpus/picks/<batch>.txt (written while reading corpus_raw/candidates/<batch>.txt):

    @ approach                         the word (English as in words.csv)
    T3 m1                              candidate T3 means m1; the Russian of the source is fine
    S5 m1 | Мой перевод                the source Russian is wrong/loose -> my translation instead
    G2 m1 | Перевод                    a book / news line has no Russian: my translation
    ? W1 m1 | Перевод | why doubtful   kept out of cards (needs_review) until a human looks
    - T7 | reason                      rejected (counted in the report, reason kept)
    m+ m2 | выпуск; номер | an edition of a magazine      a meaning the corpus shows and the unit lacked
    ! too few usable examples          a note on the word for the report

The quote is never typed by hand: it is re-read from the raw source at the stored location, so it is
verbatim (only Gutenberg _italics_ markup is removed). Status vocabulary (task spec):
    verified_source      the quote was found verbatim at its location in the downloaded source (script)
    context_checked      meaning in this context was judged from the surrounding text (by the model)
    translation_checked  a Russian translation exists and was compared with the quote (by the model)
    needs_review         something is doubtful, or the Russian was written by the model itself
    rejected             not used
"checked_by" says who did each check; nothing is ever marked as checked by a human here.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import units  # noqa: E402
from corpus import lang, quality, sources, ted  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "data" / "corpus"
EXAMPLES = CORPUS / "examples.jsonl"
CAND = ROOT / "corpus_raw" / "candidates"


def load_examples() -> dict[str, dict]:
    out = {}
    if EXAMPLES.exists():
        for line in EXAMPLES.read_text(encoding="utf-8").splitlines():
            if line.strip():
                e = json.loads(line)
                out[e["id"]] = e
    return out


def save_examples(ex: dict[str, dict]) -> None:
    EXAMPLES.parent.mkdir(parents=True, exist_ok=True)
    EXAMPLES.write_text("".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n"
                                for e in sorted(ex.values(), key=lambda e: (e["word"], e["id"]))),
                        encoding="utf-8")


def parse_picks(path: Path) -> list[dict]:
    out, cur = [], None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("@ "):
            cur = {"en": line[2:].strip(), "picks": [], "rejects": [], "new_m": [], "notes": []}
            out.append(cur)
            continue
        parts = [p.strip() for p in line.split("|")]
        head = parts[0].split()
        if head[0] == "m+":
            cur["new_m"].append({"id": head[1], "ru": units.split_alts(parts[1].replace(";", "\n")),
                                 "def": parts[2] if len(parts) > 2 else "", "from": "corpus"})
        elif head[0] == "!":
            cur["notes"].append(line[1:].strip())
        elif head[0] == "-":
            cur["rejects"].append({"cid": head[1], "why": parts[1] if len(parts) > 1 else ""})
        else:
            doubt = head[0] == "?"
            if doubt:
                head = head[1:]
            cur["picks"].append({"cid": head[0], "m": head[1] if len(head) > 1 else "m1",
                                 "ru": parts[1] if len(parts) > 1 else "",
                                 "doubt": parts[2] if len(parts) > 2 else ("" if not doubt else "?")})
    return out


def stable_hash(s: str) -> str:
    import hashlib
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:8]


def main(batch: str) -> None:
    cand = {}
    for line in (CAND / f"{batch}.jsonl").read_text(encoding="utf-8").splitlines():
        c = json.loads(line)
        cand[(c["en_word"].lower(), c["cid"])] = c
    picks = parse_picks(CORPUS / "picks" / f"{batch}.txt")
    U = units.load()
    by_en = {u["en"].lower(): u for u in U.values()}
    ex = load_examples()
    src = sources.load()
    need_ted, need_sub, wn_pages = set(), set(), {}
    batch_log = {"batch": batch, "words": [], "rejected": 0}
    for w in picks:
        u = by_en[w["en"].lower()]
        mids = {m["id"] for m in u.get("meanings", [])} | {m["id"] for m in w["new_m"]}
        for m in w["new_m"]:
            if m["id"] not in {x["id"] for x in u["meanings"]}:
                u["meanings"].append(m)
        kept = []
        for p in w["picks"]:
            c = cand[(w["en"].lower(), p["cid"])]
            assert p["m"] in mids, (w["en"], p)
            sid = c["sid"]
            kind = c["kind"]
            if kind == "ted":                         # attribute by the talk's own text (corpus/ted.py)
                talk = ted.talk_of(c["quote"])
                if talk is None:
                    print(f"  {w['en']} {p['cid']}: talk not identified, skipped")
                    continue
                sid = f"ted:{talk}"
                c = dict(c, sid=sid)
                c["before"], c["after"] = ted.context(talk, c["quote"])
            if kind in ("ted", "sub"):
                eid = f"{kind}-{c['loc']['line']}"
                (need_ted if kind == "ted" else need_sub).add(sid.split(":")[1])
            else:
                eid = f"{sid.replace(':', '-')}-{stable_hash(c['quote'])}"
                if kind == "wn":
                    wn_pages[sid] = int(sid.split(":")[1])
            source_ru = c.get("ru", "") if c.get("ru_by") == "source" else ""
            ru = p["ru"] or source_ru
            ru_by = "model" if p["ru"] else ("source" if source_ru else "")
            # six separate checks (corpus/quality.py): the model read the context and the meaning; it
            # compared a source translation; its own translation is checked by nobody else
            checks = {"source": "script", "context": "model", "meaning": "model", "grammar": "model",
                      "translation": "model" if ru and ru_by == "source" else None, "human": False}
            status = quality.status(checks)
            if p["doubt"] and "needs_review" not in status:
                status.append("needs_review")
            e = {"id": eid, "guid": u["guid"], "word": u["en"], "m": p["m"], "quote": c["quote"],
                 "t": lang.get("en").card_target(u, c["form"]), "before": c["before"], "after": c["after"], "ru": ru, "ru_by": ru_by,
                 "source_ru": source_ru if p["ru"] else "", "src": sid, "loc": c["loc"],
                 "status": status, "checks": checks, "lang": "en",
                 "doubt": p["doubt"] if p["doubt"] != "?" else "doubtful", "batch": batch}
            if not e["doubt"]:
                e.pop("doubt")
            if not e["source_ru"]:
                e.pop("source_ru")
            ex[eid] = e
            kept.append(eid)
        batch_log["rejected"] += len(w["rejects"])
        u["corpus"] = {"batch": batch, "examples": kept, "notes": w["notes"],
                       "rejected": [r for r in w["rejects"]]}
        batch_log["words"].append(u["en"])
    # sources: resolve what is new
    for t in sorted(need_ted - {s.split(":")[1] for s in src if s.startswith("ted:")}, key=int):
        src[f"ted:{t}"] = sources.ted(int(t))
    unresolved = {s.split(":")[1] for s, v in src.items() if s.startswith("sub:")
                  and ("not resolved" in (v.get("title") or "") or re.match(r"Q[0-9]+(:|$)", v.get("title") or ""))}
    new_sub = sorted((need_sub - {s.split(":")[1] for s in src if s.startswith("sub:")}) | unresolved)
    src.update(sources.subtitles(new_sub))
    for e in ex.values():
        if e["src"].startswith("gut:") and e["src"] not in src:
            src[e["src"]] = sources.book(int(e["src"].split(":")[1]))
    for sid in wn_pages:
        if sid not in src:
            cached = ROOT / "corpus_raw" / "wikinews" / f"{wn_pages[sid]}.json"
            if cached.exists():
                page = json.loads(cached.read_text(encoding="utf-8"))
            else:                                       # the Wikinews dump (corpus/wikinews_dump.py)
                from corpus import bulk
                page = bulk.wikinews_page(wn_pages[sid])
            src[sid] = sources.wikinews(page)
    for e in ex.values():                                # register / variety travel with the example
        s = src.get(e["src"], {})
        e["register"] = s.get("register", "")
    sources.save(src)
    save_examples(ex)
    order = [r for r in units.load()]                    # keep words.csv order of the file
    units.save(U, order)
    print(f"{batch}: {sum(len(w['picks']) for w in picks)} examples for {len(picks)} words, "
          f"{batch_log['rejected']} explicit rejections, sources total {len(src)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
