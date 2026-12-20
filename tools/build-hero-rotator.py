#!/usr/bin/env python3
"""Build the CTP Energy hero-rotator article manifest.

Scans content/articles/*.md (the LinkedIn Articles-tab archive), takes each
article's FIRST image asset, and writes assets/hero/articles.json (built tree)
+ static/assets/hero/articles.json (Hugo source). The homepage hero JS loads
the manifest and appends one slide per article after the 3 standing hero
slides; each slide image is cover-cropped by CSS into the same 16:9 hero
viewport (object-fit:cover, centre) so scaling matches the existing hero —
no letterbox, no sidebar/blurred fill, no upscaled copies.

Articles with no image (or an empty/corrupt first image file) use the site
hero image so every article is in the rotator. Untitled articles are
labelled "Untitled Article — <date>".
"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FALLBACK = "/assets/hero/ctp-energy-hero.jpg"


def yaml_double_quoted(raw):
    """Decode escapes in a YAML double-quoted scalar (\\", \\u2019, ...).

    The title regex captures the raw front-matter text; without decoding,
    literal \\u2019 / \\" sequences end up in the hero caption.
    """
    try:
        return json.loads('"' + raw + '"')
    except Exception:
        return (raw.replace('\\"', '"').replace("\\'", "'")
                   .replace("\\u2019", "’").replace("\\u2018", "‘")
                   .replace("\\\\", "\\"))


def main():
    entries = []
    no_image = []
    for path in sorted(glob.glob(os.path.join(ROOT, "content/articles/*.md"))):
        if path.endswith("_index.md"):
            continue
        text = open(path, encoding="utf-8", errors="ignore").read()
        title_m = re.search(r'^title:\s*"(.*)"\s*$', text, re.M)
        date_m = re.search(r"^date:\s*(\S+)", text, re.M)
        url_m = re.search(r"^url:\s*(\S+)", text, re.M)
        title = (yaml_double_quoted(title_m.group(1)).strip() if title_m else "")
        date = date_m.group(1) if date_m else ""
        if not title:
            title = "Untitled Article — " + date if date else "Untitled Article"
        slug = os.path.splitext(os.path.basename(path))[0]
        url = url_m.group(1) if url_m else "/articles/" + slug + "/"
        img = None
        for src in re.findall(r'<img[^>]+src="([^"]+)"', text):
            local = os.path.join(ROOT, src.lstrip("/"))
            if os.path.isfile(local) and os.path.getsize(local) > 0:
                img = src
                break
        if img is None:
            img = FALLBACK
            no_image.append(slug)
        entries.append({"title": title, "url": url, "img": img, "date": date})
    entries.sort(key=lambda e: e["date"], reverse=True)  # newest first
    payload = json.dumps(entries, ensure_ascii=False, separators=(",", ":"))
    for dest in ("assets/hero/articles.json", "static/assets/hero/articles.json"):
        full = os.path.join(ROOT, dest)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w", encoding="utf-8").write(payload)
        print(dest, len(payload), "bytes")
    print("articles:", len(entries), "fallback-image:", len(no_image))
    for slug in no_image:
        print("  no first image:", slug)


if __name__ == "__main__":
    main()
