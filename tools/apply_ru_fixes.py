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


def main() -> int:
    fixes = {}
    for line in FIX.read_text(encoding="utf-8").splitlines():
        if line.strip():
            f = json.loads(line)
            fixes[f["id"]] = f
    rows = [json.loads(l) for l in EX.read_text(encoding="utf-8").splitlines() if l.strip()]
    n = Counter()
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
            if "rejected" not in st:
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
