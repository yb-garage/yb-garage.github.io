"""Baja las páginas «List of YYYY Hot Wheels» desde 2015 hasta el año que viene. Uso: fetch_lists.py <carpeta>"""
import json,sys,os,datetime
sys.path.insert(0,os.path.dirname(__file__));from wiki import api
out=sys.argv[1];os.makedirs(out,exist_ok=True)
for y in range(2015,datetime.date.today().year+2):
    d=api({'action':'parse','page':f'List of {y} Hot Wheels','prop':'wikitext|revid'})
    if 'error' in d: print(y,'sin página');continue
    json.dump(d,open(f'{out}/{y}.json','w'));print(y,len(d['parse']['wikitext']['*']))
