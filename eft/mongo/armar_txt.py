"""Arma el script MongoDB consolidado del EFT: el script común de la EP3
(partes 1 a 4) más el flujo de mesón (parte 5).

Uso: python3 eft/mongo/armar_txt.py <ruta al script de la EP3>
Salida: entregables/EFT/003D-SAKILA-EFT-G01-SCRIPT.txt
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
FLUJO = RAIZ / "eft" / "mongo" / "FLUJO_MESON.js"
SALIDA = RAIZ / "entregables" / "EFT" / "003D-SAKILA-EFT-G01-SCRIPT.txt"

CABECERA = """// =====================================================================
// 003D-SAKILA-EFT-G01-SCRIPT.txt · Código MongoDB consolidado
// BDY1103 Taller de Base de Datos · Evaluación Final Transversal
// Grupo G01: Gabriel Sandoval, Simón Inostroza y Catalina Lobos
// =====================================================================
// Contiene las operaciones de MongoDB del proyecto, en el orden en que se
// ejecutan y comentadas. Se entrega como .txt; el contenido son comandos MQL
// de mongosh, así que se ejecuta igual (mongosh no mira la extensión).
//
// Índice (entre corchetes, el punto del informe donde se explica)
//   PASO PREVIO. Crear la base e importar los 4 JSON .......... [N]
//   PARTE 1. store, location y country (Catalina Lobos) ...... [L, N, O]
//   PARTE 2. customer con arriendos y pagos (Gabriel Sandoval) [L, N, O]
//   PARTE 3. film y sus catálogos (Simón Inostroza) .......... [L, N, O]
//   PARTE 4. Destino de location y estado final .............. [L, N]
//   PARTE 5. Flujo de negocio: un arriendo en el mesón ........ [O]
//
// Cada parte sigue el mismo orden: diagnóstico del mapeo automático (ANTES),
// corrección, verificación (DESPUÉS), CRUD y estado final. Las líneas OK o
// REVISAR comparan cada cifra con la de Oracle.
//
// ---------------------------------------------------------------------
// PASO PREVIO. Crear la base e importar los 4 JSON del mapeo automático
// ---------------------------------------------------------------------
// MongoDB crea la base sakila y cada colección con la primera inserción.
// Desde una terminal, parados en la carpeta que contiene "Sakila DB - Mongo":
//
//   mongoimport --db sakila --collection store    --jsonArray --file "Sakila DB - Mongo/sakila.store.json"
//   mongoimport --db sakila --collection location --jsonArray --file "Sakila DB - Mongo/sakila.location.json"
//   mongoimport --db sakila --collection customer --jsonArray --file "Sakila DB - Mongo/sakila.customer.json"
//   mongoimport --db sakila --collection film     --jsonArray --file "Sakila DB - Mongo/sakila.film.json"
//
// Resultado esperado: store 2, location 603, customer 599 y film 1000.
// --jsonArray indica que cada archivo es un arreglo de documentos.
//
// Después, desde la misma carpeta, se ejecuta este archivo completo:
//   mongosh "mongodb://localhost:27017" --file 003D-SAKILA-EFT-G01-SCRIPT.txt
//
// Las partes 1 a 3 recargan su colección desde el JSON al empezar, así que
// el archivo se puede correr las veces que se quiera con el mismo resultado.
// =====================================================================

"""


def main():
    if len(sys.argv) != 2:
        sys.exit("Uso: python3 eft/mongo/armar_txt.py <script de la EP3>")
    ep3 = Path(sys.argv[1]).read_text(encoding="utf-8").replace("\r\n", "\n")
    lineas = ep3.split("\n")

    # Las primeras 18 líneas son la cabecera propia de la EP3; la reemplazamos
    assert lineas[18].startswith("// ====="), lineas[18]
    assert lineas[19].startswith("// PARTE 1."), lineas[19]
    cuerpo = "\n".join(lineas[18:]).rstrip()
    cuerpo = cuerpo.replace(
        "print('\\nFin de 003D-SAKILA-EP3-G01-SCRIPT.txt');",
        "print('\\nFin de la parte 4: modelo final de 7 colecciones');",
    )

    flujo = FLUJO.read_text(encoding="utf-8").rstrip()
    flujo += "\nprint('\\nFin de 003D-SAKILA-EFT-G01-SCRIPT.txt');\n"

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(CABECERA + cuerpo + "\n\n" + flujo, encoding="utf-8")
    print(f"{SALIDA.relative_to(RAIZ)}: {len(SALIDA.read_text(encoding='utf-8').splitlines())} líneas")


if __name__ == "__main__":
    main()
