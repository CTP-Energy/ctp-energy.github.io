#!/usr/bin/env python3
"""Title-case every CTP Energy article title: front matter + index link text.
AP-style: minor words (<=3-letter articles/prepositions/conjunctions) lower
unless first/last or after : ? . ! —. Acronyms and brand casing preserved.
"""
import html, json, os, re, sys

MINOR = {"a","an","the","and","but","or","nor","for","so","yet","as","at","by",
         "in","of","on","per","to","up","via","vs","vs."}
# exact-casing map, keyed by lowercased word
SPECIAL = {
    "ctp":"CTP","ctpsci":"CTPSci","ctpidm":"CTPIDM","eos":"EOS","ufo":"UFO",
    "uap":"UAP","uaps":"UAPs","dna":"DNA","ftl":"FTL","tam":"TAM","pmf":"PMF",
    "ctpesp":"CTPESP","ctpcsa":"CTPCSA","ctphot":"CTPHOT","ctppqps":"CTPPQPS",
    "ctpecotp":"CTPECOTP","ctpisps":"CTPISPs","ctporl":"CTPORL","matsci":"MatSci",
    "cefm":"CeFM","blip":"BLiP","linkedin":"LinkedIn","ctpcraft":"CTPcraft",
    "whatthebleep":"WhattheBleep","i":"I","q&a":"Q&A","x-files":"X-Files",
    "c-domain":"C-domain","p-domain":"P-domain","c-energy":"C-energy",
    "t-energy":"T-energy","ctp-eos":"CTP-EOS","deeptech":"Deeptech",
}

def cap_word(w, force):
    """Capitalize one word (may contain hyphens/slashes/apostrophes)."""
    low = w.lower()
    if low in SPECIAL:
        return SPECIAL[low]
    if "/" in w:
        return "/".join(cap_word(p, True) for p in w.split("/"))
    if "-" in w:
        parts = w.split("-")
        out = []
        for i, p in enumerate(parts):
            if not p:
                out.append(p); continue
            pl = p.lower()
            if pl in SPECIAL:
                out.append(SPECIAL[pl])
            elif i > 0 and pl in MINOR:
                out.append(pl)
            elif re.search(r"[a-z][A-Z]", p):      # internal caps: keep
                out.append(p)
            else:
                out.append(cap_simple(p))
        return "-".join(out)
    if not force and low in MINOR:
        return low
    if re.search(r"[a-z][A-Z]", w):                # CTPSci, LinkedIn, McX
        return w
    return cap_simple(w)

def cap_simple(w):
    # possessives/contractions: Drazen's, Won't, What's, It's, I'm
    m = re.match(r"^([A-Za-z]+)(['’](?:s|t|re|ve|ll|d|m))$", w)
    if m:
        base = SPECIAL.get(m.group(1).lower(), m.group(1).capitalize())
        return base + m.group(2).lower()
    if w.isdigit() or re.match(r"^\d", w):
        return w
    return w[:1].upper() + w[1:].lower()

TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9&'’\-/]*[A-Za-z0-9]|[A-Za-z]|\d[\d,%]*[A-Za-z]*")

def titlecase(title):
    if not title.strip():
        return title
    tokens = list(TOKEN.finditer(title))
    if not tokens:
        return title
    out, last = [], 0
    for i, m in enumerate(tokens):
        out.append(title[last:m.start()])
        word = m.group(0)
        before = title[:m.start()].rstrip()
        force = (i == 0 or i == len(tokens) - 1
                 or before.endswith((":", "?", ".", "!", "—", "–", "Copy of")))
        # word right after opening quote/paren at start counts as first
        if i == 0:
            force = True
        out.append(cap_word(word, force) if re.search(r"[A-Za-z]", word) else word)
        last = m.end()
    out.append(title[last:])
    return "".join(out)

def main():
    root = os.path.join(os.path.dirname(__file__), "..")
    cdir = os.path.join(root, "content", "articles")
    changes = []
    for fn in sorted(os.listdir(cdir)):
        if not fn.endswith(".md") or fn == "_index.md":
            continue
        path = os.path.join(cdir, fn)
        text = open(path, encoding="utf-8").read()
        m = re.search(r'^title:\s*"(.*)"\s*$', text, re.M)
        if not m:
            print("NO TITLE LINE:", fn); continue
        try:
            old = json.loads('"' + m.group(1) + '"')
        except Exception:
            old = m.group(1)
        new = titlecase(old)
        if new != old:
            esc = json.dumps(new, ensure_ascii=False)[1:-1]
            text = text[:m.start(1)] + esc + text[m.end(1):]
            open(path, "w", encoding="utf-8").write(text)
            changes.append((fn, old, new))
    # index link texts
    ipath = os.path.join(cdir, "_index.md")
    itext = open(ipath, encoding="utf-8").read()
    idx_changes = 0
    def fix_link(m):
        nonlocal idx_changes
        raw = m.group(2)
        old = html.unescape(raw)
        new = titlecase(old)
        if new != old:
            idx_changes += 1
            return m.group(1) + html.escape(new, quote=False).replace("'", "&#x27;") + m.group(3)
        return m.group(0)
    itext2 = re.sub(r'(<a href="/articles/[^"]+/">)(.*?)(</a>)', fix_link, itext)
    if itext2 != itext:
        open(ipath, "w", encoding="utf-8").write(itext2)
    for fn, old, new in changes:
        print(f"{old!r} -> {new!r}")
    print(f"article titles changed: {len(changes)}; index links changed: {idx_changes}")

if __name__ == "__main__":
    main()
