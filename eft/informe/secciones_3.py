"""Puntos L a P y anexos del informe: MongoDB, conclusiones y entregables."""
import re
from lib import sub, codigo, entre, FLUJO, sin_sangria
from secciones_1 import EP2, EP3, tablas, CAP, IMG_EP3


def ajustar_ep3(t: str) -> str:
    reemplazos = {
        "(la sección 3.1 describe cada tipo)": "(el punto M.3 describe cada tipo)",
        "Este informe es la tercera entrega del caso semestral.": "",
        "(Anexo A)": "(punto N.5)",
        "package CUSTOMERS de la EP2": "package CUSTOMERS del esquema Oracle",
        "Pagos de prueba de la EP2": "Pagos de prueba de la etapa Oracle",
        "En la EP2 era el hallazgo H1": "En Oracle era el hallazgo H1",
        "de la EP2": "de la etapa Oracle",
        "en la EP2 pedía varios JOIN": "en Oracle pedía varios JOIN",
        "de la evaluación anterior": "de las pruebas de la etapa Oracle",
        "Las reglas de la EP2,": "Las reglas de la etapa Oracle,",
        "los triggers de validación de la EP2": "los triggers de validación de la etapa Oracle",
        "003D-SAKILA-EP3-G01-SCRIPT.txt": "003D-SAKILA-EFT-G01-SCRIPT.txt",
        "que quedaron de la EP2": "que quedaron de las pruebas en Oracle",
        "pagos de prueba de la EP2": "pagos de prueba de la etapa Oracle",
        "otro resto de las pruebas de la EP2": "otro resto de las pruebas en Oracle",
    }
    for a, b in reemplazos.items():
        t = t.replace(a, b)
    return t


def punto_l():
    t = f"""# L. Diseño del modelo de datos para el entorno NoSQL

## L.1 Del mapeo automático a un modelo de documentos

El mapeo automático copió cada tabla de Oracle dentro de un documento, tal cual: las tablas puente quedaron como arreglos (filmActors, filmCategories), los pagos en un arreglo separado de los arriendos y las direcciones en una colección aparte. Los datos llegaron, pero el modelo seguía siendo relacional. Diseñamos el modelo final relación por relación, según cómo lee los datos el negocio.

## L.2 Embeber o referenciar: criterios aplicados

{ajustar_ep3(EP3.seccion("3.3 "))}

## L.3 Estructura del modelo final

{ajustar_ep3(EP3.seccion("3.4 "))}

## L.4 Cómo se ve un documento

Un cliente guarda su dirección y sus arriendos, y cada arriendo guarda su pago. Así la ficha completa del cliente se lee con un findOne, sin JOIN:

```js
{{
  customerId: 1, storeId: 1, firstName: 'MARY', lastName: 'SMITH',
  email: 'MARY.SMITH@sakilacustomer.org', active: true,
  address: {{ addressId: 5, address: '1913 Hanoi Way', postalCode: '35200',
             city: {{ cityId: 463, city: 'Sasebo' }}, country: {{ countryId: 50, country: 'Japan' }} }},
  rentals: [
    {{ rentalId: 76, inventoryId: 3021, staffId: 2,
      rentalDate: ISODate('2005-05-25T11:30:37Z'), returnDate: ISODate('2005-06-03T12:00:37Z'),
      payment: {{ paymentId: 1, staffId: 1, amount: 2.99, paymentDate: ISODate('2005-05-25T11:30:37Z') }} }},
    ...                                   // 32 arriendos, cada uno con su pago
  ],
  pagosSinArriendo: []                    // los 5 pagos reales sin arriendo no se pierden
}}
```

Una película guarda su categoría, su idioma y su reparto como referencia extendida: el id para cruzar con el catálogo y el nombre para mostrarlo sin $lookup.

```js
{{
  filmId: 1, title: 'ACADEMY DINOSAUR', releaseYear: 2006, rating: 'PG',
  rentalDuration: 6, rentalRate: 0.99, replacementCost: 20.99,
  specialFeatures: ['Deleted Scenes', 'Behind the Scenes'],   // en Oracle era un texto separado por comas
  language: {{ languageId: 1, name: 'English' }},
  category: {{ categoryId: 6, name: 'Documentary' }},
  actors: [ {{ actorId: 188, firstName: 'ROCK', lastName: 'DUKAKIS' }}, ... ]   // 10 actores
}}
```
"""
    return [("EP3", t)]


