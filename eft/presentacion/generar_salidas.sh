#!/bin/bash
# Arma salidas_mongo.js con la regla de FLUJO_MESON.js y guarda su salida real.
cd "$(dirname "$0")"
F=../mongo/FLUJO_MESON.js
DEF=$(sed -n '/^const corte = /,/^]).toArray()\[0\].fechaCorte;/p' $F; sed -n '/^const puedeArrendar = /,/^]).toArray()\[0\];/p' $F)
python3 -c "import sys; s=open('salidas_mongo.js').read(); open('/tmp/salidas_mongo_tmp.js','w').write(s.replace('// @@DEFINICIONES@@', sys.argv[1]))" "$DEF"
mongosh --quiet --file /tmp/salidas_mongo_tmp.js > salidas/mongo_ppt.out 2>&1
rm -f /tmp/salidas_mongo_tmp.js
