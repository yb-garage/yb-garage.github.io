"""Matchbox temáticas desde la Matchbox Wiki. Uso: build_mb.py raw.json out.json"""
import sys,json,re,hashlib,collections
sys.path.insert(0,'/tmp/cat');from parse import *
d=json.load(open(sys.argv[1]))
def g(r,*ks):
    for k in ks:
        for h in r:
            if h.lower().startswith(k.lower()): return r[h]
    return ''
TH=[(r'Jurassic','jurassic'),(r'Matchbox: The Movie','mbmovie'),(r'Disney','disney')]
items=[];seen=set()
for page,v in d.items():
    t=next(k for r,k in TH if re.search(r,page))
    ym=re.search(r'(19|20)\d\d',page);pyear=ym.group(0) if ym else ''
    if page.startswith('The Lost World'): pyear='1997'
    for sec,hdr,rows in tables(v['text']):
        if not any(re.match(r'(Model Name|Name|Set Name|Casting)',h) for h in hdr): continue
        for r in rows:
            nraw=g(r,'Model Name','Name','Set Name','Casting');name=clean(nraw)
            name=re.sub(r'\s*/\s*\(.*$','',name).strip(' /')
            if not name: continue
            toy=clean(g(r,'Toy #','Card #'));mb=clean(g(r,'Model #','Model Number'))
            key=('mb',page,sec,toy,mb,name)
            if key in seen: continue
            seen.add(key)
            ys=re.search(r'(19|20)\d\d',sec);year=ys.group(0) if ys else pyear
            tier='multipack' if re.search(r'Pack|Set|Transporter|Mission Force|Rage Rigs|Playset|Tracker',sec+' '+page) else 'basico'
            if re.search(r'Legacy|Premium',sec): tier='premium'
            loose=files(g(r,'Photo Loose','Photo Model','Photo'));card=files(g(r,'Photo Carded','Card','Photo Set','Photo Boxed'))
            allf=files(' '.join(r.values()));allf=[f for f in allf if 'Not Available' not in f];loose=[f for f in loose if 'Not Available' not in f];img=(loose or allf or [None])[0];cimg=(card or [None])[0]
            if cimg==img:cimg=None
            items.append(dict(id='mb-'+hashlib.sha1('|'.join(key).encode()).hexdigest()[:10],theme=t,tier=tier,brand='mb',
              series=page+(' — '+sec if sec and sec not in ('Models','Singles') else ''),page=page,year=year,col=mb,toy=toy,name=name,
              casting_page=link(nraw),color='',wheels='',extra='',notes=clean(g(r,'Notes','Series'))[:160],img=img,card_img=cimg,revid=v['revid']))
json.dump(items,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
print(len(items),collections.Counter((i['theme'],i['tier']) for i in items))
