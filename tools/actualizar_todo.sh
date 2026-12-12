#!/bin/bash
# Actualización semanal: catálogo por temáticas + mainline por año -> garage64/*.json
# Frenos: si algo falla, si desaparecen piezas o si el total baja más de un 2 %, NO publica (sale con error).
set -euo pipefail
R=$(cd "$(dirname "$0")/.." && pwd); cd "$R"
T=$(mktemp -d)
bash catalogo/scripts/actualizar.sh | tee "$T/cat.log"
RES=$(grep '^RESUMEN:' "$T/cat.log" | tail -1)
echo "$RES" > "$T/resumen.txt"
python3 - "$RES" <<'P'
import re,sys
m=re.search(r'RESUMEN: (\d+) piezas \(antes (\d+)\); nuevas (\d+); desaparecidas (\d+)',sys.argv[1])
if not m: sys.exit('No encontré la línea RESUMEN del catálogo')
n,antes,nuevas,desap=map(int,m.groups())
if desap>0: sys.exit(f'Desaparecieron {desap} piezas del catálogo: no publico')
if n<antes*0.98: sys.exit(f'El catálogo bajó de {antes} a {n} piezas (más de 2 %): no publico')
P
python3 tools/hacer_catalogo.py catalogo/catalogo_tematicas.json garage64/catalogo.json
python3 tools/fetch_lists.py "$T/raw"
python3 tools/parse_ml.py "$T/raw" "$T/rows.json"
python3 tools/thumbs_ml.py "$T/rows.json" "$T/thumbs.json"
python3 tools/hacer_mainline.py "$T/rows.json" "$T/thumbs.json" "$T/mainline.json"
python3 - "$T/mainline.json" garage64/mainline.json <<'P'
import json,sys
new=json.load(open(sys.argv[1]))['items'];old=json.load(open(sys.argv[2]))['items']
oi={x['i'] for x in old};ni={x['i'] for x in new}
print(f'MAINLINE: {len(new)} autos (antes {len(old)}); nuevos {len(ni-oi)}; desaparecidos {len(oi-ni)}')
if len(new)<len(old)*0.98: sys.exit('El mainline bajó más de un 2 %: no publico')
P
cp "$T/mainline.json" garage64/mainline.json
# Matchbox básico por año (Matchbox Wiki «List of YYYY Matchbox»)
python3 tools/fetch_lists_mb.py "$T/rawmb"
python3 tools/parse_ml_mb.py "$T/rawmb" "$T/rows_mb.json"
python3 tools/thumbs_ml.py "$T/rows_mb.json" "$T/thumbs_mb.json" matchbox.fandom.com
python3 tools/hacer_mainline_mb.py "$T/rows_mb.json" "$T/thumbs_mb.json" "$T/matchbox.json"
python3 - "$T/matchbox.json" garage64/matchbox.json <<'P'
import json,sys,os
new=json.load(open(sys.argv[1]))['items'];old=json.load(open(sys.argv[2]))['items'] if os.path.exists(sys.argv[2]) else []
print(f'MATCHBOX: {len(new)} autos (antes {len(old)})')
if len(new)<len(old)*0.98: sys.exit('El Matchbox básico bajó más de un 2 %: no publico')
P
cp "$T/matchbox.json" garage64/matchbox.json
