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
// 003D-SAKILA-EFT-G01-SCRIPT.txt: todo el código MongoDB del proyecto
// BDY1103 Taller de Base de Datos, Evaluación Final Transversal
// Grupo G01: Gabriel Sandoval, Simón Inostroza y Catalina Lobos
// =====================================================================
// Aquí están las operaciones de MongoDB en el orden en que se ejecutan, con
// un comentario que explica qué hace cada una. Lo entregamos como .txt, pero
// son comandos de mongosh y se ejecuta igual: mongosh no mira la extensión.
//
// Contenido (entre corchetes, dónde se explica en el informe)
//   PASO PREVIO. Crear la base e importar los 4 JSON .......... [N]
//   PARTE 1. store, location y country (Catalina Lobos) ...... [L, N, O]
//   PARTE 2. customer con arriendos y pagos (Gabriel Sandoval) [L, N, O]
//   PARTE 3. film y sus catálogos (Simón Inostroza) .......... [L, N, O]
//   PARTE 4. Destino de location y estado final .............. [L, N]
//   PARTE 5. Flujo de negocio: un arriendo en el mesón ........ [O]
//
// Las partes 1 a 3 siguen el mismo orden: cómo llegó la colección desde el
// mapeo automático (ANTES), qué corregimos, cómo quedó (DESPUÉS), el CRUD y el
// estado final. Cada línea OK o REVISAR compara una cifra con la de Oracle.
//
// ---------------------------------------------------------------------
// PASO PREVIO. Crear la base e importar los 4 JSON del mapeo automático
// ---------------------------------------------------------------------
// No hay que crear la base ni las colecciones antes: MongoDB las crea con la
// primera inserción. En una terminal, parados en la carpeta que tiene
// "Sakila DB - Mongo":
//
//   mongoimport --db sakila --collection store    --jsonArray --file "Sakila DB - Mongo/sakila.store.json"
//   mongoimport --db sakila --collection location --jsonArray --file "Sakila DB - Mongo/sakila.location.json"
//   mongoimport --db sakila --collection customer --jsonArray --file "Sakila DB - Mongo/sakila.customer.json"
//   mongoimport --db sakila --collection film     --jsonArray --file "Sakila DB - Mongo/sakila.film.json"
//
// Tienen que quedar store 2, location 603, customer 599 y film 1000.
// --jsonArray avisa que cada archivo es un arreglo de documentos.
//
// Después, desde la misma carpeta, se corre este archivo completo:
//   mongosh "mongodb://localhost:27017" --file 003D-SAKILA-EFT-G01-SCRIPT.txt
//
// Las partes 1 a 3 vuelven a cargar su colección desde el JSON al empezar, así
// que el archivo se puede correr varias veces y siempre da lo mismo.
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
