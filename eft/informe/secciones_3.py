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

El mapeo automático metió cada tabla de Oracle dentro de un documento tal como estaba. Las tablas puente quedaron como arreglos (filmActors, filmCategories), los pagos en un arreglo aparte de los arriendos y las direcciones en otra colección. Los datos estaban, pero el modelo seguía siendo relacional. Por eso rehicimos el modelo relación por relación, pensando en cómo lee los datos el negocio.

## L.2 Embeber o referenciar: criterios aplicados

{ajustar_ep3(EP3.seccion("3.3 "))}

## L.3 Estructura del modelo final

{ajustar_ep3(EP3.seccion("3.4 "))}

## L.4 Cómo se ve un documento

El cliente lleva su dirección y sus arriendos, y cada arriendo lleva su pago. La ficha completa sale con un findOne, sin JOIN:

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

La película lleva su categoría, su idioma y su reparto como referencia extendida: el id, para cruzar con el catálogo, y el nombre, para mostrarlo sin $lookup.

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

En MongoDB no hay que crear la base ni las colecciones antes, porque se crean con la primera inserción. Partimos de un servidor sin la base sakila y cargamos los cuatro JSON del mapeo automático con mongoimport, una colección por archivo. La opción \\--jsonArray le dice que cada archivo es un arreglo de documentos. Al final listamos las colecciones con su cantidad de documentos: store 2, location 603, customer 599 y film 1.000, lo mismo que traen los archivos.

```
mongoimport --db sakila --collection store    --jsonArray --file "Sakila DB - Mongo/sakila.store.json"
mongoimport --db sakila --collection location --jsonArray --file "Sakila DB - Mongo/sakila.location.json"
mongoimport --db sakila --collection customer --jsonArray --file "Sakila DB - Mongo/sakila.customer.json"
mongoimport --db sakila --collection film     --jsonArray --file "Sakila DB - Mongo/sakila.film.json"
```

![]({CAP}MONGO_N1_IMPORTACION.png){{width=6.3in}}

*Figura #. Creación de la base sakila con mongoimport: 4 colecciones y 0 documentos con error.*

Con los datos cargados, el archivo 003D-SAKILA-EFT-G01-SCRIPT.txt arma el modelo final. Todas las partes siguen el mismo orden: vuelven a cargar su colección desde el JSON, miden cómo llegó (**antes**), aplican las **correcciones**, comparan el resultado con Oracle (**después**), prueban el **CRUD** y revisan el **estado final**. Cada verificación imprime OK o REVISAR al lado del valor esperado. Los documentos de prueba usan ids que no existen en Sakila y se borran al terminar, así que el script se puede correr varias veces y da siempre lo mismo. El orden es fijo: tiendas y direcciones, clientes, películas y, al final, la eliminación de location.
""")]
    for k, (padre, titulo, subs) in enumerate(COLECCIONES, start=2):
        cuerpo = [f"## N.{k} {titulo}\n"]
        for s in subs:
            cuerpo.append(f"### {s}\n\n{ajustar_ep3(sub(EP3, padre, s))}\n")
        partes.append(("EP3", "\n".join(cuerpo)))
    partes.append(("NUEVO", f"""## N.5 Estado final de la base

En la parte 4, el script revisa que cada una de las 603 direcciones de location haya quedado dentro del cliente, la tienda o el encargado que la usa. Recién entonces elimina location y verifica las 7 colecciones finales. Corrido completo sobre una importación recién hecha, dio 147 verificaciones OK y ninguna REVISAR.

![]({CAP}MONGO_N2_MODELO_FINAL.png){{width=5.2in}}

*Figura #. Estado final de la base sakila: 7 colecciones con las mismas cifras de Oracle.*
"""))
    return partes


def punto_o():
    intro = EP3.seccion("4. Manipulación", incluir_sub=False)
    tabla_eq = tablas(intro)[0]
    partes = [("EP3", f"""# O. Operaciones CRUD en la base NoSQL

## O.1 Equivalencia de las operaciones con Oracle

Las cuatro operaciones existen en los dos motores, pero se escriben distinto. Donde más se nota es en Delete: en Oracle una FK impide borrar un registro que otro usa, y en MongoDB esa protección la tenemos que escribir nosotros, con un filtro que revisa antes de borrar.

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

