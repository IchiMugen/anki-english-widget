"""Source registry: one record per real text an example is quoted from (data/corpus/sources.jsonl).

    {"id": "ted:1", "type": "talk", "title": "Averting the climate crisis", "author": "Al Gore",
     "url": "https://www.ted.com/talks/al_gore_averting_the_climate_crisis", "date": "2006",
     "variety": "", "register": "spoken-prepared", "license": "...", "public": false,
     "via": "OPUS TED2020 v1", "retrieved": "2026-11-26"}

Licence policy (what may be shipped where):
  * private deck  — any source below, as short quotes for personal study;
  * public deck   — the same sources as the private one (owner's decision 2026-11-28: the project is
                    non-commercial, made for personal study, and everyone uses it for themselves). Every quote
                    is verbatim and carries its attribution (talk / film / book / article). Known risk, accepted
                    by the owner: film dialogue and subtitle translations are not openly licensed — a takedown
                    request would remove the file, so the code must keep working without data/corpus.
                    "public" below marks openly licensed sources (for reports), it no longer filters the deck.
"""
from __future__ import annotations

import datetime
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data" / "corpus" / "sources.jsonl"
UA = "english-trainer-corpus/1.0 (personal vocabulary study)"
TODAY = datetime.date.today().isoformat()

KINDS = {
    "ted": dict(type="talk", register="spoken-prepared", public=True, via="OPUS TED2020 v1",
                license="TED Talks Usage Policy (CC BY-NC-ND 4.0); Russian: TED volunteer translators"),
    "sub": dict(type="film", register="spoken-scripted", public=False, via="OPUS OpenSubtitles v2018",
                license="copyrighted film/series dialogue; short quote for personal study only; "
                        "Russian: subtitle translators (opensubtitles.org)"),
    "gut": dict(type="book", register="written-literary", public=True, via="Project Gutenberg",
                license="public domain (USA)"),
    "wn": dict(type="news", register="written-news", public=True, via="Wikinews API",
               license="CC BY 2.5 (Wikinews contributors)"),
}

# Project Gutenberg books: id -> (author, title, first published, variety, register)
BOOKS = {
    64317: ("F. Scott Fitzgerald", "The Great Gatsby", "1925", "en-US", "written-literary"),
    805: ("F. Scott Fitzgerald", "This Side of Paradise", "1920", "en-US", "written-literary"),
    9830: ("F. Scott Fitzgerald", "The Beautiful and Damned", "1922", "en-US", "written-literary"),
    863: ("Agatha Christie", "The Mysterious Affair at Styles", "1920", "en-GB", "written-literary"),
    1155: ("Agatha Christie", "The Secret Adversary", "1922", "en-GB", "written-literary"),
    2852: ("Arthur Conan Doyle", "The Hound of the Baskervilles", "1902", "en-GB", "written-literary"),
    8164: ("P. G. Wodehouse", "My Man Jeeves", "1919", "en-GB", "written-literary"),
    543: ("Sinclair Lewis", "Main Street", "1920", "en-US", "written-literary"),
    1156: ("Sinclair Lewis", "Babbitt", "1922", "en-US", "written-literary"),
    541: ("Edith Wharton", "The Age of Innocence", "1920", "en-US", "written-literary"),
    1056: ("Jack London", "Martin Eden", "1909", "en-US", "written-literary"),
    233: ("Theodore Dreiser", "Sister Carrie", "1900", "en-US", "written-literary"),
    8867: ("Booth Tarkington", "The Magnificent Ambersons", "1918", "en-US", "written-literary"),
    416: ("Sherwood Anderson", "Winesburg, Ohio", "1919", "en-US", "written-literary"),
    242: ("Willa Cather", "My Ántonia", "1918", "en-US", "written-literary"),
    140: ("Upton Sinclair", "The Jungle", "1906", "en-US", "written-literary"),
    308: ("Jerome K. Jerome", "Three Men in a Boat", "1889", "en-GB", "written-literary"),
    35: ("H. G. Wells", "The Time Machine", "1895", "en-GB", "written-literary"),
    351: ("W. Somerset Maugham", "Of Human Bondage", "1915", "en-GB", "written-literary"),
    222: ("W. Somerset Maugham", "The Moon and Sixpence", "1919", "en-GB", "written-literary"),
    2641: ("E. M. Forster", "A Room with a View", "1908", "en-GB", "written-literary"),
    2946: ("E. M. Forster", "Howards End", "1910", "en-GB", "written-literary"),
    160: ("Kate Chopin", "The Awakening", "1899", "en-US", "written-literary"),
    16317: ("Dale Carnegie, J. Berg Esenwein", "The Art of Public Speaking", "1915", "en-US", "written-nonfiction"),
    2274: ("Arnold Bennett", "How to Live on 24 Hours a Day", "1908", "en-GB", "written-nonfiction"),
    5827: ("Bertrand Russell", "The Problems of Philosophy", "1912", "en-GB", "written-nonfiction"),
    58820: ("Dorothy L. Sayers", "Whose Body?", "1923", "en-GB", "written-literary"),
    1342: ("Jane Austen", "Pride and Prejudice", "1813", "en-GB", "written-literary-archaic"),
    67138: ("Ernest Hemingway", "The Sun Also Rises", "1926", "en-US", "written-literary"),
}


