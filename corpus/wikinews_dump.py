"""Corpus Ingestion: Wikinews (CC BY 2.5) from the official dump, instead of one API call per word.

    python corpus/wikinews_dump.py      # corpus_raw/wikinews_dump/enwikinews.xml.bz2 -> articles.jsonl

Only published main-namespace articles ({{publish}}); the text is the article body without the
Sources / Related news sections; revid gives a permanent link (index.php?oldid=…).
"""
from __future__ import annotations

import bz2
import json
import re
import xml.etree.ElementTree as ET   # the official Wikimedia dump we downloaded; expat does not fetch external entities
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "corpus_raw" / "wikinews_dump"
DUMP_URL = "https://dumps.wikimedia.org/enwikinews/latest/enwikinews-latest-pages-articles.xml.bz2"


def strip_wikitext(t: str) -> str:
    t = re.split(r"\n==+\s*(Sources?|Related news|External links|See also|Notes)\s*==+", t, flags=re.I)[0]
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    t = re.sub(r"<ref[^>/]*/>|<ref[^>]*>.*?</ref>", "", t, flags=re.S | re.I)
    t = re.sub(r"\{\|.*?\|\}", "", t, flags=re.S)                         # tables
    # inline link templates render as their text: {{w|Hu Jintao}}, {{w|President|president}}
    t = re.sub(r"\{\{\s*(?:w|wikipedia|wp)\s*\|([^{}|]*)(?:\|([^{}|]*))?[^{}]*\}\}",
               lambda m: (m.group(2) or m.group(1)).strip(), t, flags=re.I)
    for _ in range(6):                                                     # nested templates
        t2 = re.sub(r"\{\{[^{}]*\}\}", "", t)
        if t2 == t:
            break
        t = t2
    t = re.sub(r"\[\[(?:File|Image|Category|w:Category|commons:)[^\[\]]*(?:\[\[[^\]]*\]\][^\[\]]*)*\]\]", "", t, flags=re.I)
    t = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", t)              # [[a|b]] -> b
    t = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", t)                 # [url text] -> text
    t = re.sub(r"\[https?://\S+\]", "", t)
    t = re.sub(r"'{2,}", "", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"^\s*[=*#:;].*$", "", t, flags=re.M)                     # headings, lists, indents
    t = t.replace("&nbsp;", " ").replace("&amp;", "&").replace("&quot;", '"')
    return "\n\n".join(" ".join(p.split()) for p in re.split(r"\n\s*\n", t) if p.strip())


def main() -> None:
    src = D / "enwikinews.xml.bz2"
    out = D / "articles.jsonl"
    n = 0
    with bz2.open(src, "rb") as f, open(out, "w", encoding="utf-8") as w:
        ns = ""
        for ev, el in ET.iterparse(f, events=("end",)):
            tag = el.tag.split("}")[-1]
            if tag != "page":
                continue
            ns = el.tag[: el.tag.index("}") + 1] if "}" in el.tag else ""
            if el.findtext(f"{ns}ns") == "0" and el.find(f"{ns}redirect") is None:
                rev = el.find(f"{ns}revision")
                text = rev.findtext(f"{ns}text") or ""
                if re.search(r"\{\{\s*publish", text, re.I):
                    m = re.search(r"\{\{\s*date\s*\|\s*([^}|]+)", text, re.I)
                    body = strip_wikitext(text)
                    if len(body) > 300:
                        w.write(json.dumps({"pageid": int(el.findtext(f"{ns}id")), "title": el.findtext(f"{ns}title"),
                                            "revid": int(rev.findtext(f"{ns}id")),
                                            "date": m.group(1).strip() if m else None, "text": body},
                                           ensure_ascii=False) + "\n")
                        n += 1
            el.clear()
    print(f"wikinews: {n} published articles -> {out}")


if __name__ == "__main__":
    main()
