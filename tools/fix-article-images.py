#!/usr/bin/env python3
"""Extract LinkedIn article images from live Pulse pages, localize, caption below photo.
Archive: ~/workspace/linkedin-archive zips (Articles HTML with pulse URLs).
Fallback for unpublished drafts (no pulse): branded original placeholder, caption kept.
Patches content/articles/*.md and built articles/*/index.html identically.
"""
import glob, re, os, html, json, hashlib, unicodedata, urllib.request, zipfile, io, time, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser('~/workspace/ctp-energy-hugo')
CACHE = os.path.expanduser('~/workspace/ctp-energy-hugo/hidden-backup-2026-12-20/pulse-cache'); os.makedirs(CACHE, exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'}

def norm(s):
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))
    if '\\u' in s:
        try: s = s.encode().decode('unicode_escape')
        except Exception: pass
    return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFKD', s).lower()).strip()

# --- archive ---
arch = []
zf = zipfile.ZipFile(os.path.expanduser('~/workspace/linkedin-archive/linkedin-archive-part1-2026-12-01.zip'))
for name in zf.namelist():
    if name.startswith('Articles/Articles/') and name.endswith('.html'):
        t = zf.read(name).decode('utf-8', 'ignore')
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S); pulse = None
        if h1:
            m = re.search(r'href="(https://www\.linkedin\.com/pulse/[^"]+)"', h1.group(1))
            if m: pulse = html.unescape(m.group(1))
        arch.append(dict(file=os.path.basename(name), pulse=pulse, words=set(norm(t).split())))

def fetch(url):
    key = hashlib.sha1(url.encode()).hexdigest()
    p = os.path.join(CACHE, key + '.html')
    if os.path.exists(p): return open(p, errors='ignore').read()
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read().decode('utf-8', 'ignore')
    open(p, 'w').write(data); time.sleep(0.4)
    return data

def pulse_images(url):
    """[(img_url, caption)] cover first, then inline in order."""
    t = fetch(url); out = []
    m = re.search(r'<img class="cover-img__image[^>]*src="([^"]+)"[^>]*>', t)
    if m:
        cap = re.search(r'cover-img__caption[^>]*>(.*?)</figcaption>', t, re.S)
        out.append((html.unescape(m.group(1)), html.unescape(re.sub(r'<[^>]+>', '', cap.group(1))).strip() if cap else ''))
    # inline: img alt="Article content" ... followed optionally by figcaption
    for m in re.finditer(r'<img alt="Article content"[^>]*data-delayed-url="([^"]+)"[^>]*>(?:\s*</figure>|\s*<figcaption[^>]*>(.*?)</figcaption>)?', t, re.S):
        cap = html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip() if m.group(2) else ''
        out.append((html.unescape(m.group(1)), cap))
    return out

def save_image(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 2000: return True
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=60) as r: data = r.read()
        im = Image.open(io.BytesIO(data)).convert('RGB')
        if im.width > 1200: im = im.resize((1200, int(im.height * 1200 / im.width)), Image.LANCZOS)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        im.save(dest, 'JPEG', quality=82)
        return True
    except Exception as e:
        print('DL FAIL', url[:100], e); return False

def placeholder(dest, seed, title):
    if os.path.exists(dest): return True
    h = int(hashlib.sha1(seed.encode()).hexdigest()[:8], 16)
    palettes = [((8,20,48),(0,180,220)), ((20,8,48),(150,80,255)), ((4,32,32),(0,220,180)), ((40,16,4),(255,160,60))]
    bg, fg = palettes[h % len(palettes)]
    im = Image.new('RGB', (1200, 675), bg); d = ImageDraw.Draw(im, 'RGBA')
    import random; rng = random.Random(h)
    for i in range(90):
        x, y = rng.uniform(0,1200), rng.uniform(0,675); r = rng.uniform(1,4)
        d.ellipse([x-r,y-r,x+r,y+r], fill=(255,255,255,rng.randint(60,220)))
    cx, cy = 600, 320
    for r in (90,150,215,285):
        d.ellipse([cx-r,cy-r*0.62,cx+r,cy+r*0.62], outline=fg+(160,), width=3)
    d.ellipse([cx-34,cy-34,cx+34,cy+34], fill=fg+(230,))
    try: font = ImageFont.truetype(os.path.expanduser('~/workspace/fonts/Orbitron.ttf'), 34)
    except Exception: font = ImageFont.load_default()
    d.text((36, 606), 'CTP ENERGY\u2122', font=font, fill=(255,255,255))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    im.save(dest, 'JPEG', quality=85); return True