Lo anterior prueba el CRUD colección por colección. Para ver el modelo funcionando en el negocio, simulamos lo que hace el encargado del mesón de la tienda 1 cuando llega un cliente, de principio a fin y con las 4 operaciones. Al lado de cada paso va su equivalente en Oracle. Las reglas son las mismas de la etapa PL/SQL, y para los mismos clientes MongoDB da el mismo resultado que FN_PUEDE_ARRENDAR y FN_MULTA_CON_TOPE.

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

**Pasos 0 a 2: buscar al cliente y ver si puede arrendar.** El paso 2 es la regla de FN_PUEDE_ARRENDAR escrita como agregación. Las copias sin devolver salen del propio cliente con $filter, y el plazo de cada película se busca con $lookup en store y en film. $dateDiff en días cuenta días de calendario, igual que TRUNC(fecha de corte) - TRUNC(RENTAL_DATE) en Oracle. MARY SMITH puede arrendar. Para comparar, el cliente 554 queda en ATRASO por la copia de ACADEMY DINOSAUR con 171 días, el mismo caso que bloquea Oracle.

{codigo(limpiar_cab(p0 + chr(10) + chr(10) + p1 + chr(10) + chr(10) + p2), "js")}

![]({CAP}MONGO_O_FLUJO_1_BUSCAR_Y_VALIDAR.png){{width=5.2in}}

*Figura #. Flujo de mesón, pasos 0 a 2: fecha de corte, búsqueda del cliente y validación.*

**Pasos 3 y 4: recomendar y revisar el inventario.** Con las copias que ya arrendó sacamos las películas que vio y su categoría favorita, Classics. Luego buscamos películas de esa categoría que no ha visto y que tengan copias libres en la tienda 1. Una copia está libre si ningún cliente la tiene sin devolver.

{codigo(limpiar_cab(p3 + chr(10) + chr(10) + p4), "js")}

![]({CAP}MONGO_O_FLUJO_2_RECOMENDAR.png){{width=4.6in}}

*Figura #. Flujo de mesón, pasos 3 y 4: categoría favorita y copias disponibles.*

**Pasos 5 y 6: registrar el arriendo y la devolución.** El arriendo entra al cliente con $push y lleva su pago adentro. En Oracle serían dos INSERT; aquí es una sola escritura atómica sobre un documento. En la devolución, arrayFilters cambia solo ese arriendo del arreglo y, en la misma operación, actualiza el pago con la multa con tope. Son 2 días de atraso, o sea 2 USD, lejos del tope de 28,99, y el pago final queda en 4,99 USD.

{codigo(limpiar_cab(p5 + chr(10) + chr(10) + p6), "js")}

![]({CAP}MONGO_O_FLUJO_3_CREAR_ACTUALIZAR.png){{width=5in}}

*Figura #. Flujo de mesón, pasos 5 y 6: Create con $push y Update con arrayFilters.*

**Pasos 7 y 8: borrar con protección y comprobar.** El deleteOne pide que el cliente no tenga arriendos, así que no borra a MARY SMITH (deletedCount: 0). Lo que en Oracle cuidan la FK y TRG_BLOQUEA_BORRADO_RENTAL, aquí lo cuida el filtro. Después, $pull anula el arriendo de prueba y la base vuelve a como estaba, con MARY SMITH otra vez en 32 arriendos.

{codigo(limpiar_cab(p7), "js")}

![]({CAP}MONGO_O_FLUJO_4_BORRAR_Y_VERIFICAR.png){{width=4.4in}}

*Figura #. Flujo de mesón, pasos 7 y 8: Delete protegido, anulación y verificación.*
"""))
    return partes


def punto_p():
    impacto = tablas(EP2.seccion("5.2 "))[0]
    t = f"""# P. Conclusiones y recomendaciones

## P.1 Resumen

Empezamos con una base que registra cada arriendo, cada pago y cada copia, pero no hace cumplir ninguna regla. En la etapa de análisis, tres bloques anónimos con RECORD, VARRAY, cursores con y sin parámetros, loops anidados y excepciones midieron los problemas. En la etapa de control esos hallazgos pasaron a ser 22 objetos dentro de Oracle: funciones que calculan, procedimientos que procesan en masa, packages con su parte pública y privada, y triggers de fila y de sentencia que aplican las reglas solos. Todo se instala con un solo script, sin errores, y 33 cifras se comprueban contra lo esperado. En la migración llevamos el mismo negocio a 7 colecciones en MongoDB, corregimos el mapeo automático hasta que las cifras calzaron con Oracle y lo trabajamos con las cuatro operaciones CRUD, incluido un arriendo completo en el mesón.

## P.2 Impacto en el negocio

