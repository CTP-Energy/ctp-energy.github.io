import re, os, glob, shutil, html, urllib.request
ROOT='/home/hatch/workspace/ctp-energy-hugo'
YT={
 '6957735423262264157':('d1m8Co3v6Fc','UFO - Miami - 1995'),
 '7226688848431915646':('YWNj06kQYk4','UFO over Miami 1995 - One of the best documented UFO'),
 '7911249270510245988':('QT_6S8Ev0Og','Caught on camera: Top 5 UFO sightings from New York to Iraq'),
 '8123878061568156317':('q-v8HIFFi6A','Navy pilots share real UAP UFO splash down into sea'),
 '8325979663402090030':('BwU06YUJRAk','CTP Energy Mission: Improvised talk-walk through'),
 '8625264079463884015':('YOcNXP65n44','Cigar or Rod shaped UFO'),
 '8760541743204720340':('S8497wn5cU4','NASA TV - Right Angle Turning UFO (2 UFOs Appear On the Screen)'),
 '8962786132389242884':('ubhFUcOytjo','Basics of CTP Energy Science'),
 '9146064541881563902':('rN1xz4ZHMXk','What The Bleep Do We Know - full movie'),
}
CARDS={
 '6938992035124311055':('Tuttle Capital UFO Disclosure ETF Fact Sheet | CTP Space Systems','https://www.linkedin.com/feed/update/urn:li:activity:7487183446784638976','https://media.licdn.com/dms/image/sync/v2/D4E27AQFoVgtBXQ_6yA/articleshare-shrink_800/B4EaBD4zDjIUAY-/0/1787845358099?e=1798387200&v=beta&t=nHeBq30RooggXcuQe1_dgpJhJQ1RLdjDn8GJnUimFNU'),
 '7057843746291484246':('CTP Energy | LinkedIn','https://www.linkedin.com/company/ctp-energy','https://media.licdn.com/dms/image/v2/D4E0BAQHveRr2Nq86tw/company-logo_400_400/B4EaJG8SbDGkAY-/0/1796486539343/ctp_energy_logo?e=1799280000&v=beta&t=TGRk_e9lkxJc_o1xHuzsuw2awRdiGbSRMS7Yj5HwmUA'),
 '8014979330540955478':('Tuttle Cap UFO Disclosure ETF Prospectus 485B 2.2.2026 | CTP Space Systems','https://www.linkedin.com/feed/update/urn:li:activity:7485351087542157313','https://media.licdn.com/dms/image/sync/v2/D4E27AQG34ES3G-C0cg/articleshare-shrink_800/B4EaBD4_vOIoAc-/0/1787845410072?e=1798387200&v=beta&t=ImQsg2MZp5sZ3rC_XFsBHa2XFZ6j2KlIMeLX8SFWeQc'),
 '8055584517597454605':("Donate to CTP: the continuation of Tesla's legacy",'https://www.gofundme.com/f/ctp-the-continuation-of-teslas-legacy/cl/s','https://media.licdn.com/dms/image/sync/v2/D4E27AQF4KfHYFADbmA/articleshare-shrink_1280_800/B4EaCHpecjIwAs-/0/1788982193062?e=1798387200&v=beta&t=nK-nlyLAZxVQxEXLpiWx2KVrO-hqEALQDVS5c7oHESs'),
}
def yt(vid,title):
 return (f'<div class="video-embed" style="position:relative;width:100%;max-width:720px;aspect-ratio:16/9;margin:1em auto">'
 f'<iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="{html.escape(title,quote=True)}" loading="lazy" '
 f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen '
 f'style="position:absolute;inset:0;width:100%;height:100%;border:0"></iframe></div>')
def li(urn,title):
 return (f'<div class="linkedin-embed" style="width:100%;max-width:504px;margin:1em auto">'
 f'<iframe src="https://www.linkedin.com/embed/feed/update/{urn}?collapsed=1" title="{html.escape(title,quote=True)}" loading="lazy" allowfullscreen '
 f'style="width:100%;height:542px;border:0;display:block"></iframe></div>')
def card(aid):
 title,url,img=CARDS[aid]
 return (f'<a class="linkedin-card" href="{url}" target="_blank" rel="noopener noreferrer" '
 f'style="display:block;width:100%;max-width:504px;margin:1em auto;text-decoration:none;border:1px solid rgba(128,128,128,.4);border-radius:8px;overflow:hidden">'
 f'<img src="/assets/linkedin-cards/{aid}.jpg" alt="{html.escape(title,quote=True)}" loading="lazy" style="width:100%;height:auto;display:block">'
 f'<span style="display:block;padding:.75em 1em;font-weight:700">{html.escape(title)}</span></a>')
# download card images local both trees
for aid,(title,url,img) in CARDS.items():
 data=urllib.request.urlopen(urllib.request.Request(img,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
 for d in [f'{ROOT}/assets/linkedin-cards',f'{ROOT}/static/assets/linkedin-cards']:
  os.makedirs(d,exist_ok=True); open(f'{d}/{aid}.jpg','wb').write(data)
 print('card img',aid,len(data))
changed=[]
counts={'yt':0,'craft':0,'card':0,'ugc_responsive':0}
files=glob.glob(f'{ROOT}/content/articles/*.md')+glob.glob(f'{ROOT}/articles/*/index.html')
for f in files:
 t=open(f).read(); orig=t
 def repl_pub(m):
  aid=m.group(1)
  if aid in YT: counts['yt']+=1; return yt(*YT[aid])
  if aid=='8712803372721022768': counts['craft']+=1; return li('urn:li:activity:7202408796386734082','Demonstration of CTP Energy - craft modulating (CEFM)')
  if aid in CARDS: counts['card']+=1; return card(aid)
  raise SystemExit(f'unknown {aid} {f}')
 t=re.sub(r'<iframe[^>]*src="https://www\.linkedin\.com/embeds/publishingEmbed\.html\?articleId=(\d+)"[^>]*>(?:</iframe>)?',repl_pub,t)
 # existing craft ugcPost -> responsive same playable embed
 def repl_ugc(m):
  counts['ugc_responsive']+=1; return li('urn:li:ugcPost:7202408784923701248','Demonstration of CTP Energy - craft modulating (CEFM)')
 t=re.sub(r'<iframe[^>]*src="https://www\.linkedin\.com/embed/feed/update/urn:li:ugcPost:7202408784923701248\?collapsed=1"[^>]*>(?:</iframe>)?',repl_ugc,t)
 if t!=orig:
  bk=f.replace(ROOT,'/home/hatch/workspace/backup-linkedin-embed-fix-dec20')
  os.makedirs(os.path.dirname(bk),exist_ok=True); shutil.copy2(f,bk)
  open(f,'w').write(t); changed.append(f.replace(ROOT+'/',''))
print(counts); print('\n'.join(changed)); open('/tmp/changed.txt','w').write('\n'.join(changed)+'\n')
