import sys,json,re,hashlib
sys.path.insert(0,'/tmp/cat');from parse import *
d=json.load(open(sys.argv[1]))
BAT=r'batman|batmobile|joker|gotham|dark knight|batcycle|batwing|catwoman|penguin|riddler|robin\b|alfred'
MAR=r'marvel|avengers|iron man|spider|captain america|thor|hulk|black panther|guardians|thanos|venom|deadpool|x-men|wakanda|loki|wolverine|ant-man|doctor strange|eternals|shang|groot|rocket'
P=[]  # (page, theme, tier, filter)
for y in [2018,2019,2021,2022,2023,2024,2025,2026,2027]: P.append((f'Batman Series ({y})','batman','basico',None))
for y in [2019,2020,2021,2023,2024,2025,2026]: P.append((f'Batman 5-Pack ({y})','batman','multipack',None))
P.append(('The Batman 5-Pack','batman','multipack',None))
for y in range(2016,2028): P.append((f'Batman Mini Collection ({y})','batman','basico',None))
for t in ['Avengers Series (2018)','Avengers Series (2019)','Avengers: Age of Ultron Series (2015)','Marvel Character Cars']: P.append((t,'marvel','basico',None))
for y in [2025,2026,2027]: P.append((f'{y} Formula One Collection','f1','premium',None))
P+= [('Formula 1 (2025)','f1','basico',None),('Formula 1 (2027)','f1','basico',None),('Formula 1 Mini Collection (2026)','f1','basico',None),('Formula 1 Mini Collection (2027)','f1','basico',None)]
for y in [2020,2021,2022,2023]: P.append((f'{y} Replica Entertainment','*','premium',None))
for y in range(2020,2027): P.append((f'{y} Pop Culture','*','premium',None))
def g(r,*ks):
    for k in ks:
        for h in r:
            if h.lower().startswith(k.lower()): return r[h]
    return ''
items=[];seen=set()
for page,theme,tier,_ in P:
    if page not in d: print('missing',page);continue
    w=d[page]['text']
    ym=re.search(r'(20\d\d)',page); pyear=ym.group(1) if ym else None
    for sec,hdr,rows in tables(w):
        casting_pg=page.startswith('Formula 1 (')
        if not casting_pg and not any(re.match(r'(Casting|Name)',h) for h in hdr): continue
        if 'Toy #' in hdr and 'Name' in hdr and 'Photo' in hdr and len(hdr)==3: continue
        for r in rows:
            name_raw=g(r,'Casting') if not casting_pg else '[['+page+']] — '+clean(g(r,'Team Represented'))
            name=clean(name_raw)
            if not name: continue
            th=clean(g(r,'Theme','Featured','Character','Team Represented'))
            blob=' '.join([name,th,clean(g(r,'Notes')),clean(g(r,'Tampo')),sec])
            t=theme
            if theme=='*':
                if re.search(BAT,th+' '+name,re.I): t='batman'
                elif re.search(MAR,th+' '+name,re.I): t='marvel'
                else: continue
            year=clean(g(r,'Year')) or (re.search(r'(20\d\d)',sec).group(1) if re.search(r'(20\d\d)',sec) else pyear)
            if page.startswith('Formula 1 (') and year and int(year[:4])<2024: continue
            loose=files(g(r,'Photo Loose','Photo 1','Photo - Car','Photo'))
            card=files(g(r,'Photo Carded','Photo 2','Photo - Card','Photo Boxed','Photo Set'))
            allf=files(' '.join(r.values()))
            img=(loose or allf or [None])[0]; cimg=(card or [None])[0]
            if cimg==img: cimg=None
            toy=clean(g(r,'Toy #'))
            key=(page,sec,toy,name,clean(g(r,'Body Color','Color')))
            k2=(t,toy,name) if toy and '/' not in toy else None
            if key in seen or (k2 and k2 in seen): continue
            if k2: seen.add(k2)
            seen.add(key)
            series=page+(' — '+sec if sec and sec not in ('Vehicles','Cars','Versions') else '')
            if page.startswith('Formula 1 ('):
                series=clean(g(r,'Series')).split(' / ')[0]; series=series if re.search(r'\(20',series) else series+f' ({year})'
                tier='multipack' if 'Pack' in series else 'basico'; name=clean(g(r,'Team Represented'))
            tr=tier
            if tier=='basico' and re.search(r'(?<!Single )Packs?\b|Set\b',sec): tr='multipack'
            if re.search(r'Exclusive',sec): tr='exclusiva'
            items.append(dict(id=hashlib.sha1('|'.join(map(str,key)).encode()).hexdigest()[:10],theme=t,tier=tr,
              series=series,page=page,year=(year or '')[:4],col=clean(g(r,'Col #','Series #','Col.')),toy=toy,
              name=name,casting_page=link(name_raw),color=clean(g(r,'Body Color','Color')),wheels=clean(g(r,'Wheel Type')),
              extra=th or clean(g(r,'Driver')),notes=clean(g(r,'Notes'))[:160],img=img,card_img=cimg,revid=d[page]['revid']))
json.dump(items,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
import collections
print(len(items),collections.Counter((i['theme'],i['tier']) for i in items))
print(collections.Counter(i['page'] for i in items))
print('sin foto',sum(1 for i in items if not i['img']),'sin toy',sum(1 for i in items if not i['toy']))
