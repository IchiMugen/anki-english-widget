"""Download the raw corpora into corpus_raw/ (git-ignored: large, licensed per source).

    python corpus/fetch.py            # everything that is missing
    python corpus/fetch.py gutenberg  # one source

Sources (see corpus/sources.py for licences and what may go into the public deck):
  ted2020        TED / TEDx talk transcripts + volunteer Russian translations (OPUS TED2020 v1)
  opensubtitles  film and series subtitles + Russian subtitles (OPUS OpenSubtitles v2018)
  gutenberg      public-domain books (Project Gutenberg plain text), list in GUTENBERG below
  wikinews       news articles are fetched on demand by corpus/search.py (Wikinews API, CC BY 2.5)

Nothing here bypasses logins, paywalls or rate limits: plain public downloads, one at a time.
"""
from __future__ import annotations

import io
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "corpus_raw"
UA = "english-trainer-corpus/1.0 (personal vocabulary study; contact via GitHub)"

OPUS = {
    "ted2020": "https://object.pouta.csc.fi/OPUS-TED2020/v1/moses/en-ru.txt.zip",
    "opensubtitles": "https://object.pouta.csc.fi/OPUS-OpenSubtitles/v2018/moses/en-ru.txt.zip",
}

# Public-domain books, mostly 1890s–1920s prose with a lot of dialogue (closest to modern usage),
# plus some essays / non-fiction for the written register. id -> short label (checked against the header).
GUTENBERG = {
    64317: "The Great Gatsby", 805: "This Side of Paradise", 9830: "The Beautiful and Damned",
    863: "The Mysterious Affair at Styles", 1155: "The Secret Adversary", 2852: "The Hound of the Baskervilles",
    8164: "My Man Jeeves", 543: "Main Street", 1156: "Babbitt", 541: "The Age of Innocence",
    1056: "Martin Eden", 233: "Sister Carrie", 8867: "The Magnificent Ambersons", 416: "Winesburg, Ohio",
    242: "My Antonia", 140: "The Jungle", 308: "Three Men in a Boat", 35: "The Time Machine",
    351: "Of Human Bondage", 222: "The Moon and Sixpence", 2641: "A Room with a View", 2946: "Howards End",
    160: "The Awakening", 16317: "The Art of Public Speaking", 2274: "How to Live on 24 Hours a Day",
    5827: "The Problems of Philosophy", 58820: "Whose Body?", 1342: "Pride and Prejudice",
    67138: "The Sun Also Rises", 4300: "Ulysses",
}
GUTENBERG.pop(4300)          # too experimental for usage examples; kept here as a note


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=600) as r:
        return r.read()


def fetch_opus(name: str) -> None:
    d = RAW / name
    if (d / f"{name}.done").exists():
        return
    d.mkdir(parents=True, exist_ok=True)
    z = d / "en-ru.zip"
    if not z.exists():
        print(f"{name}: downloading {OPUS[name]}")
        z.write_bytes(get(OPUS[name]))
    with zipfile.ZipFile(z) as zf:
        for n in zf.namelist():
            if n.endswith((".en", ".ru", ".ids", "README", "LICENSE")):
                print(f"{name}: extracting {n}")
                zf.extract(n, d)
    (d / f"{name}.done").write_text("ok")


def fetch_gutenberg() -> None:
    d = RAW / "gutenberg"
    d.mkdir(parents=True, exist_ok=True)
    for gid, label in GUTENBERG.items():
        p = d / f"pg{gid}.txt"
        if p.exists():
            continue
        print(f"gutenberg: {gid} {label}")
        # the official mirror (gutenberg.org itself answers 503 to scripts); path = digits without the last
        s = str(gid)
        base = "https://gutenberg.pglaf.org/" + ("/".join(s[:-1]) if len(s) > 1 else "0") + f"/{gid}/"
        for name in (f"{gid}-0.txt", f"{gid}.txt", f"{gid}-8.txt"):
            try:
                p.write_bytes(get(base + name))
                break
            except Exception:
                time.sleep(1)
        else:
            print("  not found on the mirror")
        time.sleep(2)                               # be polite


def main(which: list[str]) -> None:
    which = which or ["ted2020", "opensubtitles", "gutenberg"]
    for w in which:
        if w in OPUS:
            fetch_opus(w)
        elif w == "gutenberg":
            fetch_gutenberg()
        else:
            sys.exit(f"unknown source: {w}")


if __name__ == "__main__":
    main(sys.argv[1:])