def punto_m():
    t = f"""# M. Justificación del modelo no relacional elegido

## M.1 Bases relacionales y no relacionales

{ajustar_ep3(EP3.seccion("2.1 "))}

{ajustar_ep3(EP3.seccion("2.2 "))}

{ajustar_ep3(EP3.seccion("2.3 "))}

## M.2 Cuándo conviene cada una

{ajustar_ep3(EP3.seccion("2.4 "))}

{ajustar_ep3(EP3.seccion("2.5 "))}

## M.3 Los cuatro tipos de modelo NoSQL

{ajustar_ep3(EP3.seccion("3.1 "))}

## M.4 Por qué un modelo de documentos para Sakila

{ajustar_ep3(EP3.seccion("3.2 "))}

## M.5 Lo que mostró la migración

{ajustar_ep3(EP3.seccion("2.6 "))}
"""
    return [("EP3", t)]


COLECCIONES = [
    ("4.1 Películas", "Películas: film, actor, category y language",
     ["Cómo quedó film tras el mapeo automático", "Problemas detectados", "En Oracle y en MongoDB",
      "Operaciones de corrección", "Verificación del modelo corregido", "Desafíos y cómo se resolvieron"]),
    ("4.2 Clientes", "Clientes: customer",
     ["Cómo quedó customer tras el mapeo automático", "Problemas de lógica detectados", "En Oracle y en MongoDB",
      "Operaciones de corrección", "Verificación del modelo corregido", "Desafíos y cómo se resolvieron"]),
    ("4.3 Tiendas", "Tiendas y direcciones: store, location y country",
     ["Chequeo del uso de locations", "Problemas detectados", "En Oracle y en MongoDB",
      "Operaciones de corrección", "Verificación del modelo corregido", "Desafíos y cómo se resolvieron"]),
]


def punto_n():
    partes = [("NUEVO", f"""# N. Implementación del modelo en MongoDB

## N.1 Creación de la base e importación de los JSON

MongoDB no necesita crear la base ni las colecciones por adelantado: las crea con la primera inserción. Para dejar la base disponible, partimos de un servidor sin la base sakila y cargamos los cuatro JSON del mapeo automático con mongoimport, una colección por archivo. La opción \\--jsonArray indica que cada archivo es un arreglo de documentos. Al final listamos las colecciones con su número de documentos: store 2, location 603, customer 599 y film 1.000, igual que los archivos.

```
mongoimport --db sakila --collection store    --jsonArray --file "Sakila DB - Mongo/sakila.store.json"
mongoimport --db sakila --collection location --jsonArray --file "Sakila DB - Mongo/sakila.location.json"
mongoimport --db sakila --collection customer --jsonArray --file "Sakila DB - Mongo/sakila.customer.json"
mongoimport --db sakila --collection film     --jsonArray --file "Sakila DB - Mongo/sakila.film.json"
```

![]({CAP}MONGO_N1_IMPORTACION.png){{width=6.3in}}

*Figura #. Creación de la base sakila con mongoimport: 4 colecciones y 0 documentos con error.*

Con los datos cargados, el archivo 003D-SAKILA-EFT-G01-SCRIPT.txt implementa el modelo final. Cada parte sigue la misma estructura: recarga su colección desde el JSON, mide el estado **antes**, aplica las **operaciones de corrección**, verifica el **después** contra Oracle, demuestra el **CRUD** y comprueba el **estado final**. Cada verificación imprime OK o REVISAR junto al valor esperado. Los documentos de prueba usan ids que no existen en Sakila y se borran al final, así que el script se puede ejecutar varias veces con el mismo resultado. Las partes corren en un orden fijo: tiendas y direcciones, clientes, películas y, al final, la eliminación de location.
""")]
    for k, (padre, titulo, subs) in enumerate(COLECCIONES, start=2):
        cuerpo = [f"## N.{k} {titulo}\n"]
        for s in subs:
            cuerpo.append(f"### {s}\n\n{ajustar_ep3(sub(EP3, padre, s))}\n")
        partes.append(("EP3", "\n".join(cuerpo)))
    partes.append(("NUEVO", f"""## N.5 Estado final de la base

Al terminar la parte 4, el script comprueba que cada una de las 603 direcciones de location quedó embebida en el cliente, la tienda o el encargado que la usa, elimina location y verifica las 7 colecciones finales. En la ejecución completa sobre la importación recién hecha, las 147 verificaciones del script dieron OK y ninguna REVISAR.

![]({CAP}MONGO_N2_MODELO_FINAL.png){{width=5.2in}}

*Figura #. Estado final de la base sakila: 7 colecciones con las mismas cifras de Oracle.*
"""))
    return partes


