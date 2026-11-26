"""One-time migration to contract 3.0 (Authentic Language First). Safe to re-run.

    python tools/migrate_v3.py

1. data/corpus/examples.jsonl: old pilot statuses -> six separate checks (corpus/quality.py).
2. Every generated example of data/units.jsonl and the Example column of data/words.csv are moved to
   data/archive/synthetic_legacy.jsonl (status synthetic_legacy) — kept for comparison/recovery,
   never used by cards. units.jsonl keeps meanings, forms, contrasts, collocations, mistakes.
3. Unit status: the old enrichment status goes to legacy_status; status becomes the authentic coverage.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
import units  # noqa: E402
from corpus import collect, quality  # noqa: E402

ARCHIVE = ROOT / "data" / "archive" / "synthetic_legacy.jsonl"


def migrate_pilot() -> int:
    ex = collect.load_examples()
    n = 0
    for e in ex.values():
        if "checks" in e:
            continue
        old = set(e.get("status", []))
        checks = {"source": "script" if "verified_source" in old else None,
                  "context": "model", "meaning": "model", "grammar": "model",
                  # a source translation was compared with the quote by the model; the model's own
                  # translations were not checked by anyone else
                  "translation": "model" if e.get("ru_by") == "source" else None,
                  "human": False}
        e["checks"] = checks
        e["status"] = quality.status(checks, rejected="rejected" in old)
        e["lang"] = "en"
        e.pop("checked_by", None)
        n += 1
    collect.save_examples(ex)
    return n


def archive_synthetic() -> int:
    U = units.load()
    with open(build.WORDS, encoding="utf-8-sig", newline="") as f:
        legacy_ex = {build.note_guid({k: (v or "").strip() for k, v in r.items()}): (r.get("Example") or "").strip()
                     for r in csv.DictReader(f)}
    old = {}
    if ARCHIVE.exists():
        for line in ARCHIVE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                a = json.loads(line)
                old[a["guid"]] = a
    n = 0
    for g, u in U.items():
        if "examples" in u or g not in old:
            a = old.get(g, {"guid": g, "en": u["en"], "status": "synthetic_legacy", "examples": []})
            a["examples"] = a["examples"] or u.get("examples", [])
            a["words_csv_example"] = legacy_ex.get(g, a.get("words_csv_example", ""))
            old[g] = a
            n += len(u.get("examples", []))
            u.pop("examples", None)
        if u.get("status") in ("rich", "migrated"):
            u["legacy_status"] = u["status"]
        q = units.load_corpus().get(g, [])
        u["status"] = quality.coverage(q, u.get("meanings", []))
    ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
    order = list(U)
    ARCHIVE.write_text("".join(json.dumps(old[g], ensure_ascii=False, separators=(",", ":")) + "\n"
                               for g in order if g in old), encoding="utf-8")
    units.save(U, order)
    return n


if __name__ == "__main__":
    print(f"pilot examples migrated: {migrate_pilot()}")
    print(f"synthetic examples archived: {archive_synthetic()} -> {ARCHIVE.relative_to(ROOT)}")
