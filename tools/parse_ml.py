import json,re,sys,glob,os
def clean(x):
    x=re.sub(r'<[^>]+>','',x);x=re.sub(r"'''?",'',x);return re.sub(r'\s+',' ',x).strip()
def strip_attr(c):
    # quita "bgcolor=... |" al inicio de la celda
    m=re.match(r'\s*(?:bgcolor|style|align|rowspan|colspan)[^|\[]*\|(.*)$',c,re.S)
    return m.group(1) if m else c
rows=[]
for f in sorted(glob.glob(sys.argv[1]+'/*.json')):
    y=os.path.basename(f)[:4];d=json.load(open(f));w=d['parse']['wikitext']['*'];rev=d['parse'].get('revid')
    for tm in re.finditer(r'\{\|(.*?)\n\|\}',w,re.S):
        t=tm.group(1);hd=re.findall(r'^==+([^=\n]+)==+\s*$',w[:tm.start()],re.M);hd=hd[-1] if hd else ''
        sec='sth' if re.search(r'Super Treasure Hunt',hd,re.I) else 'th' if re.search(r'Treasure Hunt',hd,re.I) else ''
        hdr=[clean(h.split('|')[-1]) for h in re.findall(r'^!(.*)$',t,re.M)]
        if 'Toy #' not in hdr:continue
        for r in re.split(r'\n\|-',t)[1:]:
            cells=[strip_attr(c[1:]) for c in r.strip('\n').split('\n') if c.startswith('|') and not c.startswith('|}')]
            if len(cells)!=len(hdr):continue
            c=dict(zip(hdr,cells))
            toy=clean(c.get('Toy #',''));name=c.get('Model Name','')
            if not re.fullmatch(r'[A-Z0-9]{5}',toy):continue
            link=re.search(r'\[\[([^|\]]+)(?:\|([^\]]+))?\]\]',name)
            label=clean((link.group(2) or link.group(1)) if link else name)
            extra=clean(re.sub(r'\[\[.*?\]\]','',name))
            s=c.get('Series','');sl=re.search(r'\[\[([^|\]]+)\|([^\]]+)\]\]',s)
            series=clean(sl.group(2)) if sl else clean(re.sub(r'\[\[|\]\]','',s.split('<br')[0]))
            hunt='sth' if re.search(r'Super Treasure Hunt|\{\{STH\|',s,re.I) else 'th' if re.search(r'Treasure Hunt|\{\{TH\|',s,re.I) else sec
            ph=re.search(r'\[\[(?:File|Image):([^|\]]+)',c.get('Photo',''))
            fn=ph.group(1).strip() if ph else None
            if fn and 'Not Available' in fn:fn=None
            rows.append(dict(y=y,toy=toy,col=clean(c.get('Col.#','')),page=link.group(1).strip() if link else None,name=label,extra=extra,series=series,sn=clean(c.get('Series #','')),file=fn,rev=rev,h=hunt))
json.dump(rows,open(sys.argv[2],'w'),ensure_ascii=False)
import collections;print(len(rows),collections.Counter(r['y'] for r in rows));print(sum(1 for r in rows if r['file']),'con foto');print(rows[5],rows[-3])
