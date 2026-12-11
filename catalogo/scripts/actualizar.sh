#!/bin/bash
# Regenera el catálogo por temáticas desde Hot Wheels Wiki y Matchbox Wiki.
# Uso: bash actualizar.sh   (escribe ../catalogo_tematicas.json y ../prototipo/catalogo.json)
# Los ids son estables: no cambiar la clave de id en build2.py / build_mb.py.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd); OUT=$(cd "$S/.." && pwd)
rm -rf /tmp/cat /tmp/wiki /tmp/mb; mkdir -p /tmp/cat /tmp/wiki/raw /tmp/mb
cp "$S"/*.py /tmp/cat/
cd /tmp/wiki
cat "$S/pages.txt" "$S/mini.txt" > a.txt
python3 /tmp/cat/fetch.py a.txt raw/all.json
for f in p2 p3 p4 tf tsh tt; do python3 /tmp/cat/fetch.py "$S/$f.txt" raw/$f.json; done
python3 /tmp/cat/build2.py raw/all.json raw/p2.json raw/p3.json raw/p4.json raw/tf.json raw/tsh.json raw/tt.json -o items2.json
python3 /tmp/cat/fetch_mb.py "$S/jp.txt" /tmp/mb/jp.json
python3 /tmp/cat/build_mb.py /tmp/mb/jp.json /tmp/mb/mb_items.json
fix() { # $1 items $2 imgs $3 host
  python3 /tmp/cat/fallback_imgs.py "$1" "$3"; python3 /tmp/cat/imgs.py "$1" "$2" "$3"
  python3 - "$1" "$2" <<'P'
import json,sys
a=json.load(open(sys.argv[1]));m=json.load(open(sys.argv[2]))
for i in a:
    if i['img'] and not (m.get(i['img']) or {}).get('thumb'): i['img']=None
json.dump(a,open(sys.argv[1],'w'),ensure_ascii=False,indent=0)
P
  python3 /tmp/cat/fallback_imgs.py "$1" "$3"; python3 /tmp/cat/imgs.py "$1" "$2" "$3"
}
fix items2.json imgs_all.json hotwheels.fandom.com
fix /tmp/mb/mb_items.json /tmp/mb/mb_imgs.json matchbox.fandom.com
python3 -c "import json;a=json.load(open('items2.json'))+json.load(open('/tmp/mb/mb_items.json'));json.dump(a,open('items_all.json','w'),ensure_ascii=False)"
cp "$OUT/prototipo/catalogo.json" /tmp/wiki/anterior.json
python3 /tmp/cat/export.py items_all.json imgs_all.json "$OUT" "$OUT/prototipo/catalogo.json" /tmp/mb/mb_imgs.json
python3 - "$OUT" <<'P'
import json,sys
o=sys.argv[1];old=json.load(open('/tmp/wiki/anterior.json'))['items'];new=json.load(open(o+'/catalogo_tematicas.json'))['items']
oi={i['id'] for i in old};ni={i['id'] for i in new}
of={i['id'] for i in old if i['f']};nf={i['id'] for i in new if i.get('img_thumb')}
print(f"RESUMEN: {len(new)} piezas (antes {len(old)}); nuevas {len(ni-oi)}; desaparecidas {len(oi-ni)}; con foto {len(nf)}; fotos nuevas {len(nf-of)}")
P
