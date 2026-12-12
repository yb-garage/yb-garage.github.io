"""Lee las páginas «List of YYYY Matchbox» y saca la línea básica (1-100 / 1-125). Uso: parse_ml_mb.py <carpeta> rows_mb.json"""
import json,re,sys,glob,os
def clean(x):
    x=re.sub(r'<br\s*/?>',' ',x);x=re.sub(r'<[^>]+>','',x);x=re.sub(r"'''?",'',x);return re.sub(r'\s+',' ',x).strip()
def strip_attr(c):
    m=re.match(r'\s*(?:bgcolor|style|align|rowspan|colspan)[^|\[]*\|(.*)$',c,re.S)
    return m.group(1) if m else c
rows=[]
for f in sorted(glob.glob(sys.argv[1]+'/*.json')):
    y=os.path.basename(f)[:4];w=json.load(open(f))['parse']['wikitext']['*']
    for tm in re.finditer(r'\{\|(.*?)\n\|\}',w,re.S):
        t=tm.group(1);hdr=[clean(h.split('|')[-1]) for h in re.findall(r'^!(.*)$',t,re.M)]
        if 'Man #' not in hdr or 'Model Name' not in hdr:continue
        for r in re.split(r'\n\|-',t)[1:]:
            cells=[strip_attr(c[1:]) for c in re.split(r'\n(?=\|)',r.strip('\n')) if c.startswith('|') and not c.startswith('|}')]
            if len(cells)!=len(hdr):continue
            c=dict(zip(hdr,cells))
            man=clean(c.get('Man #','')).replace(' ','')
            if not re.fullmatch(r'MB\d{2,4}',man):continue
            cards=re.findall(r'\b[A-Z]{3}\d{2}\b',c.get('Card #',''))
            name=c.get('Model Name','');link=re.search(r'\[\[([^|\]]+)(?:\|([^\]]+))?\]\]',name)
            label=clean((link.group(2) or link.group(1)) if link else name)
            extra=clean(re.sub(r'\[\[.*?\]\]','',name)).strip('() ')
            ph=re.search(r'\[\[(?:File|Image):([^|\]]+)',c.get('Photo',''));fn=ph.group(1).strip() if ph else None
            if fn and 'Not Available' in fn:fn=None
            rows.append(dict(y=y,no=clean(c.get('Model #','')),man=man,cards=cards,page=link.group(1).strip() if link else None,name=label,extra=extra,sub=clean(c.get('Sub-series','')).replace('N/A',''),file=fn))
json.dump(rows,open(sys.argv[2],'w'),ensure_ascii=False)
import collections;print(len(rows),'Matchbox básicos',dict(collections.Counter(r['y'] for r in rows)));print(sum(1 for r in rows if r['file']),'con foto')