*Tabla #. Antes y después de los objetos almacenados.*

{impacto}
Hoy pueden arrendar 583 de los 599 clientes. Los otros 16 quedan bloqueados con un motivo claro: 15 por estar inactivos y uno por tener una copia vencida hace 171 días. La multa ya no puede pasar el valor de la copia, ningún pago entra sin su arriendo y cada operación sobre arriendos y pagos queda auditada. La gerencia, además, tiene una decisión con números delante: dar 3 días más de plazo bajaría los atrasos de 45,8% a 14,0%, pero costaría 16.410 USD en multas, en un negocio donde las multas son el 30% del ingreso.

{ajustar_ep3(EP3.seccion("5.2 "))}

## P.3 Lo que aprendimos al pasar de relacional a documentos

Las reglas que no pueden fallar se quedan en Oracle. Multas, pagos y bloqueos dependen de FK, CHECK y triggers que ningún programa se puede saltar; en MongoDB no hay FK y la integridad entre colecciones depende del código que escribimos. En cambio, cuando hay que leer la entidad completa, los documentos ganan: la ficha del cliente con sus arriendos y pagos, que en Oracle junta seis tablas, en MongoDB es un findOne, y el reparto viene dentro de la película.

{ajustar_ep3(EP3.seccion("5.3 "))}

## P.4 Lo que los datos de Sakila no cuadran

Revisando los datos con ojos de negocio apareció algo que el modelo no muestra. Sakila tiene **dos tiendas físicas**, en Lethbridge (Canadá) y en Woodridge (Australia), pero sus **599 clientes viven en 108 países y 597 ciudades**, y apenas **5 viven en Canadá o en Australia**. Para un videoclub de barrio no tiene sentido: nadie viaja desde Japón a Canadá para arrendar una película y devolverla en 3 días.

Tendría sentido si Sakila fuera un **servicio de arriendo a distancia**, por correo o en línea, con dos centros de distribución. Y eso cambiaría varias decisiones. El plazo de devolución tendría que considerar el envío, lo que explicaría parte del 45,8% de atrasos; la multa diaria pesaría distinto según la distancia, y la dirección del cliente pasaría a ser un dato de operación, no solo de contacto. Antes de mover plazos o multas habría que confirmar con el negocio cuál de las dos lecturas es la real. Si es un servicio a distancia, convendría registrar cuándo se envía y cuándo llega cada copia.

## P.5 Qué mejoraríamos

En Oracle, lo primero sería programar el PR_PROCESO_MENSUAL de los dos packages con DBMS_SCHEDULER y que el job haga el COMMIT. También cambiaríamos TRG_VALIDA_ARRIENDO por un trigger compuesto, para aceptar arriendos de varias filas sin ORA-04091, y agregaríamos una auditoría de fila con :OLD y :NEW que guarde qué valores cambiaron y no solo quién hizo la orden. Los cortes de medalla, los límites de copias y las bandas de atraso se calibraron con datos de 2005 y 2006, así que habría que revisarlos cada semestre. Y queda pendiente lo del modelo relacional: la tabla de características de FILM, sacar el CUSTOMER_ID repetido de PAYMENT y registrar al gerente de cada tienda con fechas.

En MongoDB, pondríamos validadores $jsonSchema en cada colección para que el motor rechace documentos con tipos equivocados o sin los campos obligatorios, que es lo más parecido a los CHECK, los NOT NULL y los triggers de validación. Si el mesón se llevara a una aplicación sobre MongoDB, registrar un arriendo debería ir en una transacción, y la carga desde Oracle, que sigue siendo la fuente de verdad, tendría que automatizarse y repetir las verificaciones de cifras. Por último, hay que vigilar los documentos que crecen: el cliente con más arriendos tiene 46, lejos del límite de 16 MB, pero si el negocio creciera mucho los arriendos antiguos podrían pasar a una colección de historial.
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

**Oracle.** Como SYSTEM en la PDB, correr 1. user_sakila_local.sql. Con la conexión SAKILA_BDY1103, correr en orden los scripts 2, 3 y 4 del curso y después 003D-SAKILA-EFT-G01-SCRIPT.sql completo (F5). Al empezar, el script borra los objetos que crea, así que se puede repetir.

**MongoDB.** Desde la carpeta que tiene «Sakila DB - Mongo», importar los cuatro JSON con mongoimport (punto N.1) y correr mongosh "mongodb://localhost:27017" --file 003D-SAKILA-EFT-G01-SCRIPT.txt.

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
