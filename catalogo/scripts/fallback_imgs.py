"""Para filas sin foto: usa la imagen principal de la página del casting (otro color, se marca img_kind=casting). Uso: fallback_imgs.py items.json host"""
import json,sys,urllib.request,urllib.parse,re
it=json.load(open(sys.argv[1]));host=sys.argv[2] if len(sys.argv)>2 else 'hotwheels.fandom.com'
need=sorted({i['casting_page'] for i in it if not i.get('img') and i.get('casting_page')})
pi={}
for k in range(0,len(need),50):
    q=dict(action='query',prop='pageimages',piprop='name',titles='|'.join(need[k:k+50]),format='json',formatversion='2',redirects='1')
    d=json.load(urllib.request.urlopen(urllib.request.Request(f'https://{host}/api.php?'+urllib.parse.urlencode(q),headers={'User-Agent':'hobby-catalog-test/0.1'})))
    m={x['from']:x['to'] for x in d['query'].get('redirects',[])+d['query'].get('normalized',[])}
    inv={}
    for a,b in m.items(): inv.setdefault(b,[]).append(a)
    for p in d['query']['pages']:
        if p.get('pageimage') and not re.search(r'Not.?Available',p['pageimage'],re.I):
            for t in [p['title']]+inv.get(p['title'],[])+[a for b in inv.get(p['title'],[]) for a in inv.get(b,[])]: pi[t]=p['pageimage']
n=0
for i in it:
    if not i.get('img') and pi.get(i.get('casting_page')):
        i['img']=pi[i['casting_page']];i['img_kind']='casting';n+=1
json.dump(it,open(sys.argv[1],'w'),ensure_ascii=False,indent=0)
print('casting pages',len(need),'con imagen',len(pi),'filas rellenadas',n,'sin foto aún',sum(1 for i in it if not i.get('img')))