def get(url: str, tries: int = 5) -> bytes:
    """GET with polite retries: on 429/503 wait as the server asks (Retry-After) or back off."""
    import urllib.error
    for k in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or k == tries - 1:
                raise
            wait = e.headers.get("Retry-After")
            time.sleep(int(wait) if wait and wait.isdigit() else 10 * (k + 1))
    raise RuntimeError("unreachable")


def load() -> dict[str, dict]:
    out = {}
    if SOURCES.exists():
        for line in SOURCES.read_text(encoding="utf-8").splitlines():
            if line.strip():
                s = json.loads(line)
                out[s["id"]] = s
    return out


def save(src: dict[str, dict]) -> None:
    SOURCES.parent.mkdir(parents=True, exist_ok=True)
    SOURCES.write_text("".join(json.dumps(s, ensure_ascii=False, separators=(",", ":")) + "\n"
                               for _, s in sorted(src.items())), encoding="utf-8")


def base(kind: str, sid: str, **kw) -> dict:
    s = {"id": sid, **{k: v for k, v in KINDS[kind].items()}, "retrieved": TODAY}
    s.update({k: v for k, v in kw.items() if v is not None})
    return s


# ----------------------------------------------------------------------------- resolvers
def ted(talk: int) -> dict:
    """ted.com/talks/view/id/N redirects to the talk page; its <title> is "Speaker: Title | TED Talk"."""
    url = f"https://www.ted.com/talks/view/id/{talk}"
    author = title = date = None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            url = r.geturl()
            page = r.read().decode("utf-8", "replace")
        m = re.search(r"<title[^>]*>([^<]+)</title>", page)
        if m:
            t = re.sub(r"\s*\|\s*TED.*$", "", m.group(1).replace("&#x27;", "'").replace("&amp;", "&")).strip()
            if ": " in t:
                author, title = t.split(": ", 1)
            else:
                title = t
        d = re.search(r'"(?:recordedOn|recorded_at|filmedAt)"\s*:\s*"(\d{4})', page)
        date = d.group(1) if d else None
    except Exception as e:                               # keep the id; the check reports the gap
        title = f"TED talk #{talk} (page not resolved: {e.__class__.__name__})"
    time.sleep(1)
    return base("ted", f"ted:{talk}", title=title, author=author, url=url, date=date)


