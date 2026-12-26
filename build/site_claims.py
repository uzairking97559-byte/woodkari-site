#!/usr/bin/env python3
"""Word check for the built pages: stops the build when a page carries a word from the list below.

Usage: python3 site_claims.py [folder]
Exit: 0 clean, 1 a listed word was found, 2 nothing could be read.
"""
import argparse, html, os, re, sys
from urllib.parse import unquote

SITE = "/home/user/woodkari-site"
SKIP_DIRS = {"build", "node_modules", "img", "fonts"}

RULES = [
    ("sheesham", "word list", r"\b(?:sheesham|shisham|seesam)\b"),
    ("rosewood", "word list", r"\brose[\s-]?wood\b"),
    ("teak", "word list", r"\bteak(?:[\s-]?wood)?\b(?![\s-]*(?:finish|polish|colou?r|tone|stain))"),
    ("olive wood", "word list", r"\bolive[\s-]?wood\b"),
    ("walnut as wood", "word list",
     r"\bwalnut\b(?![\s-]*(?:(?:wood[\s-]+)?(?:finish|polish)|colou?r|tone|stain|look|brown))"),
    ("food safe", "word list", r"\bfood[\s-]*(?:safe(?:ty)?|grade)\b"),
    ("certified", "word list", r"\bcertifi(?:ed|cations?)\b"),
    ("FSC", "word list",
     r"\bFSC\b"),
    ("making days", "word list", r"\b10\s*(?:to|-|\u2013)\s*15\s*(?:working\s+)?days\b"),
    ("team size", "word list", r"\b(?:four|seven|4|7)\s+karigars\b"),
    ("carved by hand", "word list",
     r"\bhand[\s-]*carv(?:ed|ing)\b|\bcarved\s+(?:\w+\s+)?by\s+hand\b"),
    ("care line", "word list", r"\b(?:dishwasher|microwave|damp cloth|direct sun(?:light)?)\b"),
]
RULES = [(n, d, re.compile(p, re.I)) for n, d, p in RULES]

# The same product text is copied into every page (search data) and into category cards: judge it once, by its own page.
INDEX = re.compile(r'\{"n":\s*"(?:[^"\\]|\\.)*",\s*"s":[^{}]*?"u":\s*"([^"]+)"[^{}]*\}')
CARD = re.compile(r'<a class="p(?: [^"]*)?"[^>]*?\shref="([^"#?]+\.html)"[^>]*>.*?</a>', re.S)


def page_code(name):
    m = re.fullmatch(r"(?:.*/)?design-([a-z0-9]+(?:-[a-z0-9]+)?)\.html", name)
    return m.group(1).upper() if m else name


def chunks(name, text):
    """(page the words belong to, words)."""
    for rx in (INDEX, CARD):
        for m in rx.finditer(text):
            yield m.group(1), m.group(0)
        text = rx.sub(" ", text)
    yield name, text


def find(pages):
    """pages = {file name: text}. Returns {(rule, source, code): [set of files, example]}."""
    hits, done = {}, {}
    for name, text in sorted(pages.items()):
        if not (name.endswith(".html") or name.endswith("llms.txt")):
            continue
        for owner, raw in chunks(name, text):
            found = done.get(raw)
            if found is None:
                s = " ".join(unquote(html.unescape(raw)).split())
                s = s.replace("\u2011", "-")  # non-breaking hyphen
                t = " ".join(re.sub(r"<[^>]+>", " ", s).split())  # words split by a tag
                found = done[raw] = []
                for n, d, rx in RULES:
                    # tag-free copy only when the raw text had no hit: keeps alt/meta checks, no double count
                    found += [(n, d, v[max(0, m.start() - 40):m.end() + 40])
                              for v, m in ([(s, m) for m in rx.finditer(s)] or [(t, m) for m in rx.finditer(t)])]
            for n, d, example in found:
                hits.setdefault((n, d, page_code(owner)), [set(), example])[0].add(name)
    return hits


def read_folder(folder):
    pages = {}
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for f in files:
            if f.endswith(".html") or f == "llms.txt":
                p = os.path.join(root, f)
                with open(p, encoding="utf-8", errors="replace") as fh:
                    pages[os.path.relpath(p, folder)] = fh.read()
    return pages


def report(hits):
    for (n, d, code), (files, example) in sorted(hits.items()):
        print(f"{code} | {n} | {d} | {len(files)} file | ...{example}...")


def stop_if_claims(pages):
    """For build/build.py: call before any file is written."""
    hits = find(pages)
    if hits:
        report(hits)
        sys.exit(f"SITE CLAIMS: {len(hits)} listed words. Kuch nahi likha gaya, pehle theek karo.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Fail on known listed words in the built site.")
    ap.add_argument("folder", nargs="?", default=SITE)
    a = ap.parse_args(argv)
    try:
        pages = read_folder(a.folder)
    except (OSError, ValueError) as e:
        print("SITE NAHI PADHI:", e)
        return 2
    if not pages:
        print("SITE NAHI PADHI: no .html or llms.txt in", a.folder)
        return 2
    hits = find(pages)
    report(hits)
    print(f"{len(pages)} files padhe. " + (f"GALAT SHABD: {len(hits)} (page x rule)" if hits else "SHABD THEEK (sirf is list ke)"))
    return 1 if hits else 0


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.exit(main())
