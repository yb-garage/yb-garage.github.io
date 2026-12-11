import json,sys,urllib.request,urllib.parse
titles=[l.strip() for l in open(sys.argv[1]) if l.strip()]
out={}
for i in range(0,len(titles),40):
    q=dict(action='query',prop='revisions',rvprop='content|ids|timestamp',rvslots='main',titles='|'.join(titles[i:i+40]),format='json',formatversion='2',redirects='1')
    u='https://hotwheels.fandom.com/api.php?'+urllib.parse.urlencode(q)
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'hobby-catalog-test/0.1'})))
    for p in d['query']['pages']:
        if 'revisions' not in p: print('MISSING',p['title']);continue
        r=p['revisions'][0];out[p['title']]=dict(revid=r['revid'],ts=r['timestamp'],text=r['slots']['main']['content'])
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False)
print(len(out))
