"""Add a vocabulary batch to data/words.csv (the one list) and create its units.

    .venv\\Scripts\\python.exe tools\\add_words.py data\\batches\\ngsl05.txt [--dry-run]

Batch file, one word per line (# comments and blank lines ignored):

    to keep | держать; хранить; продолжать | level::A1-A2 pos::verb
    article | статья | level::A1-A2 pos::noun

* English / Russian follow the deck rules (CLAUDE.md): verbs with "to", Russian variants with ";",
  no brackets, no transliteration — tests/check_deck.py checks them afterwards.
* Wrong options are NOT invented: three other entries of the deck with the same part of speech,
  the closest in spelling, whose translation does not overlap with this one (typical confusions).
* Example stays empty: real quotes come from the corpus (contract 3.0) — run corpus/bulk.py with --new.
* Rows are appended at the end (learning order = frequency order of the batch); pacing.py mixes levels.
"""
from __future__ import annotations

import csv
import difflib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
import units  # noqa: E402

COLS = ["English", "Russian", "Example", "WrongEN", "WrongRU", "Explanation", "Hint", "Audio", "Tags", "GUID"]


def parse(path: Path) -> list[dict]:
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != 3 or not all(parts):
            raise SystemExit(f"{path.name}:{n}: нужно «English | Russian | теги»: {line}")
        en, ru, tags = parts
        if "level::" not in tags or "pos::" not in tags:
            raise SystemExit(f"{path.name}:{n}: в тегах нужны level:: и pos::: {line}")
        rows.append({c: "" for c in COLS} | {"English": en, "Russian": ru, "Tags": tags})
    return rows


def pos(r: dict) -> str:
    m = re.search(r"pos::(\w+)", r["Tags"])
    return m.group(1) if m else ""


def wrong_options(r: dict, pool: list[dict]) -> tuple[str, str]:
    en = build.norm(r["English"], "en")
    ru = {build.norm(a) for a in build.alts(r["Russian"])}
    is_verb = r["English"].lower().startswith("to ")
    multi = len(en.split()) > 1

    def ok(o):
        if build.norm(o["English"], "en") == en or o["English"].lower().startswith("to ") != is_verb:
            return False
        if {build.norm(a) for a in build.alts(o["Russian"])} & ru:
            return False                     # would be a second right answer
        return (len(build.norm(o["English"], "en").split()) > 1) == multi or is_verb

    same = [o for o in pool if ok(o) and pos(o) == pos(r)]
    other = [o for o in pool if ok(o) and pos(o) != pos(r)]
    key = re.sub(r"^to ", "", en)

    def sim(o):
        return difflib.SequenceMatcher(None, key, re.sub(r"^to ", "", build.norm(o["English"], "en"))).ratio()

    chosen = []
    for group in (same, other):
        for o in sorted(group, key=lambda o: (-sim(o), o["English"])):
            if len(chosen) == 3:
                break
            if all(build.norm(o["English"], "en") != build.norm(c["English"], "en") for c in chosen):
                if not ({build.norm(a) for a in build.alts(o["Russian"])} &
                        {build.norm(a) for c in chosen for a in build.alts(c["Russian"])}):
                    chosen.append(o)
    return "; ".join(build.alts(c["English"])[0] for c in chosen), "; ".join(build.alts(c["Russian"])[0] for c in chosen)


def main(argv: list[str]) -> int:
    path = Path(argv[0])
    dry = "--dry-run" in argv
    with open(build.WORDS, encoding="utf-8-sig", newline="") as f:
        old = list(csv.DictReader(f))
    have = {build.norm(r["English"], "en") for r in old}
    new = parse(path)
    dup = [r["English"] for r in new if build.norm(r["English"], "en") in have]
    if dup:
        raise SystemExit("уже есть в words.csv: " + ", ".join(dup))
    seen = set()
    for r in new:
        k = build.norm(r["English"], "en")
        if k in seen:
            raise SystemExit(f"дубликат в партии: {r['English']}")
        seen.add(k)
    pool = old + new
    for r in new:
        r["WrongEN"], r["WrongRU"] = wrong_options(r, pool)
    if dry:
        for r in new:
            print(f"{r['English']:<24} {r['Russian']:<36} ✗ {r['WrongEN']}")
        print(f"{len(new)} слов (пробный запуск, ничего не записано)")
        return 0
    with open(build.WORDS, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(old[0].keys()), lineterminator="\n")
        w.writeheader()
        for r in old + new:
            w.writerow({k: r.get(k, "") for k in old[0].keys()})
    U = units.load()
    order = list(U)
    for r in new:
        g = build.note_guid(r)
        U[g] = units.migrate(r, g)
        order.append(g)
    units.save(U, order)
    print(f"+{len(new)} слов -> words.csv ({len(old) + len(new)}), units.jsonl ({len(U)}). "
          f"Дальше: tests/check_deck.py, corpus/bulk.py scan --new / select --new / sources")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
