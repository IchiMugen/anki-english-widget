"""Import enriched Vocabulary Units from a compact text file into data/units.jsonl.

    .venv\\Scripts\\python.exe tools\\units_import.py data\\enrich\\batch01.txt

Format (one unit per block; fields separated by " | "):

    @ to come across | pos=phrasal | def=to find or meet by chance | pron=/kʌm əˈkrɒs/
    m1 | наткнуться; случайно найти | to find something by chance | come across sth
    m2 | производить впечатление | to seem to be a certain kind of person | come across as + adj
    x m1 | I came across an old photo in the attic. | Я наткнулся на старое фото на чердаке. | came across | home | past simple
    c run into | случайно встретить | run into — о людях; come across — о вещах и информации
    co come across a problem; come across information
    mi come across with sth → come across sth
    ? a doubt about this unit (listed in the quality report)
    x? m1 | ... the same as x, but doubtful: kept out of the cards until fixed

The unit is found by its English text in data/words.csv (GUID never changes). The old example from
words.csv stays: if no x line repeats it, it is kept as a legacy example (without a translation).
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
import units  # noqa: E402


def parse(text: str) -> list[dict]:
    out, cur = [], None
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("@"):
            parts = [p.strip() for p in line[1:].split("|")]
            cur = {"en": parts[0], "meanings": [], "examples": [], "contrast": [], "colloc": [],
                   "mistakes": [], "doubts": [], "_line": n}
            for p in parts[1:]:
                k, _, v = p.partition("=")
                cur[k.strip()] = v.strip()
            out.append(cur)
            continue
        if cur is None:
            raise SystemExit(f"line {n}: data before the first @unit")
        tag, _, rest = line.partition(" ")
        rest = rest.strip()
        if rest.startswith("|"):
            rest = rest[1:].strip()
        f = [p.strip() for p in rest.split("|")]
        if re.fullmatch(r"m\d+", tag):
            cur["meanings"].append({"id": tag, "ru": units.split_alts(f[0]),
                                    **({"def": f[1]} if len(f) > 1 and f[1] else {}),
                                    **({"grammar": f[2]} if len(f) > 2 and f[2] else {})})
        elif tag in ("x", "x?"):
            mid = f[0].split()[0]
            sentence = f[0][len(mid):].strip() if len(f[0].split()) > 1 else f[1]
            if len(f[0].split()) > 1:   # "x m1 sentence | ..." written without a bar after m1
                f = [mid, sentence] + f[1:]
            if len(f) < 4:
                raise SystemExit(f"line {n}: x needs: meaning | sentence | translation | target")
            ex = {"en": f[1], "ru": f[2], "t": f[3], "m": mid, "src": "generated",
                  "st": "review" if tag == "x?" else "auto"}
            if len(f) > 4 and f[4]:
                ex["ctx"] = f[4]
            if len(f) > 5 and f[5]:
                ex["gp"] = f[5]
            cur["examples"].append(ex)
        elif tag == "c":
            cur["contrast"].append({"en": f[0], "ru": f[1] if len(f) > 1 else "", "note": f[2] if len(f) > 2 else ""})
        elif tag == "co":
            cur["colloc"] += units.split_alts(rest)
        elif tag == "mi":
            cur["mistakes"].append(rest)
        elif tag == "?":
            cur["doubts"].append(rest)
        else:
            raise SystemExit(f"line {n}: unknown tag {tag!r}")
    return out


def main(path: str) -> None:
    rows = build.read_rows(build.WORDS)
    by_en = {build.norm(r["English"], "en"): r for r in rows}
    order = [build.note_guid(r) for r in rows]
    U = units.load()
    done = 0
    for item in parse(Path(path).read_text(encoding="utf-8")):
        row = by_en.get(build.norm(item["en"], "en"))
        if not row:
            raise SystemExit(f"line {item['_line']}: «{item['en']}» not in words.csv")
        guid = build.note_guid(row)
        old = U.get(guid) or units.migrate(row, guid)
        legacy = [e for e in old.get("examples", []) if e.get("src") == "legacy"]
        exs = item["examples"]
        for e in legacy:   # keep the old example unless it was rewritten with a translation
            if not any(build.norm(e["en"]) == build.norm(x["en"]) for x in exs):
                exs.append(dict(e))
            else:
                for x in exs:
                    if build.norm(e["en"]) == build.norm(x["en"]):
                        x["src"] = "legacy"
        for i, e in enumerate(exs, 1):
            e["id"] = f"e{i}"
        forms = []
        for e in exs:
            t = e.get("t", "").strip()
            if t and t.lower() not in [f.lower() for f in forms]:
                forms.append(t if not t[0].isupper() or t.isupper() else t[0].lower() + t[1:])
        u = {"guid": guid, "en": row["English"], "pos": item.get("pos") or units.pos_of(row), "status": "rich",
             "meanings": item["meanings"] or old["meanings"], "examples": exs, "forms": forms}
        for k in ("def", "pron"):
            if item.get(k):
                u[k] = item[k]
        for k in ("contrast", "colloc", "mistakes", "doubts"):
            if item[k]:
                u[k] = item[k]
        U[guid] = u
        done += 1
    units.save(U, order)
    print(f"{done} units enriched -> {units.UNITS.relative_to(ROOT)}")


if __name__ == "__main__":
    # Contract 3.0: card sentences come only from real sources (corpus/). This tool wrote generated
    # examples (v2.0) and stays only as history; it must not add sentences to the library any more.
    sys.exit("units_import.py отключён (контракт 3.0): придуманные примеры запрещены. "
             "Реальные примеры: corpus/search.py -> data/corpus/picks -> corpus/collect.py")
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
