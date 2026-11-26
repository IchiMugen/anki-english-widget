"""Check authentic examples (data/corpus/) and write the batch reports.

    python tests/check_corpus.py            # all examples; reports for every batch
    python tests/check_corpus.py --fast     # skip re-reading the 26M-line subtitle corpus

Errors (exit 1): quote not found verbatim in its source, target form not in the quote, meaning id
unknown, source record missing, an example claims a human check.
Report per batch: data/corpus/reports/<batch>.md (words, examples, sources, meanings, rejected,
needs review, source types, words without enough material).
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import units  # noqa: E402
from corpus import search  # noqa: E402

CORPUS = ROOT / "data" / "corpus"
RAW = ROOT / "corpus_raw"
ENOUGH = 3                       # fewer authentic examples than this = "not enough material"
TYPES_RU = {"talk": "выступления TED", "film": "фильмы", "series": "сериалы", "book": "книги",
            "essay": "нон-фикшн", "news": "новости"}


def norm(s: str) -> str:
    return " ".join(s.split())


def read_lines(path: Path, wanted: set[int]) -> dict[int, str]:
    out = {}
    if not wanted or not path.exists():
        return out
    last = max(wanted)
    with open(path, encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f):
            if i in wanted:
                out[i] = line.strip()
            if i >= last:
                break
    return out


def main(fast: bool) -> int:
    ex = units._jsonl(CORPUS / "examples.jsonl")
    src = {s["id"]: s for s in units._jsonl(CORPUS / "sources.jsonl")}
    U = units.load()
    errors, warns = [], []
    # ---- verbatim check against the raw sources
    lines = {"ted": read_lines(RAW / "ted2020" / "TED2020.en-ru.en",
                               {e["loc"]["line"] for e in ex if e["src"].startswith("ted:")}),
             "sub": {} if fast else read_lines(RAW / "opensubtitles" / "OpenSubtitles.en-ru.en",
                                               {e["loc"]["line"] for e in ex if e["src"].startswith("sub:")})}
    texts = {}
    for e in ex:
        sid, kind = e["src"], e["src"].split(":")[0]
        if kind in ("ted", "sub"):
            got = lines[kind].get(e["loc"]["line"])
            if got is None:
                (warns if (kind == "sub" and fast) or not RAW.exists() else errors).append(
                    f"{e['id']}: source line not re-read ({'--fast' if fast else 'raw corpus missing'})")
            elif norm(got) != norm(e["quote"]):
                errors.append(f"{e['id']}: quote differs from {sid} line {e['loc']['line']}")
            if kind == "ted" and (RAW / "ted2020" / "xml").exists():
                from corpus import ted               # attribution: the quote is in THIS talk's text
                talk = int(sid.split(":")[1])
                if ted.norm(e["quote"]) not in ted._load()["talks"].get(talk, {}).get("flat", ""):
                    errors.append(f"{e['id']}: quote not found in the text of TED talk {talk}")
        else:
            if sid not in texts:
                if kind == "gut":
                    texts[sid] = norm(search.gutenberg_text(int(sid.split(":")[1])))
                else:
                    p = RAW / "wikinews" / f"{sid.split(':')[1]}.json"
                    if p.exists():
                        texts[sid] = norm(json.loads(p.read_text(encoding="utf-8"))["text"])
                    else:                                   # from the Wikinews dump (corpus/wikinews_dump.py)
                        from corpus import bulk
                        a = bulk.wikinews_page(int(sid.split(":")[1]))
                        texts[sid] = norm(a["text"]) if a else None
            if texts[sid] is None:
                warns.append(f"{e['id']}: cached source text missing")
            elif norm(e["quote"]) not in texts[sid]:
                errors.append(f"{e['id']}: quote not found in {sid}")
        if e["t"] not in e["quote"]:
            errors.append(f"{e['id']}: target «{e['t']}» not in the quote")
        u = U.get(e["guid"])
        if not u:
            errors.append(f"{e['id']}: unknown word guid")
        elif e["m"] not in {m["id"] for m in u.get("meanings", [])}:
            errors.append(f"{e['id']}: meaning {e['m']} not in {u['en']}")
        s = src.get(sid)
        if not s:
            errors.append(f"{e['id']}: source {sid} not in sources.jsonl")
        elif not s.get("url") or not s.get("license") or "not resolved" in (s.get("title") or ""):
            warns.append(f"{sid}: incomplete source record ({s.get('title')})")
        if e.get("checks", {}).get("human"):
            errors.append(f"{e['id']}: claims a human check — this pipeline never does that")
        if not e.get("ru"):
            warns.append(f"{e['id']}: no Russian translation")
        elif re.search(r"(?<![A-Za-z])[a-z]{4,}", e["ru"]):
            warns.append(f"{e['id']}: Latin letters in the Russian: {e['ru'][:60]}")
        if len(e["quote"].split()) > 30:
            warns.append(f"{e['id']}: long quote ({len(e['quote'].split())} words)")
    dup = Counter(norm(e["quote"]).lower() for e in ex)
    for q, n in dup.items():
        if n > 1:
            warns.append(f"the same quote is used {n} times: {q[:70]}")
    write_reports(ex, src, U)
    for w in warns:
        print("warn:", w)
    for e in errors:
        print("ERROR:", e)
    print(f"corpus: {len(ex)} examples, {len(src)} sources, {len(errors)} errors, {len(warns)} warnings")
    return 1 if errors else 0


def write_reports(ex: list[dict], src: dict, U: dict) -> None:
    by_batch = defaultdict(list)
    for e in ex:
        by_batch[e["batch"]].append(e)
    cand_dir = RAW / "candidates"
    for batch, es in by_batch.items():
        words = [u for u in U.values() if u.get("corpus", {}).get("batch") == batch]
        n_cand = 0
        if (cand_dir / f"{batch}.jsonl").exists():
            n_cand = sum(1 for _ in open(cand_dir / f"{batch}.jsonl", encoding="utf-8"))
        explicit_rej = sum(len(u["corpus"].get("rejected", [])) for u in words)
        review = [e for e in es if "needs_review" in e["status"]]
        types = Counter(src.get(e["src"], {}).get("type", "?") for e in es)
        regs = Counter(e.get("register", "") for e in es)
        per_word = defaultdict(list)
        for e in es:
            per_word[e["guid"]].append(e)
        L = [f"# Корпус: партия {batch}", "",
             "Примеры — реальные цитаты: текст берётся скриптом из скачанного источника, не набирается руками.",
             "Значение в контексте и переводы проверены моделью (Claude), **человеком не проверено ничего**.", "",
             "| Показатель | Значение |", "|---|---|",
             f"| Слов обработано | {len(words)} |",
             f"| Реальных примеров принято | {len(es)} |",
             f"| Уникальных источников | {len({e['src'] for e in es})} |",
             f"| Значений подтверждено (есть хотя бы 1 пример) | "
             f"{sum(len({e['m'] for e in per_word[u['guid']]}) for u in words)} из "
             f"{sum(len(u.get('meanings', [])) for u in words)} |",
             f"| Кандидатов просмотрено | {n_cand} |",
             f"| Отклонено (не взято из кандидатов) | {max(0, n_cand - len(es))}, из них с записанной причиной: {explicit_rej} |",
             f"| Требуют ручной проверки (needs_review) | {len(review)} |",
             f"| Перевод из источника (переводчики TED / субтитров) | {sum(e.get('ru_by') == 'source' for e in es)} |",
             f"| Перевод сделан моделью | {sum(e.get('ru_by') == 'model' for e in es)} |",
             "", "**Типы источников:** " + ", ".join(f"{TYPES_RU.get(t, t)} — {n}" for t, n in types.most_common()),
             "", "**Регистр:** " + ", ".join(f"{r or '?'} — {n}" for r, n in regs.most_common()), "",
             "## Слова", "", "| Слово | Примеров | Источники | Значения без примеров | Заметки |", "|---|---|---|---|---|"]
        thin = []
        for u in words:
            xs = per_word[u["guid"]]
            ts = Counter(TYPES_RU.get(src.get(e["src"], {}).get("type"), "?") for e in xs)
            no_m = [m["id"] + " (" + "; ".join(m.get("ru", [])[:2]) + ")" for m in u.get("meanings", [])
                    if m["id"] not in {e["m"] for e in xs}]
            if len(xs) < ENOUGH or no_m:
                thin.append(u["en"])
            L.append(f"| {u['en']} | {len(xs)} | {', '.join(f'{k} {v}' for k, v in ts.items()) or '—'} | "
                     f"{', '.join(no_m) or '—'} | {'; '.join(u['corpus'].get('notes', [])) or ''} |")
        L += ["", f"**Недостаточно материала** (меньше {ENOUGH} примеров или значение без примера): "
              + (", ".join(thin) or "нет"), ""]
        if review:
            L += ["## Требуют проверки", ""] + [
                f"- **{e['word']}** — {e['quote']} — {e.get('doubt') or ('перевод модели' if e.get('ru_by') == 'model' else 'нет перевода')}"
                for e in review] + [""]
        L += ["## Источники", ""] + [
            f"- `{s}` — {src[s].get('title')}" + (f", {src[s]['author']}" if src[s].get("author") else "")
            + (f", {src[s]['date']}" if src[s].get("date") else "") + f" — {src[s].get('url')} — {src[s].get('license')}"
            for s in sorted({e['src'] for e in es}) if s in src]
        (CORPUS / "reports").mkdir(parents=True, exist_ok=True)
        (CORPUS / "reports" / f"{batch}.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main("--fast" in sys.argv))
