# Full review of subtitle / TED translations (owner, 2026-11-30)

«Перевести все без кривых субтитров»: every Russian translation that came from a subtitle or TED translator is read
against its English line and rewritten where it says more / less / something else (context from the video,
glued replicas, wrong meaning). What only the video explains goes in [square brackets].

* `queue.tsv` — n, risk, example ids, English, Russian (unique pairs, riskiest first:
  risk ≥3 = flagged by tools/ctx_check.py; 2 = pronoun in the English; 0–1 = the rest)
* `rNNN.txt` — only the changed lines: `n|новый перевод` or `n|D` (drop the example; never the last one of a word)
* applied by `tools/apply_ru_fixes.py` (idempotent), then tools/update.py + public release.

Workflow per chunk: `awk -F'\t' 'NR>A && NR<=B{print $1"|"$4" || "$5}' queue.tsv` → read → write rNNN.txt.
Progress: see the highest n in the last rNNN.txt (each chunk covers ~110–120 queue lines).