def punto_o():
    intro = EP3.seccion("4. Manipulación", incluir_sub=False)
    tabla_eq = tablas(intro)[0]
    partes = [("EP3", f"""# O. Operaciones CRUD en la base NoSQL

## O.1 Equivalencia de las operaciones con Oracle

Las cuatro operaciones existen en los dos motores, pero se escriben distinto. La diferencia más importante está en Delete: en Oracle una FK impide borrar un registro que otro usa; en MongoDB esa protección la escribe el script con un filtro que revisa antes de borrar.

*Tabla 10. Equivalencia de las operaciones CRUD.*

{tabla_eq}
""")]
    for k, (padre, titulo, _) in enumerate(COLECCIONES, start=2):
        partes.append(("EP3", f"## O.{k} CRUD de {titulo.split(':')[1].strip()}\n\n{ajustar_ep3(sub(EP3, padre, 'Operaciones CRUD'))}\n"))

    def paso(desde, hasta):
        return entre(FLUJO, desde, hasta, incluir_hasta=False).rstrip()

    p0 = paso("// PASO 0. READ", "// PASO 1. READ")
    p1 = paso("// PASO 1. READ", "// PASO 2. READ")
    p2 = paso("// PASO 2. READ", "// PASO 3. READ")
    p3 = paso("// PASO 3. READ", "// PASO 4. READ")
    p4 = paso("// PASO 4. READ", "// PASO 5. CREATE")
    p5 = paso("// PASO 5. CREATE", "// PASO 6. UPDATE")
    p6 = paso("// PASO 6. UPDATE", "// PASO 7. DELETE")
    p7 = paso("// PASO 7. DELETE", "// PASO 8. READ")
    limpiar_cab = lambda t: re.sub(r"^// -{10,}\n", "", t, flags=re.M).replace("\ntitulo(", "\ntitulo(").strip()
    partes.append(("NUEVO", f"""## O.5 Un flujo de negocio completo: un arriendo en el mesón

Las operaciones anteriores prueban el CRUD colección por colección. Para mostrar cómo se usa el modelo en el negocio, simulamos lo que hace el encargado del mesón de la tienda 1 cuando llega un cliente, de principio a fin, con las 4 operaciones. Cada paso indica su equivalente en Oracle, y las reglas son las mismas de la etapa PL/SQL: el resultado de MongoDB coincide con el de FN_PUEDE_ARRENDAR y FN_MULTA_CON_TOPE para los mismos clientes.

| **Paso** | **Operación** | **Qué hace en el mesón** | **Equivalente en Oracle** |
|---|---|---|---|
| 0 | Read | Fecha de corte: el último arriendo registrado | FN_FECHA_CORTE |
| 1 | Read | Busca al cliente por su apellido | SELECT sobre CUSTOMER |
| 2 | Read | ¿Puede arrendar? Activo y sin copias vencidas en casa | FN_PUEDE_ARRENDAR |
| 3 | Read | Categoría favorita del cliente según lo que ya vio | JOIN de RENTAL, INVENTORY, FILM y CATEGORY |
| 4 | Read | Copias libres en la tienda de películas de esa categoría que no ha visto | INVENTORY sin arriendo abierto |
| 5 | Create | Registra el arriendo con su pago, en una sola escritura | INSERT en RENTAL y en PAYMENT |
| 6 | Update | Devolución 2 días tarde: fecha y pago con multa con tope | UPDATE de RENTAL que dispara TRG_TOPE_MULTA_DEVOLUCION |
| 7 | Delete | Borrado protegido del cliente y anulación del arriendo de prueba | TRG_BLOQUEA_BORRADO_RENTAL y las FK |
| 8 | Read | Verifica que la base quedó como estaba | SELECT de control |

**Pasos 0 a 2: buscar al cliente y validar si puede arrendar.** El paso 2 es la regla de FN_PUEDE_ARRENDAR escrita como agregación: las copias sin devolver están embebidas en el cliente ($filter), y el plazo de cada película se obtiene con $lookup a store y a film. $dateDiff en días cuenta días de calendario, igual que TRUNC(fecha de corte) - TRUNC(RENTAL_DATE) en Oracle. Para MARY SMITH la respuesta es SI; como contraste, el cliente 554 recibe ATRASO por la copia de ACADEMY DINOSAUR con 171 días, el mismo caso que Oracle bloquea.

{codigo(limpiar_cab(p0 + chr(10) + chr(10) + p1 + chr(10) + chr(10) + p2), "js")}

![]({CAP}MONGO_O_FLUJO_1_BUSCAR_Y_VALIDAR.png){{width=5.2in}}

*Figura #. Flujo de mesón, pasos 0 a 2: fecha de corte, búsqueda del cliente y validación.*

**Pasos 3 y 4: recomendar y consultar el inventario.** Con las copias que el cliente ya arrendó se obtienen las películas que vio y su categoría favorita (Classics). Después se buscan películas de esa categoría que no ha visto y que tienen copias libres en la tienda 1: una copia está libre si ningún cliente la tiene sin devolver.

{codigo(limpiar_cab(p3 + chr(10) + chr(10) + p4), "js")}

![]({CAP}MONGO_O_FLUJO_2_RECOMENDAR.png){{width=4.6in}}

*Figura #. Flujo de mesón, pasos 3 y 4: categoría favorita y copias disponibles.*

**Pasos 5 y 6: registrar el arriendo y la devolución.** El arriendo se agrega dentro del cliente con $push y su pago va dentro del arriendo: en Oracle son dos INSERT, aquí una sola escritura atómica sobre un documento. En la devolución, arrayFilters cambia solo ese arriendo dentro del arreglo, y en la misma operación se actualiza el pago con la multa con tope: 2 días de atraso son 2 USD, lejos del tope de 28,99 USD, y el pago final queda en 4,99 USD.

{codigo(limpiar_cab(p5 + chr(10) + chr(10) + p6), "js")}

![]({CAP}MONGO_O_FLUJO_3_CREAR_ACTUALIZAR.png){{width=5in}}

*Figura #. Flujo de mesón, pasos 5 y 6: Create con $push y Update con arrayFilters.*

**Pasos 7 y 8: borrar con protección y verificar.** El deleteOne exige que el cliente no tenga arriendos, así que no borra a MARY SMITH (deletedCount: 0): la protección que en Oracle dan la FK y TRG_BLOQUEA_BORRADO_RENTAL, aquí la escribe el filtro. Después, $pull anula el arriendo de prueba y la base vuelve a su estado original: MARY SMITH queda otra vez con 32 arriendos.

{codigo(limpiar_cab(p7), "js")}

![]({CAP}MONGO_O_FLUJO_4_BORRAR_Y_VERIFICAR.png){{width=4.4in}}

*Figura #. Flujo de mesón, pasos 7 y 8: Delete protegido, anulación y verificación.*
"""))
    return partes


