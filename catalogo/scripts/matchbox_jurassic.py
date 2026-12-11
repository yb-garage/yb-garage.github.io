"""Convierte la guía matchbox-jurassic/catalogo-matchbox-jurassic.md en fichas de catálogo (una por molde)."""
import re,json,sys,hashlib
md=open(sys.argv[1]).read()
sec2=md.split('## 2.')[1].split('### Packs')[0]
items=[];sub=''
start={'Vehículos de la película':'2018','Nuevos de *Dominion*':'2022','Nuevos de *Rebirth*':'2025'}
for line in sec2.split('\n'):
    if line.startswith('### '):
        sub=line[4:].strip();continue
    if not line.startswith('|') or line.startswith('|---') or line.startswith('| Molde'): continue
    c=[x.strip() for x in line.strip('|').split('|')]
    molde=re.sub(r'\*\*','',c[0]);mb=re.findall(r'MB\d+',molde)
    name=re.sub(r'\s*\([^)]*MB[^)]*\)\s*','',molde).strip()
    if len(c)==4: rasgo,years,notes=c[1],c[2],c[3]
    elif len(c)==3: rasgo,years,notes='',c[1],c[2]
    else: rasgo,years,notes='','2025',c[1]
    yrs=re.findall(r'(?:19|20)\d\d',years+' '+notes)
    yr0=next((v for k,v in start.items() if sub.startswith(k[:12])),'2018')
    label='Matchbox · '+re.sub(r'\*','',re.sub(r'\s*\(.*?\)','',sub)).strip()
    items.append(dict(id='mbjp-'+hashlib.sha1(name.encode()).hexdigest()[:8],theme='jurassic',tier='matchbox',brand='mb',series=label,page='',year=yr0,col='',toy=' / '.join(mb),
      name=name,casting_page=None,color='',wheels='',extra=(rasgo+(' · ' if rasgo else '')+'años: '+years).strip(),notes=re.sub(r'\*\*','',notes)[:220],img=None,card_img=None,revid=None))
json.dump(items,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
print(len(items));[print(i['series'],'|',i['name'],'|',i['toy'],'|',i['extra'][:50]) for i in items]