def subtitles(imdb_ids: list[str]) -> dict[str, dict]:
    """IMDb id -> title / year / film or series / country, from Wikidata (CC0)."""
    out = {}
    for i in range(0, len(imdb_ids), 80):
        chunk = imdb_ids[i:i + 80]
        values = " ".join(f'"tt{x.zfill(7)}"' for x in chunk)
        q = f"""SELECT ?imdb ?item ?itemLabel ?date ?typeLabel ?countryLabel ?seriesLabel WHERE {{
          VALUES ?imdb {{ {values} }} ?item wdt:P345 ?imdb.
          OPTIONAL {{ ?item wdt:P577 ?date. }} OPTIONAL {{ ?item wdt:P31 ?type. }}
          OPTIONAL {{ ?item wdt:P495 ?country. }} OPTIONAL {{ ?item wdt:P179 ?series. }}
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }} }}"""
        url = "https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(q)
        try:
            rows = json.loads(get(url))["results"]["bindings"]
        except Exception as e:
            print(f"wikidata failed: {e}")
            rows = []
        for r in rows:
            imdb = r["imdb"]["value"][2:].lstrip("0")
            o = out.setdefault(imdb, {"title": r["itemLabel"]["value"], "years": set(), "types": set(),
                                      "countries": set(), "series": None})
            if "date" in r:
                o["years"].add(r["date"]["value"][:4])
            if "typeLabel" in r:
                o["types"].add(r["typeLabel"]["value"])
            if "countryLabel" in r:
                o["countries"].add(r["countryLabel"]["value"])
            if "seriesLabel" in r:
                o["series"] = r["seriesLabel"]["value"]
        time.sleep(1)
    res = {}
    for imdb in imdb_ids:
        o = out.get(imdb.lstrip("0"))
        sid = f"sub:{imdb.lstrip('0')}"
        url = f"https://www.imdb.com/title/tt{imdb.zfill(7)}/"
        if not o or re.fullmatch(r"Q\d+", o["title"]):      # not in Wikidata / no English label
            s = imdb_suggest(imdb)
            res[sid] = base("sub", sid, url=url, **s) if s else \
                base("sub", sid, title=f"IMDb tt{imdb.zfill(7)} (title not resolved)", url=url)
            continue
        series = any("episode" in t or "series" in t for t in o["types"])
        ser = o["series"] if o["series"] and not re.fullmatch(r"Q[0-9]+", o["series"]) else None
        title = f'{ser}: {o["title"]}' if ser else o["title"]
        country = sorted(o["countries"])
        variety = ("en-US" if "United States" in country[:1] or country == ["United States of America"]
                   else "en-GB" if "United Kingdom" in country else "")
        if "United States of America" in country and not variety:
            variety = "en-US"
        res[sid] = base("sub", sid, type="series" if series else "film", title=title, url=url,
                        date=min(o["years"]) if o["years"] else None, country=", ".join(country) or None,
                        variety=variety or None)
    return res


def imdb_suggest(imdb: str) -> dict | None:
    """Fallback: IMDb's public search-box JSON (title, year, film / episode)."""
    tt = f"tt{imdb.zfill(7)}"
    try:
        req = urllib.request.Request(f"https://v3.sg.media-imdb.com/suggestion/x/{tt}.json",
                                     headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            d = [x for x in json.loads(r.read()).get("d", []) if x.get("id") == tt]
    except Exception:
        return None
    finally:
        time.sleep(0.5)
    if not d:
        return None
    x = d[0]
    series = "episode" in (x.get("qid", "") + x.get("q", "")).lower() or "series" in x.get("q", "").lower()
    return {"title": x.get("l"), "date": str(x["y"]) if x.get("y") else None,
            "type": "series" if series else "film"}


def book(gid: int) -> dict:
    author, title, year, variety, reg = BOOKS[gid]
    return base("gut", f"gut:{gid}", title=title, author=author, date=year, variety=variety,
                register=reg, type="essay" if reg == "written-nonfiction" else "book",
                url=f"https://www.gutenberg.org/ebooks/{gid}")


def wikinews(page: dict) -> dict:
    """page = the cached API record {pageid, title, revid, date}."""
    return base("wn", f"wn:{page['pageid']}", title=page["title"], author="Wikinews contributors",
                url=f"https://en.wikinews.org/w/index.php?oldid={page['revid']}", date=page.get("date"))