def punto_p():
    impacto = tablas(EP2.seccion("5.2 "))[0]
    t = f"""# P. Conclusiones y recomendaciones

## P.1 Resumen

Partimos de una base que registra cada arriendo, pago y copia, pero no controla ninguna regla. En la etapa de análisis, tres bloques anónimos con RECORD, VARRAY, cursores con y sin parámetros, loops anidados y excepciones midieron los problemas. En la etapa de control, esos hallazgos se convirtieron en 22 objetos que viven dentro de Oracle: funciones que calculan, procedimientos que procesan en masa, packages que ordenan cada responsabilidad con su parte pública y privada, y triggers de fila y de sentencia que aplican las reglas solos. Todo se instala con un solo script, sin errores, y 33 cifras se verifican contra lo esperado. En la etapa de migración llevamos el mismo negocio a un modelo de 7 colecciones en MongoDB, corregimos el mapeo automático hasta que las cifras calzaron con Oracle y lo manipulamos con las cuatro operaciones CRUD, incluido un flujo completo de mesón.

## P.2 Impacto en el negocio

*Tabla #. Antes y después de los objetos almacenados.*

{impacto}
Hoy, 583 de los 599 clientes pueden arrendar. Los 16 restantes quedan bloqueados con un motivo claro: 15 por estar inactivos y uno por tener una copia vencida hace 171 días. La multa ya no puede superar el valor de la copia, ningún pago entra sin su arriendo y cada operación sobre arriendos y pagos queda auditada. La gerencia tiene además una decisión con números: alargar el plazo 3 días reduciría los atrasos de 45,8% a 14,0%, pero costaría 16.410 USD de multas, en un negocio donde las multas son el 30% del ingreso.

{ajustar_ep3(EP3.seccion("5.2 "))}

## P.3 Lo que aprendimos al pasar de relacional a documentos

-   **Relacional cuando la regla no puede fallar.** Las multas, los pagos y los bloqueos se quedan en Oracle: las FK, los CHECK y los triggers garantizan que ningún programa los salte. MongoDB no tiene FK, y su integridad depende del código que escribe.
-   **Documentos cuando se lee la entidad completa.** La ficha del cliente con sus arriendos y pagos, que en Oracle une seis tablas, en MongoDB es un findOne; el reparto de una película viene dentro de la película.
{ajustar_ep3(EP3.seccion("5.3 "))}

## P.4 La consistencia de los datos de Sakila

Al revisar los datos con ojo de negocio aparece una incoherencia que el modelo no muestra. Sakila tiene **dos tiendas físicas**, en Lethbridge (Canadá) y en Woodridge (Australia), pero sus **599 clientes viven en 108 países y 597 ciudades distintas**, y solo **5 de ellos viven en Canadá o en Australia**. Para un videoclub de barrio eso no tiene sentido: nadie viaja desde Japón a Canadá a arrendar una película y devolverla en 3 días.

Los datos cobran sentido si Sakila funciona como un **servicio de arriendo a distancia** (por correo o en línea) con dos centros de distribución. Esa lectura cambia varias decisiones: el plazo de devolución debería considerar el tiempo de envío, lo que explicaría parte del 45,8% de atrasos; la multa diaria pesa distinto según la distancia; y la dirección del cliente pasa a ser un dato operativo, no solo de contacto. Recomendamos validar con el negocio cuál de las dos lecturas es la real antes de ajustar plazos y multas, y, si es un servicio a distancia, registrar la fecha de envío y de recepción de cada copia.

## P.5 Recomendaciones de mejora

-   **Programar los procesos mensuales.** Ejecutar PR_PROCESO_MENSUAL de ambos packages con DBMS_SCHEDULER y que el job haga el COMMIT.
-   **Trigger compuesto para el arriendo.** Reemplazar TRG_VALIDA_ARRIENDO por un trigger compuesto para admitir arriendos de varias filas sin ORA-04091.
-   **Auditoría de fila.** Un trigger de fila con :OLD y :NEW guardaría qué valores cambiaron, no solo quién hizo la orden.
-   **Revisar los umbrales cada semestre.** Las medallas, los límites de copias y las bandas de atraso se calibraron con datos de 2005 y 2006.
-   **Normalizar lo pendiente del modelo relacional.** La tabla de características especiales de FILM, quitar el CUSTOMER_ID redundante en PAYMENT y la jefatura de tienda con vigencia.
-   **Validadores $jsonSchema en MongoDB**, para que el motor rechace documentos con tipos incorrectos o campos obligatorios ausentes: lo más cercano a los CHECK, los NOT NULL y los triggers de validación.
-   **Transacciones y sincronización.** Si el mesón se implementa como aplicación sobre MongoDB, registrar el arriendo debería ir en una transacción; y la sincronización entre Oracle, que sigue siendo la fuente de verdad, y MongoDB debería automatizarse con una carga periódica que repita las verificaciones de cifras.
-   **Controlar el tamaño de los documentos que crecen.** El cliente con más arriendos tiene 46; si el negocio creciera, los arriendos antiguos podrían pasar a una colección de historial para no acercarse al límite de 16 MB por documento.
"""
    return [("NUEVO", t)]


