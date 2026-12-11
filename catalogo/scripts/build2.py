"""Catálogo por temáticas v0.2: todas las temáticas. Uso: build2.py raw1.json [raw2.json ...] -o items.json"""
import sys,json,re,hashlib,collections
sys.path.insert(0,'/tmp/cat');from parse import *
args=sys.argv[1:];out=args[args.index('-o')+1];srcs=args[:args.index('-o')]
d={}
for s in srcs: d.update(json.load(open(s)))
RX=[('spiderman',r'spider|venom|green goblin|doc ock|mysterio|vulture|miles morales|carnage|\brhino\b|gwen'),
 ('batman',r'batman|batmobile|joker|gotham|dark knight|batcycle|batwing|catwoman|penguin|riddler|\brobin\b|bat boat|batplane|tumbler'),
 ('avengers',r'marvel|avengers|iron man|captain america|thor|hulk|black panther|guardians|thanos|deadpool|x-men|wakanda|loki|wolverine|ant-man|doctor strange|eternals|shang|groot|rocket|black widow|hawkeye|ultron|quinjet|star-lord|gamora|falcon|vision|wasp'),
 ('dc',r'superman|wonder woman|\bflash\b|justice league|aquaman|green lantern|dc comics|(?<!/)\bdc\b|harley|teen titans|shazam|cyborg|darkseid|lex luthor'),
 ('fast',r'fast & furious|furious|fast and furious'),
 ('mario',r'mario|luigi|yoshi|bowser|peach|toad\b|nintendo'),
 ('tmnt',r'ninja turtles|tmnt|leonardo|raphael|donatello|michelangelo'),
 ('bttf',r'back to the future|time machine|delorean'),
 ('jurassic',r'jurassic'),
 ('starwars',r'star wars|mandalorian|millennium falcon|tie fighter|x-wing|darth|stormtrooper|r2-d2|c-3po'),
 ('ghostbusters',r'ghostbusters|ecto-1'),
 ('disney',r'disney|pixar|toy story|mickey|minnie|donald|goofy|lightyear|incredibles|\bcars\b'),
 ('looney',r'looney|bugs bunny|daffy|tweety|road runner'),
 ('godzilla',r'godzilla|kong'),
 ('transformers',r'transformers|bumblebee|optimus|ultra magnus|megatron|decepticon|autobot'),
 ('motu',r'masters of the universe|he-man|skeletor'),
 ('sonic',r'sonic'),
 ('minecraft',r'minecraft'),
 ('gaming',r'gran turismo|forza|need for speed|rocket league|halo'),
 ('bond',r'james bond|007|spy who loved me|no time to die|casino royale|you only live twice|spectre|goldfinger|skyfall|moonraker|thunderball|goldeneye|die another day|quantum of solace|licence to kill|for your eyes only|octopussy|view to a kill'),
 ('f1',r'formula one|formula 1|\bf1\b')]
def classify(txt):
    for k,r in RX:
        if re.search(r,txt,re.I): return k
META={'Formula One 10-Pack':{'year':'2026','toy':'JMM24','country':'Tailandia'}}
FORCE={'Hype Hauler':'dc','Track Fleet':'trackfleet','Track Stars Haulers':'trackfleet'}
SINGLE={'Hype Hauler','Ultra Magnus','Optimus Prime (Track Fleet)','Optimus Prime (Mattel Creations)'}
MULTI=r'Pop Culture|Replica Entertainment|Retro Entertainment|Hot Wheels Entertainment'
pages=[]
for t in d:
    if t.startswith('List of') or t.startswith('Formula One 5-Pack') or t in ('Batman (theme)','Formula One Collection'): continue
    pages.append(t)
def tier_of(page,sec):
    if re.search(r'Exclusive',sec): return 'exclusiva'
    if re.search(MULTI+r'|Premium|Collector Set|Formula One Collection|Car Culture',page): return 'premium'
    if re.search(r'(?<!Single )Packs?\b|-Pack|Set\b|\d-Car',page+' '+sec): return 'multipack'
    return 'basico'
def g(r,*ks):
    for k in ks:
        for h in r:
            if h.lower().startswith(k.lower()): return r[h]
    return ''
