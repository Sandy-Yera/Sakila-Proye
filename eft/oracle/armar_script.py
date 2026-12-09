"""Arma el script Oracle consolidado del EFT a partir del script de la EP2
y de los bloques anónimos corregidos de la P1.

Uso: python3 eft/oracle/armar_script.py
Salida: entregables/EFT/003D-SAKILA-EFT-G01-SCRIPT.sql
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
EP2 = RAIZ / "entregables" / "003D-SAKILA-EP2-G01-SCRIPT.sql"
P1 = RAIZ / "eft" / "oracle" / "P1_BLOQUES_ANONIMOS.sql"
MODELO = RAIZ / "eft" / "oracle" / "P1_ANALISIS_MODELO.sql"
SALIDA = RAIZ / "entregables" / "EFT" / "003D-SAKILA-EFT-G01-SCRIPT.sql"

CABECERA = """/*
================================================================================
003D-SAKILA-EFT-G01 · Script Oracle PL/SQL consolidado
BDY1103 Taller de Base de Datos · Evaluación Final Transversal
Grupo G01: Gabriel Sandoval, Simón Inostroza y Catalina Lobos
================================================================================
Requisitos:
    Oracle Database 21c XE y el esquema SAKILA_BDY1103 instalado con los
    scripts 1 a 4 del ramo.
Cómo se ejecuta:
    Con la conexión SAKILA_BDY1103, completo y de una sola vez (F5). Parte
    borrando sus propios objetos, así que se puede correr varias veces.
    Toda demostración que modifica datos termina en ROLLBACK.

Índice (entre corchetes, el punto del informe donde se explica)
     1. Limpieza de objetos propios y estadísticas del esquema
     2. Tablas y secuencias nuevas ........................... [G, H, I]
     3. FN_FECHA_CORTE ........................................ [G]
     4. Bloques anónimos: RECORD, VARRAY, cursores y
        excepciones ........................................... [C, D, E]
     5. Análisis del modelo relacional (comentario) ........... [B, P]
     6. Especificaciones de los packages ...................... [H]
     7. Funciones y procedimientos ............................ [G]
     8. Bodies de los packages ................................ [H]
     9. Triggers .............................................. [I]
    10. Estado de los objetos: VALID y USER_ERRORS vacío ...... [K]
    11. Demostración de cada objeto ........................... [K]
    12. Consultas de evidencia de las cifras H1 a H10 ......... [K]
*/

SET SERVEROUTPUT ON SIZE UNLIMITED
SET DEFINE OFF
SET SQLBLANKLINES ON
SET LINESIZE 200
SET PAGESIZE 200

PROMPT 003D-SAKILA-EFT-G01, script Oracle consolidado del grupo G01
"""


def main():
    ep2 = EP2.read_text(encoding="utf-8").replace("\r\n", "\n")
    lineas = ep2.split("\n")

    # La cabecera de la EP2 son las 7 primeras líneas (SET ... y el PROMPT del título)
    assert lineas[6].startswith("PROMPT 003D-SAKILA-EP2-G01"), lineas[6]
    cuerpo = "\n".join(lineas[7:])

    cuerpo = cuerpo.replace(
        "PROMPT Borramos los objetos de la EP2 si ya existen",
        "PROMPT Borramos los objetos del proyecto si ya existen",
    )

    # La prueba P4.7 dejaba un error de compilación sin capturar en la salida.
    # La envolvemos en EXECUTE IMMEDIATE, como la prueba equivalente de
    # PKG_RESPONSABILIDAD_CLIENTE, para que el script termine limpio y el
    # PLS-00302 esperado se informe como resultado de la prueba.
    p47_antes = (
        "BEGIN\n"
        "  DBMS_OUTPUT.PUT_LINE(PKG_COBRANZA_INVENTARIO.FN_CLASIFICA_BANDA(171));\n"
        "END;\n"
        "/\n"
    )
    p47_despues = (
        "BEGIN\n"
        "  EXECUTE IMMEDIATE 'BEGIN DBMS_OUTPUT.PUT_LINE('\n"
        "                 || 'PKG_COBRANZA_INVENTARIO.FN_CLASIFICA_BANDA(171)); END;';\n"
        "EXCEPTION\n"
        "  WHEN OTHERS THEN\n"
        "    DBMS_OUTPUT.PUT_LINE('P4.7 Miembro privado desde fuera del package: ' || SQLERRM);\n"
        "END;\n"
        "/\n"
    )
    assert cuerpo.count(p47_antes) == 1
    cuerpo = cuerpo.replace(p47_antes, p47_despues)

    marca = "PROMPT Especificaciones de los packages"
    assert cuerpo.count(marca) == 1
    p1 = P1.read_text(encoding="utf-8").rstrip() + "\n"
    modelo = MODELO.read_text(encoding="utf-8").rstrip() + "\n"
    insercion = p1 + "\nPROMPT Análisis del modelo relacional (comentario)\n\n" + modelo + "\n"
    cuerpo = cuerpo.replace(marca, insercion + marca)

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(CABECERA + cuerpo.rstrip() + "\n", encoding="utf-8")
    print(f"{SALIDA.relative_to(RAIZ)}: {len((CABECERA + cuerpo).splitlines())} líneas")


if __name__ == "__main__":
    main()
