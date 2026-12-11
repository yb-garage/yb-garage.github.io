"""Genera mainline.json (líneas básicas por año, Hot Wheels Wiki «List of YYYY Hot Wheels»).
Uso: python3 -I hacer_mainline.py ml_rows.json thumbs.json mainline.json"""
import json,sys,hashlib,urllib.parse
rows=json.load(open(sys.argv[1]));th=json.load(open(sys.argv[2]))
W='https://hotwheels.fandom.com/wiki/'
out=[]
for r in rows:
    key=f"{r['y']}|{r['toy']}|{r['name']}|{r['extra']}"
    t=th.get(r['file']) if r['file'] else None
    out.append({'i':'ml-'+hashlib.sha1(key.encode()).hexdigest()[:10],'t':'ml-'+r['y'],'br':'hw','r':'basico',
     's':f"{r['series']} ({r['y']})" if r['series'] else f"Mainline {r['y']}",'y':r['y'],
     'c':r['col'],'k':r['toy'],
     'n':r['name'],'cp':r['page'] or '','co':'','w':'','x':r['extra'],'b':[],
     'u':W+urllib.parse.quote((r['page'] or '').replace(' ','_')) if r['page'] else '','ip':(t or {}).get('pg') or '','th':(t or {}).get('th') or '','ct':'','cip':''})
    if r.get('h'):out[-1]['h']=r['h']
json.dump({'meta':{'fuente':'Hot Wheels Wiki (List of YYYY Hot Wheels)','licencia_textos':'CC BY-SA 3.0','n':len(out)},'items':out},open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
print(len(out),'autos mainline')
