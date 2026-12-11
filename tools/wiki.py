import json,urllib.request,urllib.parse,time
UA={'User-Agent':'yb-garage-catalog/1.0 (personal hobby catalog)'}
def api(params,host='hotwheels.fandom.com'):
    u=f'https://{host}/api.php?'+urllib.parse.urlencode(dict(params,format='json'))
    for i in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
        except Exception as e:
            if i==3: raise
            time.sleep(5*(i+1))
