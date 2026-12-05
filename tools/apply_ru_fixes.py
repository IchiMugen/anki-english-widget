"""Apply data/corpus/ru_fixes.jsonl to data/corpus/examples.jsonl (idempotent; run again after a corpus rebuild).

Why (owner, 2026-11-30): subtitle / TED translators saw the video and wrote what the English line does not say
(«But a lot of people don't love it so much» → «…не любят смотреть телевизор»), or the Russian line was glued to
the next replica. Each case found by tools/ctx_check.py was read and decided one by one:
    {"id": …, "do": "ru",   "ru": "…"}  the Russian says what the English says; what only the video explains
                                         is in [square brackets]: «Но многие не любят [телевизор] так сильно»
    {"id": …, "do": "drop"}              the line itself is garbled — the example is rejected
    {"id": …, "do": "keep"}              the source translation is fine
The source translation is kept in "ru_src"; ru_by becomes "model".
    python tools/apply_ru_fixes.py
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EX = ROOT / "data" / "corpus" / "examples.jsonl"
FIX = ROOT / "data" / "corpus" / "ru_fixes.jsonl"
WN = ROOT / "data" / "corpus" / "ru_wn"


def main() -> int:
    fixes = {}
    for line in FIX.read_text(encoding="utf-8").splitlines():
        if line.strip():
            f = json.loads(line)
            fixes[f["id"]] = f
    rows = [json.loads(l) for l in EX.read_text(encoding="utf-8").splitlines() if l.strip()]
    n = Counter()
    # Wikinews has no translation at all: data/corpus/ru_wn/quotes.tsv (n<TAB>quote) + wNN.txt (n|перевод or n|D)
    wn_q = {}
    for line in (WN / "quotes.tsv").read_text(encoding="utf-8").splitlines():
        k, q = line.split("	", 1)
        wn_q[k] = q
    wn = {}
    for f in sorted(WN.glob("w*.txt")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if "|" in line:
                k, t = line.split("|", 1)
                wn[wn_q[k]] = t.strip()
    alive0 = Counter(e["guid"] for e in rows if "rejected" not in e.get("status", []))
    for e in rows:
        t = wn.get(e["quote"])
        if t is None or e["id"] in fixes or (e.get("ru") and e.get("ru_by") != "model"):
            continue
        if t == "D":
            if "rejected" not in e.get("status", []) and alive0[e["guid"]] > 1:
                e.setdefault("status", []).append("rejected")
                e["reject_reason"] = "garbled news line (no clear sentence)"
                alive0[e["guid"]] -= 1
                n["wn_drop"] += 1
        elif e.get("ru") != t:
            e["ru"] = t
            e["ru_by"] = "model"
            e.setdefault("checks", {})["translation"] = "model"
            n["wn_ru"] += 1
    # the full review of source translations (owner, 2026-11-30: «перевести все без кривых субтитров»):
    # data/corpus/ru_rev/queue.tsv (n, risk, ids, quote, ru) + rNNN.txt with only the changed lines (n|перевод, n|D)
    RV = ROOT / "data" / "corpus" / "ru_rev"
    if (RV / "queue.tsv").exists():
        q_ids = {}
        for line in (RV / "queue.tsv").read_text(encoding="utf-8").splitlines():
            k, _risk, ids, _q, _ru = line.split("	", 4)
            q_ids[k] = ids.split(",")
        for f in sorted(RV.glob("r*.txt")):
            for line in f.read_text(encoding="utf-8").splitlines():
                if "|" in line:
                    k, t = line.split("|", 1)
                    for i in q_ids[k.strip()]:   # a later file wins: r134+ redo old free translations literally
                        fixes[i] = {"id": i, "do": "drop"} if t.strip() == "D" else {"id": i, "do": "ru", "ru": t.strip()}
    # literal pass (owner, 2026-12-01/05: учебный перевод, близкий к оригиналу, слово видно в переводе):
    # data/corpus/ru_rev/lit*.txt — `example id|перевод` or `example id|D`; read by eye, word by word; wins over all above
    for f in sorted(RV.glob("lit*.txt")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if "|" in line and not line.startswith("#"):
                i, t = line.split("|", 1)
                fixes[i.strip()] = {"id": i.strip(), "do": "drop"} if t.strip() == "D" else {"id": i.strip(), "do": "ru", "ru": t.strip()}
    for e in rows:
        f = fixes.get(e["id"])
        if not f:
            continue
        ch = e.setdefault("checks", {})
        if f["do"] == "ru":
            if e.get("ru") != f["ru"]:
                e.setdefault("ru_src", e.get("ru", ""))
                e["ru"] = f["ru"]
                e["ru_by"] = "model"
                n["ru"] += 1
            ch["translation"] = "model-context"
        elif f["do"] == "drop":
            st = e.setdefault("status", [])
            if "rejected" not in st and alive0[e["guid"]] > 1:
                alive0[e["guid"]] -= 1
                st.append("rejected")
                e["reject_reason"] = "translation/quote misaligned (ctx_check)"
                n["drop"] += 1
        else:
            ch["translation"] = "model-context"
    # never leave a word without examples
    alive = Counter(e["guid"] for e in rows if "rejected" not in e.get("status", []))
    lost = {e["word"] for e in rows if alive[e["guid"]] == 0}
    if lost:
        print("refused: these words would lose every example:", ", ".join(sorted(lost)))
        return 1
    EX.write_text("".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n" for e in rows),
                  encoding="utf-8")
    print(f"fixes: {len(fixes)}; changed now: {dict(n)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
