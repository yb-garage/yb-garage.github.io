"""Genera matchbox.json (línea básica Matchbox por año, Matchbox Wiki «List of YYYY Matchbox»).
Uso: python3 -I hacer_mainline_mb.py rows_mb.json thumbs_mb.json matchbox.json"""
import json,sys,hashlib,urllib.parse
rows=json.load(open(sys.argv[1]));th=json.load(open(sys.argv[2]))
W='https://matchbox.fandom.com/wiki/'
out=[];seen=set()
for r in rows:
    key=f"{r['y']}|{r['man']}|{r['no']}|{r['name']}"
    i='mbml-'+hashlib.sha1(key.encode()).hexdigest()[:10]
    if i in seen:continue
    seen.add(i);t=th.get(r['file']) if r['file'] else None
    out.append({'i':i,'t':'mbml-'+r['y'],'br':'mb','r':'basico','s':f"Matchbox básico ({r['y']})",'y':r['y'],
     'c':r['man'],'k':' / '.join(r['cards']),'n':r['name'],'cp':r['page'] or r['name'],'co':'','w':'',
     'x':' · '.join(x for x in [r['no'].replace('MB','#'),r['sub'],r['extra']] if x),'b':[],
     'u':W+urllib.parse.quote((r['page'] or '').replace(' ','_')) if r['page'] else '','ip':(t or {}).get('pg') or '','th':(t or {}).get('th') or '','ct':'','cip':''})
json.dump({'meta':{'fuente':'Matchbox Wiki (List of YYYY Matchbox)','licencia_textos':'CC BY-SA 3.0','n':len(out)},'items':out},open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
print(len(out),'Matchbox básicos')