items=[];seen=set();stats=collections.Counter()
for page in sorted(pages):
    w=d[page]['text'];ym=re.search(r'(20\d\d|19\d\d)',page);pyear=ym.group(1) if ym else None
    multi=bool(re.search(MULTI,page)); ptheme=None if multi else (FORCE.get(page) or ('teamtransport' if 'Team Transport' in page else None) or classify(page))
    if not multi and not ptheme: stats['sin_tema:'+page]+=1;continue
    casting_pg=page.startswith('Formula 1 (')
    single=page in SINGLE
    for sec,hdr,rows in tables(w):
        if not casting_pg and not single and not any(re.match(r'(Casting|Name|Model)',h) for h in hdr): continue
        if len(hdr)<=3: continue
        for r in rows:
            name_raw=g(r,'Casting','Model','Name') if not casting_pg else '[['+page+']]'
            if single: name_raw='[['+page+']]'
            name=clean(name_raw) if not casting_pg else clean(g(r,'Team Represented'))
            if not name or name.lower() in ('tbd','tba','?'): continue
            th=clean(g(r,'Theme','Featured','Character','Team Represented'))
            if multi:
                t=classify(' '.join([th,name,sec])) or ('otros' if th or True else None)
            else:
                t=ptheme
                if page=='Marvel Character Cars' and classify(name)=='spiderman': t='spiderman'
            ys=re.search(r'(20\d\d|19\d\d)',sec)
            year=clean(g(r,'Year')) or (ys.group(1) if ys else pyear) or META.get(page,{}).get('year','')
            if casting_pg and year and int(year[:4])<2024: continue
            loose=files(g(r,'Photo Loose','Photo 1','Photo - Car','Photo'))
            card=files(g(r,'Photo Carded','Photo 2','Photo - Card','Photo Boxed','Photo Set'))
            NA=lambda L:[f for f in L if not re.search(r'Not.?Available|No.?Image|Noimage|Image.?Needed',f,re.I)]
            loose,card=NA(loose),NA(card)
            allf=NA(files(' '.join(r.values())))
            img=(loose or allf or [None])[0];cimg=(card or [None])[0]
            if cimg==img: cimg=None
            toy=clean(g(r,'Toy #')) or META.get(page,{}).get('toy','');color=clean(g(r,'Body Color','Color'))
            if page=='Hype Hauler' and 'DC' not in g(r,'Tampo'): continue
            key=(page,sec,toy,name,color)
            k2=(t,toy,name) if toy and '/' not in toy and len(toy)<8 else None
            if key in seen or (k2 and k2 in seen): stats['duplicados']+=1;continue
            seen.add(key)
            if k2: seen.add(k2)
            series=page+(' — '+sec if sec and sec not in ('Vehicles','Cars','Versions','Models') else '')
            tr=tier_of(page,sec)
            if single:
                series=(clean(g(r,'Series')).split(' / ')[0] or page)+(f' ({year})' if year else '');name=page
            if casting_pg:
                series=clean(g(r,'Series')).split(' / ')[0];series=series if re.search(r'\(20',series) else series+f' ({year})'
                tr='multipack' if 'Pack' in series else 'basico'
            items.append(dict(id=hashlib.sha1('|'.join(map(str,key)).encode()).hexdigest()[:10],theme=t,tier=tr,brand='hw',
              series=series,page=page,year=(year or '')[:4],col=clean(g(r,'Col #','Series #','Col.','Set #')),toy=toy,
              name=name,casting_page=link(name_raw),color=color,wheels=clean(g(r,'Wheel Type')),
              extra=th or clean(g(r,'Driver')),notes=clean(g(r,'Notes'))[:160],img=img,card_img=cimg,revid=d[page]['revid']))
# Track Fleet: un auto que ya está en otra temática (p. ej. Hype Hauler DC) no se duplica: se le añade also=['trackfleet']
def merge_lines():
    global items
    by={}
    for i in items:
        if i['theme']!='trackfleet' and i['toy']: by.setdefault(i['toy'].split(' / ')[0],[]).append(i)
    keep=[]
    for i in items:
        if i['theme']=='trackfleet' and i['toy'] and by.get(i['toy'].split(' / ')[0]):
            for o in by[i['toy'].split(' / ')[0]]: o.setdefault('also',[]).append('trackfleet') if 'trackfleet' not in o.get('also',[]) else None
            continue
        keep.append(i)
    items=keep
# Mario Kart: tablas de fotos y nombres alternados
def mario_kart(page):
    w=d[page]['text'];secs={};seen_k=set()
    for m in re.finditer(r'^(=+)\s*(.*?)\s*\1\s*$|^\{\|(.*?)^\|\}',w,re.M|re.S):
        if m.group(1): secs={k:v for k,v in secs.items() if k<len(m.group(1))};secs[len(m.group(1))]=clean(m.group(2));continue
        rows=[[c[1:] for c in re.split(r'\n(?=\|)',r.strip('\n')) if c.startswith('|') and not c.startswith('|}')] for r in re.split(r'\n\|-[^\n]*',m.group(3))[1:]]
        for a,b in zip(rows,rows[1:]):
            if not a or not files(a[0]) or not b or files(b[0]): continue
            for fc,nc in zip(a,b):
                n=clean(nc).replace('*','').strip()
                if not n or 'Card' in n or n in seen_k: continue
                seen_k.add(n);sec=' › '.join(secs[k] for k in sorted(secs));yr=re.search(r'(20\d\d)',sec)
                ch,_,kart=n.partition(' / ')
                items.append(dict(id=hashlib.sha1(('mk|'+n).encode()).hexdigest()[:10],theme='mario',tier='basico',brand='hw',series='Mario Kart (sueltos)',page=page,year=yr.group(1) if yr else '',col='',toy='',name=n,casting_page=None,color='',wheels='',extra=ch,notes='Primera salida: '+sec,img=(files(fc) or [None])[0],card_img=None,revid=d[page]['revid']))
if 'Mario Kart Single Packs' in d: mario_kart('Mario Kart Single Packs')
merge_lines()
json.dump(items,open(out,'w'),ensure_ascii=False,indent=0)
print(len(items),sorted(collections.Counter(i['theme'] for i in items).items(),key=lambda x:-x[1]))
print({k:v for k,v in stats.items()})
