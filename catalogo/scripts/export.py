import json,re,sys
it=json.load(open(sys.argv[1]));im=json.load(open(sys.argv[2]));imb=json.load(open(sys.argv[5])) if len(sys.argv)>5 else {}
IM=lambda i:imb if i.get('brand')=='mb' else im
WM='https://matchbox.fandom.com/wiki/'
owned_toys={'GRX23','CGD56','CGD59','HYW10'}
own=[i['id'] for i in it if i.get('brand')=='hw' and i['toy'] in owned_toys or (i['name']=='BWT Alpine F1 Team' and 'Formula One 5-Pack (2025)'==i['series'])]
W='https://hotwheels.fandom.com/wiki/'
def label(s):
    s=re.sub(r'^Batman Mini Collection \((\d+)\)',r'Línea básica: segmento Batman \1',s)
    s=re.sub(r'^Formula 1 Mini Collection \((\d+)\)',r'Línea básica: segmento F1 \1',s)
    s=re.sub(r'^Batman Series \((\d+)\)',r'Serie Batman \1',s)
    s=re.sub(r'^Marvel Character Cars — Single Packs › (\d+)',r'Character Cars \1',s)
    s=re.sub(r'^Marvel Character Cars — ','Character Cars: ',s)
    s=re.sub(r'^(\d+) Formula One Collection',r'F1 Collection \1',s)
    s=re.sub(r'^(\d+) Fast & Furious Premium Series',r'Rápidos y Furiosos Premium \1',s)
    s=re.sub(r'^Fast & Furious',r'Rápidos y Furiosos',s)
    s=re.sub(r'^Star Wars',r'Star Wars',s)
    s=re.sub(r'^Teenage Mutant Ninja Turtles',r'Tortugas Ninja',s)
    s=re.sub(r'^Ghostbusters',r'Cazafantasmas',s)
    s=re.sub(r' Character Cars',' · Character Cars',s)
    s=s.replace('5-Pack','5 autos').replace('Mix ','tanda ')
    return s
full=[]
for i in it:
    x=dict(i); x['wiki_page']=(WM if i.get('brand')=='mb' else W)+i['page'].replace(' ','_') if i['page'] else None; x['casting_url']=(WM if i.get('brand')=='mb' else W)+i['casting_page'].replace(' ','_') if i['casting_page'] else None
    for k in ('img','card_img'):
        f=i.get(k); x[k+'_page']=IM(i).get(f,{}).get('page') if f else None; x[k+'_thumb']=IM(i).get(f,{}).get('thumb') if f else None
    full.append(x)
meta=dict(fuente='Hot Wheels Wiki (hotwheels.fandom.com)',licencia_textos='CC BY-SA 3.0 (atribución: colaboradores de la Hot Wheels Wiki)',fecha='2026-12-11',nota_imagenes='Las imágenes NO se copian: *_thumb es la URL de la wiki, para mostrarla enlazada y con crédito; no tienen licencia de reutilización.',tus_piezas=own,revisiones={i['page']:i['revid'] for i in it})
json.dump(dict(meta=meta,items=full),open(sys.argv[3]+'/catalogo_tematicas.json','w'),ensure_ascii=False,indent=1)
slim=[{k:i[k] for k in ('id','theme','tier','brand','year','col','toy','name','color','wheels','extra','page','notes')}|{'fk':i.get('img_kind',''),'also':i.get('also',[])}|{'series':('Matchbox · ' if i.get('brand')=='mb' else '')+label(i['series']),'f':((IM(i).get(i['img'] or '') or {}).get('page') or '').split('/wiki/File:')[-1]} for i in it]
json.dump(dict(own=own,items=slim),open(sys.argv[4],'w'),ensure_ascii=False,separators=(',',':'))
print(len(own),len(slim))
