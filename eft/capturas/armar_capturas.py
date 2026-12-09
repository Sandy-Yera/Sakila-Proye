"""Corta las salidas reales guardadas en eft/*/salidas y arma capturas.json
para render.js. Uso: python3 eft/capturas/armar_capturas.py <estado.out>
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
ORA = (RAIZ / "eft/oracle/salidas/EFT_SCRIPT_salida.txt").read_text(encoding="utf-8").splitlines()
MON = (RAIZ / "eft/mongo/salidas/EFT_SCRIPT_TXT_salida.txt").read_text(encoding="utf-8").splitlines()
IMP = (RAIZ / "eft/mongo/salidas/IMPORTACION_salida.txt").read_text(encoding="utf-8").rstrip()


def pasos(desde, hasta):
    """Pasos del flujo de mesón: desde la línea ==== que precede a `desde`
    hasta antes de la línea ==== que precede a `hasta` (o hasta 'Fin del flujo')."""
    i = next(n for n, l in enumerate(MON) if l.startswith(desde)) - 1
    j = next(n for n in range(i + 2, len(MON)) if MON[n].startswith(hasta))
    j = j - 1 if MON[j - 1].startswith("====") else j + 1
    return "\n".join(MON[i:j]).strip()


def entre(lineas, desde, hasta, incluir_hasta=False):
    """Líneas desde la primera que empieza con `desde` hasta la primera que
    empieza con `hasta` (excluida salvo incluir_hasta)."""
    i = next(n for n, l in enumerate(lineas) if l.strip().startswith(desde))
    j = next(n for n in range(i + 1, len(lineas)) if lineas[n].strip().startswith(hasta))
    return "\n".join(lineas[i:j + (1 if incluir_hasta else 0)]).rstrip()


TIT_ORA = "Oracle 21c XE · sqlplus · SAKILA_BDY1103 · salida de 003D-SAKILA-EFT-G01-SCRIPT.sql"
TIT_MON = "MongoDB 9.0.8 · mongosh 2.14.1 · base sakila"

capturas = [
    {"archivo": "ORA_P1_BLOQUE1_PAGOS.png", "titulo": TIT_ORA + " · bloque 1",
     "texto": entre(ORA, "===== DIAGNÓSTICO", "PL/SQL procedure", True)},
    {"archivo": "ORA_P1_BLOQUE2_RESPONSABILIDAD.png", "titulo": TIT_ORA + " · bloque 2",
     "texto": entre(ORA, "===== RESPONSABILIDAD", "PL/SQL procedure", True)},
    {"archivo": "ORA_P1_BLOQUE3_COPIAS_FUERA.png", "titulo": TIT_ORA + " · bloque 3",
     "texto": entre(ORA, "COPIAS FUERA DE TIENDA Y RIESGO", "PL/SQL procedure", True)},
    {"archivo": "ORA_ESTADO_OBJETOS.png",
     "titulo": "Oracle 21c XE · sqlplus · estado de los objetos y USER_ERRORS tras el script consolidado",
     "texto": Path(sys.argv[1]).read_text(encoding="utf-8").strip()},
    {"archivo": "ORA_VERIFICACION_H1_H10.png", "titulo": TIT_ORA + " · cifras H1 a H10",
     "texto": entre(ORA, "ORDEN HALLAZ", "33 rows selected", True)},
    {"archivo": "MONGO_N1_IMPORTACION.png", "titulo": "Terminal · creación de la base sakila con mongoimport",
     "texto": IMP},
    {"archivo": "MONGO_N2_MODELO_FINAL.png", "titulo": TIT_MON + " · estado final tras el script",
     "texto": "$ mongosh \"mongodb://localhost:27017\" --file 003D-SAKILA-EFT-G01-SCRIPT.txt\n...\n"
              + entre(MON, "PARTE 4. Destino de location", "Fin de la parte 4", True)},
    {"archivo": "MONGO_O_FLUJO_1_BUSCAR_Y_VALIDAR.png", "titulo": TIT_MON + " · flujo de mesón, pasos 0 a 2",
     "texto": pasos("PASO 0. READ", "PASO 3. READ")},
    {"archivo": "MONGO_O_FLUJO_2_RECOMENDAR.png", "titulo": TIT_MON + " · flujo de mesón, pasos 3 y 4",
     "texto": pasos("PASO 3. READ", "PASO 5. CREATE")},
    {"archivo": "MONGO_O_FLUJO_3_CREAR_ACTUALIZAR.png", "titulo": TIT_MON + " · flujo de mesón, pasos 5 y 6",
     "texto": pasos("PASO 5. CREATE", "PASO 7. DELETE")},
    {"archivo": "MONGO_O_FLUJO_4_BORRAR_Y_VERIFICAR.png", "titulo": TIT_MON + " · flujo de mesón, pasos 7 y 8",
     "texto": pasos("PASO 7. DELETE", "Fin del flujo")},
]

salida = RAIZ / "eft/capturas/capturas.json"
salida.write_text(json.dumps(capturas, ensure_ascii=False, indent=1), encoding="utf-8")
for c in capturas:
    print(c["archivo"], len(c["texto"].splitlines()), "líneas")
