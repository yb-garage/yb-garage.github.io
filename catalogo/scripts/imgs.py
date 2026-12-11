import json,sys,urllib.request,urllib.parse
it=json.load(open(sys.argv[1]))
fs=sorted({f for i in it for f in (i['img'],i['card_img']) if f})
out={}
def fetch(batch):
    q=dict(action='query',prop='imageinfo',iiprop='url',iiurlwidth='320',titles='|'.join('File:'+f for f in batch),format='json',formatversion='2')
    return json.load(urllib.request.urlopen(urllib.request.Request('https://'+(sys.argv[3] if len(sys.argv)>3 else 'hotwheels.fandom.com')+'/api.php?'+urllib.parse.urlencode(q),headers={'User-Agent':'hobby-catalog-test/0.1'})))
for k in range(0,len(fs),50):
  for sub in ([fs[k:k+50]]):
    try: d=fetch(sub)
    except Exception:
        d={'query':{'pages':[],'normalized':[]}}
        for one in sub:
            try:
                x=fetch([one]);d['query']['pages']+=x['query']['pages'];d['query']['normalized']+=x['query'].get('normalized',[])
            except Exception: pass
    norm={n['to']:n['from'] for n in d['query'].get('normalized',[])}
    for p in d['query']['pages']:
        if p.get('imageinfo'):
            ii=p['imageinfo'][0]; out[norm.get(p['title'],p['title'])[5:]]=dict(thumb=ii.get('thumburl'),page=ii['descriptionurl'])
json.dump(out,open(sys.argv[2],'w'),indent=0)
print(len(fs),'archivos',len(out),'con url')
