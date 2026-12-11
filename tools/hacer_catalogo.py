"""Genera app/catalogo.json (versión ligera para buscar por código) desde catalogo/catalogo_tematicas.json.
Uso: python3 -I hacer_catalogo.py <catalogo_tematicas.json> <salida.json>"""
import json, re, sys
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding='utf-8'))
rows = []
for c in d['items']:
    m = re.search(r'Base [Cc]ode\(s\):\s*([A-Z0-9 ,/]*)', c.get('notes') or '')
    bases = [b for b in re.split(r'[ ,/]+', m.group(1)) if re.fullmatch(r'[A-Z]\d{2}[A-Z]?', b)] if m else []
    rows.append({'i': c['id'], 't': c['theme'], 'br': c.get('brand') or 'hw', 'r': c['tier'], 's': c['series'], 'y': c.get('year') or '',
                 'c': c.get('col') or '', 'k': (c.get('toy') or '').strip().upper(), 'n': c['name'],
                 'cp': c.get('casting_page') or '', 'co': c.get('color') or '', 'w': c.get('wheels') or '',
                 'x': c.get('extra') or '', 'b': bases, 'u': c.get('wiki_page') or c.get('casting_url') or '', 'ip': c.get('img_page') or '', 'th': c.get('img_thumb') or '', 'ct': c.get('card_img_thumb') or '', 'cip': c.get('card_img_page') or '', 'ik': c.get('img_kind') or '', 'al': c.get('also') or []})
meta = {'fuente': d['meta']['fuente'], 'licencia_textos': d['meta']['licencia_textos'], 'fecha': d['meta']['fecha'], 'n': len(rows)}
json.dump({'meta': meta, 'items': rows}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(rows), 'autos;', sum(1 for r in rows if r['b']), 'con código de base')
