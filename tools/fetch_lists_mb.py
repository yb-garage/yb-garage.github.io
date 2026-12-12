"""Baja las páginas «List of YYYY Matchbox» (Matchbox Wiki) desde 2015 hasta el año que viene. Uso: fetch_lists_mb.py <carpeta>"""
import json,sys,os,datetime
sys.path.insert(0,os.path.dirname(__file__));from wiki import api
out=sys.argv[1];os.makedirs(out,exist_ok=True)
for y in range(2015,datetime.date.today().year+2):
    d=api({'action':'parse','page':f'List of {y} Matchbox','prop':'wikitext|revid'},host='matchbox.fandom.com')
    if 'error' in d: print(y,'sin página');continue
    json.dump(d,open(f'{out}/{y}.json','w'));print(y,len(d['parse']['wikitext']['*']))