def anexos():
    t = """# Anexos

## Anexo A. Archivos entregados y cómo ejecutarlos

| **Archivo** | **Contenido** |
|---|---|
| 003D-SAKILA-EFT-G01-INFORME.docx | Este informe |
| 003D-SAKILA-EFT-G01-PRESENTACION.pptx | La presentación de la defensa, en el orden A a H de la pauta |
| 003D-SAKILA-EFT-G01-SCRIPT.sql | Todo el código Oracle: bloques anónimos, tablas, secuencias, funciones, procedimientos, packages, triggers, pruebas y verificación de cifras |
| 003D-SAKILA-EFT-G01-SCRIPT.txt | Todo el código MongoDB, ordenado y comentado: importación, corrección del modelo, verificaciones, CRUD por colección y flujo de mesón |

**Oracle.** Como SYSTEM en la PDB, ejecutar 1. user_sakila_local.sql. Con la conexión SAKILA_BDY1103, ejecutar en orden los scripts 2, 3 y 4 del curso y después 003D-SAKILA-EFT-G01-SCRIPT.sql completo (F5). El script borra sus propios objetos al empezar, así que se puede repetir.

**MongoDB.** Desde la carpeta que contiene «Sakila DB - Mongo», importar los cuatro JSON con mongoimport (punto N.1) y ejecutar mongosh "mongodb://localhost:27017" --file 003D-SAKILA-EFT-G01-SCRIPT.txt.

## Anexo B. Dónde está cada punto de la pauta

| **Punto de la pauta** | **Sección del informe** | **Indicador** |
|---|---|---|
| a. Contexto de negocio | A | — |
| b. Datos a procesar e información a generar | B | — |
| c. RECORD y VARRAY | C, K.2 | IE1.1.1 |
| d. Cursores con y sin parámetros y loops anidados | D, K.2 | IE1.2.1 |
| e. Excepciones predefinidas y de usuario | E, K.2 | IE1.3.1 |
| f. Evaluación de procedimientos, funciones, packages y triggers | F | IE1.4.1 |
| g. Funciones y procedimientos | G, K.3 | IE2.1.1, IE2.1.2 |
| h. Packages | H, K.4 | IE2.2.1 |
| i. Triggers | I, K.5 | IE2.3.1 |
| j. Reutilización en otros procesos y aplicaciones | J | IE2.4.1 |
| k. Validación de los programas | K | — |
| l. Modelo de datos NoSQL | L | IE3.2.1 |
| m. Justificación del modelo no relacional | M | IE3.1.1 |
| n. Implementación en MongoDB | N | IE3.2.1 |
| o. Operaciones CRUD | O | IE3.3.1 |
| p. Conclusiones y recomendaciones | P | — |
"""
    return [("NUEVO", t)]
