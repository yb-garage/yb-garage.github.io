"""Miniaturas (320 px) de las fotos del mainline. Uso: thumbs_ml.py rows.json thumbs.json [host]"""
import json,sys,os
sys.path.insert(0,os.path.dirname(__file__));from wiki import api
rows=json.load(open(sys.argv[1]));files=sorted({r['file'] for r in rows if r['file']});out={}
for i in range(0,len(files),50):
    chunk=files[i:i+50]
    d=api({'action':'query','titles':'|'.join('File:'+f for f in chunk),'prop':'imageinfo','iiprop':'url','iiurlwidth':'320'},host=sys.argv[3] if len(sys.argv)>3 else 'hotwheels.fandom.com')
    norm={n['to']:n['from'] for n in d['query'].get('normalized',[])}
    for p in d['query']['pages'].values():
        t=p['title'];src=norm.get(t,t)[5:];ii=p.get('imageinfo')
        out[src]={'th':ii[0].get('thumburl') or ii[0].get('url'),'pg':ii[0].get('descriptionurl')} if ii else None
json.dump(out,open(sys.argv[2],'w'));print(len(out),'fotos;',sum(1 for v in out.values() if v),'con miniatura')