stats = dict(articles=0, real=0, placeholder=0, extra_inserted=0, removed_empty=0, pulse_pages=0, no_pulse=0)
report = []
for md in sorted(glob.glob(os.path.join(ROOT, 'content/articles/*.md'))):
    base = os.path.basename(md)
    if base == '_index.md': continue
    slug = base[:-3]
    text = open(md, errors='ignore').read()
    title_m = re.search(r'title: "(.*?)"', text); title = title_m.group(1) if title_m else slug
    if 'media.licdn' not in text and 'src=""' not in text: continue
    img_tags = list(re.finditer(r'<img\b[^>]*>', text))
    if not img_tags and 'new-space-economy' not in slug:
        # still may need extra images from pulse? only if pulse has images and article has none -> insert cover
        pass
    words = set(norm(text).split())
    best = max(arch, key=lambda a: len(words & a['words']) / max(1, min(len(words), len(a['words']))))
    score = len(words & best['words']) / max(1, min(len(words), len(best['words'])))
    pulse = best['pulse'] if score >= 0.6 else None
    # special: linked New Space Economy item, image URL already fresh
    fresh = []
    if 'new-space-economy' in slug:
        for m in img_tags:
            sm = re.search(r'src="([^"]+)"', m.group(0))
            if sm: fresh.append((html.unescape(sm.group(1)), 'New Space Economy'))
        pulse = None
    elif pulse:
        try:
            fresh = pulse_images(pulse); stats['pulse_pages'] += 1
        except Exception as e:
            print('PULSE FAIL', slug, e); fresh = []
    else:
        stats['no_pulse'] += 1
    stats['articles'] += 1
    # build replacement list aligned to existing img tags
    replacements = []  # (local_src, caption, is_real)
    for i, m in enumerate(img_tags):
        tag = m.group(0)
        alt_m = re.search(r'alt="([^"]*)"', tag); alt = html.unescape(alt_m.group(1)) if alt_m else ''
        # existing figcaption after tag
        tail = text[m.end():m.end()+600]
        cap_m = re.match(r'\s*<figcaption[^>]*>(.*?)</figcaption>', tail, re.S)
        existing_cap = html.unescape(re.sub(r'<[^>]+>', '', cap_m.group(1))).strip() if cap_m else ''
        dest_rel = f'assets/articles/{slug}/img-{i+1}.jpg'
        dest = os.path.join(ROOT, dest_rel)
        is_real = False; caption = existing_cap or alt
        if i < len(fresh):
            url, pcap = fresh[i]
            if save_image(url, dest): is_real = True
            if pcap: caption = pcap
        if not is_real:
            placeholder(dest, slug + str(i), title)
        # mirror to static source
        sdest = os.path.join(ROOT, 'static', dest_rel)
        os.makedirs(os.path.dirname(sdest), exist_ok=True)
        if not os.path.exists(sdest):
            import shutil; shutil.copy(dest, sdest)
        replacements.append(('/' + dest_rel, caption, is_real, alt))
        stats['real' if is_real else 'placeholder'] += 1
    # extra pulse images beyond existing tags -> append figures at end of body
    extras = []
    for j in range(len(img_tags), len(fresh)):
        url, pcap = fresh[j]
        dest_rel = f'assets/articles/{slug}/img-{j+1}.jpg'; dest = os.path.join(ROOT, dest_rel)
        if save_image(url, dest):
            sdest = os.path.join(ROOT, 'static', dest_rel)
            os.makedirs(os.path.dirname(sdest), exist_ok=True)
            if not os.path.exists(sdest):
                import shutil; shutil.copy(dest, sdest)
            extras.append(('/' + dest_rel, pcap)); stats['extra_inserted'] += 1; stats['real'] += 1
    # apply replacements to md and built html
    def apply(txt):
        tags = list(re.finditer(r'<img\b[^>]*>', txt))
        # only replace first len(replacements) article imgs; built html may have extra site imgs after content.
        # Identify article imgs: those with licdn or empty src, in order.
        cand = []
        for m in tags:
            sm = re.search(r'src="([^"]*)"', m.group(0))
            src = sm.group(1) if sm else ''
            if 'licdn' in src or src == '':
                cand.append(m)
        # if built html already localized (rerun), cand empty -> skip
        for m, (src, caption, is_real, alt) in zip(reversed(cand), reversed(replacements)):
            new_tag = f'<img src="{src}" alt="{html.escape(caption or alt or title, quote=True)}" style="max-width:100%;height:auto" loading="lazy">'
            txt = txt[:m.start()] + new_tag + txt[m.end():]
            # ensure caption below: if following figcaption exists, update it; else insert figure caption
            tail = txt[m.start()+len(new_tag):m.start()+len(new_tag)+700]
            cap_m = re.match(r'(\s*)<figcaption[^>]*>.*?</figcaption>', tail, re.S)
            if caption:
                cap_html = f'<figcaption>{html.escape(caption)}</figcaption>'
                if cap_m:
                    s0 = m.start()+len(new_tag); txt = txt[:s0] + cap_m.group(1) + cap_html + txt[s0+cap_m.end():]
                else:
                    s0 = m.start()+len(new_tag); txt = txt[:s0] + cap_html + txt[s0:]
        return txt
    new_text = apply(text)
    if extras and extras[0][0] not in new_text:
        fig = ''.join(f'<figure><img src="{s}" alt="{html.escape(c or title, quote=True)}" style="max-width:100%;height:auto" loading="lazy">' + (f'<figcaption>{html.escape(c)}</figcaption>' if c else '') + '</figure>' for s, c in extras)
        new_text = new_text.rstrip() + '\n' + fig + '\n'
    if new_text != text: open(md, 'w').write(new_text)
    built = os.path.join(ROOT, 'articles', slug, 'index.html')
    if os.path.exists(built):
        bt = open(built, errors='ignore').read(); nb = apply(bt)
        if extras and extras[0][0] not in nb:
            fig = ''.join(f'<figure><img src="{s}" alt="{html.escape(c or title, quote=True)}" style="max-width:100%;height:auto" loading="lazy">' + (f'<figcaption>{html.escape(c)}</figcaption>' if c else '') + '</figure>' for s, c in extras)
            nb = nb.replace('</main>', fig + '</main>', 1) if '</main>' in nb else nb + fig
        if nb != bt: open(built, 'w').write(nb)
    report.append(dict(slug=slug, pulse=pulse, score=round(score,3), imgs=len(img_tags), fresh=len(fresh),
                       real=sum(1 for r in replacements if r[2]), placeholder=sum(1 for r in replacements if not r[2])))
    print(slug, 'pulse' if pulse else 'NO-PULSE', 'imgs', len(img_tags), 'fresh', len(fresh),
          'real', report[-1]['real'], 'ph', report[-1]['placeholder'], flush=True)

json.dump(dict(stats=stats, report=report), open('/tmp/article-images-report.json', 'w'), indent=1)
print('STATS', stats)
