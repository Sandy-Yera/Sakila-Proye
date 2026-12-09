"""Portada, índice y puntos A a F del informe."""
import os
import re
from pathlib import Path
from lib import Md, sub, etiqueta, prosa, codigo, objeto, entre, sin_sangria, P1, limpiar

# Carpeta con P1.md, EP2.md y EP3.md que deja fuentes_md.py (EFT_FUENTES)
MD = os.environ.get("EFT_FUENTES", str(Path(__file__).parent / "fuentes")).rstrip("/") + "/"
EP2 = Md(__import__("pathlib").Path(MD + "EP2.md"), "EP2")
EP3 = Md(__import__("pathlib").Path(MD + "EP3.md"), "EP3")
IMG_P1 = MD + "media_P1/media/"
IMG_EP2 = MD + "media_EP2/media/"
IMG_EP3 = MD + "media_EP3/media/"
CAP = str(Path(__file__).resolve().parents[1] / "capturas" / "img") + "/"


def tablas(texto: str):
    """Tablas grid de un fragmento de Markdown, en orden."""
    return re.findall(r"(?:^\+[-+:=]+\+\n(?:^[|+].*\n?)+)", texto + "\n", flags=re.M)


def portada():
    return [("NUEVO", "[[PORTADA]]\n\n[[INDICE]]")]


# ---------------------------------------------------------------------------
def punto_a():
    t = """# A. Contexto del negocio

## A.1 Sakila, un videoclub que registra todo pero no controla nada

Sakila arrienda películas en dos tiendas: Lethbridge, en Canadá, y Woodridge, en Australia. Entre el 24/05/2005 y el 14/02/2006 registró **16.044 arriendos y 16.049 pagos** de **599 clientes**, con un catálogo de **1.000 películas** y **4.581 copias físicas**. Cada película tiene su plazo de arriendo (de 3 a 7 días), su tarifa y su costo de reposición. Si el cliente devuelve tarde, paga 1 USD por cada día de calendario de atraso.

La base guarda cada arriendo, cada pago y cada copia, pero no aplica ninguna regla del negocio. Acepta pagos que no dicen a qué arriendo corresponden, deja arrendar a clientes inactivos o con copias vencidas en casa, cobra multas sin límite que pueden terminar valiendo más que la película y no registra quién cambia los datos. Puesto en plata, el problema se ve así:

-   El 30% del ingreso viene de multas: 20.192 de los 67.417 USD (H4). Cualquier cambio en la multa toca un tercio de la caja.
-   El 45,8% de las devoluciones llega tarde (H3), y 490 clientes hicieron 1.709 arriendos teniendo otra copia vencida en casa (H5). Nada les impidió llevarse otra.
-   3.331 de las 4.581 copias todavía no recuperan lo que costaron, una brecha de 35.009 USD (H7) que no aparece en ningún reporte.
-   5 pagos no tienen arriendo (H1), y la única copia vencida lleva 171 días de atraso: sin tope, su multa (171 USD) vale 8 veces la copia (20,99 USD) (H9).

## A.2 Objetivo del proyecto y cómo fue avanzando

Queríamos convertir esos datos en control y en información para decidir. Lo hicimos en tres etapas sobre la misma empresa:

| **Etapa** | **Qué hicimos** | **Tecnología** |
|---|---|---|
| 1. Análisis | Recorrimos los datos con bloques anónimos que usan RECORD, VARRAY, cursores con y sin parámetros y excepciones. De ahí salieron los hallazgos H1 a H10. | Oracle 21c XE, PL/SQL |
| 2. Control | Cada hallazgo pasó a ser un objeto dentro de la base: 8 funciones y procedimientos, 2 packages con 9 miembros públicos y 6 triggers, más 2 tablas y 2 secuencias. No modificamos ninguna tabla de Sakila. | Oracle 21c XE, PL/SQL |
| 3. Migración | Llevamos el negocio a una base de documentos, para leer cada cliente o película completo sin JOIN y para que el catálogo pueda crecer sin cambiar el esquema. Partimos del mapeo automático que entregó el curso, lo corregimos, lo comparamos con Oracle y lo trabajamos con operaciones CRUD. | MongoDB 9.0.8, mongosh |

Oracle sigue siendo la **fuente de verdad** para las transacciones y las reglas (multas, bloqueos, auditoría). MongoDB guarda el mismo negocio con un modelo pensado para lo que se consulta en el mesón y en el catálogo, y cada una de sus cifras la comparamos con Oracle.

## A.3 Objetivos del negocio y cómo los cumple la solución

| **Objetivo del negocio** | **Cómo lo resolvimos** | **Objetos** |
|---|---|---|
| Que no arriende quien está inactivo, atrasado o sobre su límite | Una función responde SI o el motivo del bloqueo, y un trigger la hace obligatoria en cada arriendo. Hoy 583 de 599 clientes pueden arrendar: 15 quedan bloqueados por inactivos y 1 por atraso. | FN_PUEDE_ARRENDAR, TRG_VALIDA_ARRIENDO |
| Premiar al cliente puntual, además de multar | Medalla ORO, PLATA o BRONCE según el porcentaje de devoluciones a tiempo, con un límite de copias para cada una: 78 ORO, 347 PLATA y 174 BRONCE. | PKG_RESPONSABILIDAD_CLIENTE, SP_ACTUALIZA_MEDALLAS |
| Que la multa nunca supere lo que vale la copia | La multa tiene tope en el costo de reposición y se cobra sola al registrar la devolución. | FN_MULTA_CON_TOPE, TRG_TOPE_MULTA_DEVOLUCION |
| Que todo pago tenga su arriendo y que no se pierdan pagos | Se rechaza el pago sin RENTAL_ID y no se puede borrar un arriendo. | TRG_VALIDA_PAGO_RENTAL, TRG_BLOQUEA_BORRADO_RENTAL |
| Saber quién cambió qué | Una línea de auditoría por cada operación sobre arriendos y pagos. | TRG_AUDITA_RENTAL, TRG_AUDITA_PAYMENT |
| Que la gerencia decida con números | Reportes de copias fuera por banda de atraso, de rentabilidad del inventario y una simulación del plazo: con 3 días más los atrasos bajarían de 45,8% a 14,0%, pero se dejarían de cobrar 16.410 USD. | PKG_COBRANZA_INVENTARIO |
| Ver la ficha de un cliente o de una película en una sola consulta | 7 colecciones: los arriendos y pagos van dentro del cliente y el reparto, dentro de la película. | MongoDB: customer, film, store y catálogos |

## A.4 Alcance

Incluimos los bloques anónimos de análisis, los objetos almacenados con sus pruebas y el script Oracle consolidado, que se instala de una vez sobre el esquema del curso. En MongoDB incluimos el modelo de 7 colecciones, las correcciones al mapeo automático y las operaciones CRUD, con un flujo completo de arriendo en el mesón.

Quedaron fuera los cambios a las tablas o restricciones originales de Sakila, una interfaz para el usuario final y la sincronización automática entre Oracle y MongoDB. Todo se ejecuta desde SQL Developer o sqlplus y desde mongosh.

## A.5 Tecnologías utilizadas

| **Tecnología** | **Versión** | **Para qué la usamos** |
|---|---|---|
| Oracle Database | 21c XE | Motor relacional: esquema SAKILA_BDY1103 con los scripts 1 a 4 del curso |
| PL/SQL | 21c | Bloques anónimos, funciones, procedimientos, packages y triggers |
| SQL Developer y sqlplus | 21c | Ejecutar los scripts y las pruebas |
| MongoDB Server | 9.0.8 | Motor de documentos donde vive la base sakila |
| mongosh | 2.14.1 | Consola de MongoDB donde corren las operaciones del proyecto |
| MongoDB Database Tools | 100.20.1 | mongoimport, para cargar los 4 JSON del mapeo automático |
| MongoDB Compass | 1.53.3 | Revisar documentos e índices de forma visual |
| Git y GitHub | — | Repositorio Sakila-Proye, con una rama por integrante y revisión antes de unir |
"""
    return [("NUEVO", t)]


# ---------------------------------------------------------------------------
def punto_b():
    entrada_ep2 = tablas(EP2.seccion("1.5.1"))[0]
    salida_ep2 = tablas(EP2.seccion("1.5.2"))[0]
    ep3_14 = EP3.seccion("1.4 ")
    t3, t4 = tablas(ep3_14)[:2]
    preguntas = ep3_14[ep3_14.index("Con el modelo, el negocio necesita"):]
    t = f"""# B. Datos a procesar e información que se necesita generar

## B.1 Datos de entrada en Oracle

Trabajamos sobre el esquema SAKILA_BDY1103, instalado con los scripts 1 a 4 del curso. Estas son las tablas que procesa la solución:

*Tabla #. Datos de entrada en Oracle.*

{entrada_ep2}
El modelo también tiene problemas de diseño que condicionan la solución. No los corregimos en las tablas, porque el proyecto no toca la estructura original de Sakila, pero los objetos y el modelo de documentos se hacen cargo de ellos:

| **Problema del modelo** | **Qué provoca** | **Cómo lo resolvemos** |
|---|---|---|
| FILM.SPECIAL_FEATURES guarda una lista dentro de un texto (1FN) | No se puede filtrar sin LIKE ni contar películas por característica | En MongoDB pasa a ser un arreglo (specialFeatures) |
| PAYMENT.CUSTOMER_ID depende del arriendo (3FN) y RENTAL_ID acepta nulos | Un pago puede quedar sin arriendo o a nombre de otro cliente; hoy hay 5 (H1) | TRG_VALIDA_PAGO_RENTAL; en MongoDB el pago vive dentro de su arriendo |
| Dependencia circular STORE ↔ STAFF, las dos NOT NULL | No se puede crear la primera tienda ni su primer empleado sin romper una FK | El bloque 3 acepta una tienda sin gerente (NO_DATA_FOUND); en MongoDB el encargado vive dentro de la tienda |
| FK_PAYMENT_RENTAL es ON DELETE SET NULL (H2) | Si se borra un arriendo, sus pagos quedan huérfanos | TRG_BLOQUEA_BORRADO_RENTAL |

![]({IMG_P1}image5.png){{width=6.2in}}

*Figura #. Modelo relacional de Sakila en el esquema SAKILA_BDY1103.*

## B.2 Lo que dicen los datos

Cada objeto de la solución responde a un hallazgo medido en Oracle. El script compara 33 de estas cifras con las que usa el informe (punto K.1), y todas dan OK:

| **Hallazgo** | **Dato verificado en Oracle** | **Qué significa para el negocio** |
|---|---|---|
| H1 | 5 de 16.049 pagos sin RENTAL_ID (9,95 USD) | Plata que no se puede asociar a ninguna copia |
| H2 | FK_PAYMENT_RENTAL es ON DELETE SET NULL | Borrar un arriendo deja más pagos huérfanos |
| H3 | 45,8% de las devoluciones llega tarde: 66,9% con plazo de 3 días y 23,3% con plazo de 7 | El atraso depende más del plazo de la película que del cliente |
| H4 | Las multas son 20.192 de 67.417 USD (30% del ingreso) | Cambiar la multa tiene un costo directo |
| H5 | 490 clientes hicieron 1.709 arriendos con otra copia vencida en casa | Se le presta a quien ya debe |
| H6 | 15 clientes inactivos tienen 404 arriendos | Arriendan clientes que no deberían |
| H7 | 3.331 de 4.581 copias no recuperan su costo; la brecha es de 35.009 USD | Capital parado en estanterías |
| H8 | 42 de 1.000 películas no tienen ninguna copia | Títulos del catálogo que nadie puede arrendar |
| H9 | 1 copia vencida con 171 días de atraso y un costo de 20,99 USD | Sin tope, la multa vale 8 veces la copia |
| H10 | 15 de 16 tablas guardan solo LAST_UPDATE; ninguna guarda usuario ni operación | No se sabe quién cambia los datos |

## B.3 Información que se necesita generar

*Tabla #. Información de salida en Oracle.*

{salida_ep2}
## B.4 Datos de entrada para MongoDB

Para la migración, el curso entregó cuatro JSON generados con un mapeo automático desde Oracle. Cada archivo es un arreglo de documentos y se importa con mongoimport \\--jsonArray (punto N.1).

*Tabla 3. Datos de entrada.*

{t3}
Antes de corregir nada, comparamos una por una las 15 tablas de Oracle que tienen datos con los JSON: conteos, ids, columnas, montos y fechas. Encontramos estas diferencias, que el punto N corrige una a una.

*Tabla 4. Diferencias entre Oracle y los JSON.*

{t4}
{preguntas}
"""
    t = t.replace("(4.1)", "(N.2)").replace("(4.2)", "(N.3)").replace("(4.3)", "(N.4)")
    from secciones_3 import ajustar_ep3
    return [("NUEVO", t.split("*Tabla 3.")[0]), ("EP3", ajustar_ep3("*Tabla 3." + t.split("*Tabla 3.")[1]))]


# ---------------------------------------------------------------------------
def punto_c():
    tipos_b3 = entre(P1, "-- RECORD: identificación y ubicación de la tienda", "CASOS_MULTA_ABSURDA NUMBER", True)
    tipos_b3 = sin_sangria(tipos_b3) + "\n);"
    record_b2 = sin_sangria(entre(P1, "-- RECORD: un arriendo de un cliente", "DIAS_TRANSCURRIDOS NUMBER", True)) + "\n);"
    varray = sin_sangria(entre(P1, "-- VARRAY: las 5 bandas", "V_MULTA   T_MONTO := T_MONTO(0, 0, 0, 0, 0);", True))
    clasif = sin_sangria(entre(P1, "-- CLASIFICACIÓN CON VARRAY", "END LOOP;", True))
    reporte = sin_sangria(entre(P1, "FOR I IN 1 .. V_BANDA.COUNT LOOP", "END LOOP;", True))
    pkg_varray = sin_sangria(entre(objeto("PKG_COBRANZA_INVENTARIO", "PACKAGE BODY"),
                                   "TYPE T_UMBRALES", "C_ACCIONES", True))
    t = f"""# C. Tipos de datos compuestos: RECORD y VARRAY

## C.1 Los bloques anónimos de análisis

La primera etapa recorre los datos con tres bloques anónimos. Cada uno contesta una pregunta del negocio, y entre los tres usan todo lo que pide esta parte: tipos compuestos, cursores con y sin parámetros, loops anidados y excepciones. Los tres toman la misma fecha de corte que el resto del proyecto, FN_FECHA_CORTE (14/02/2006 15:16:03, el último arriendo registrado), y cuentan los días como los cobra Sakila, por días de calendario. Por eso sus cifras calzan con las de los objetos almacenados.

| **Bloque** | **Pregunta del negocio** | **Resultado** | **Qué usa** |
|---|---|---|---|
| 1. Pagos sin arriendo | ¿Cuánta plata entró sin que se sepa de qué arriendo viene? | 5 pagos por 9,95 USD | SELECT INTO con agregados |
| 2. Responsabilidad por tienda | ¿Qué tan puntuales son los clientes de cada tienda? | 45,8% de las devoluciones llega tarde (46,3% en la tienda 1 y 45,4% en la 2) | 3 RECORD, cursor sin parámetros, cursor con parámetro, loops anidados, WHEN OTHERS |
| 3. Copias fuera de tienda y riesgo de la multa sin tope | ¿Qué copias siguen fuera, cuánto riesgo tienen y cuándo la multa pasa el valor de la copia? | 183 copias fuera: 182 en plazo y 1 vencida con 171 días, cuya multa ya es 8,1 veces su costo | 3 RECORD, 4 tipos VARRAY, cursor sin parámetros, cursor con parámetro, loops anidados, 3 excepciones de Oracle y 2 propias |

El bloque 3 es el que junta todo. Un loop externo recorre las tiendas y, por cada una, un loop interno recorre sus copias fuera. Cada copia llega en un RECORD, un VARRAY la ubica en una banda de antigüedad y otro RECORD va sumando el resultado de la tienda. Mientras tanto, un bloque anidado avisa con una excepción propia cuando la multa ya pasó el valor de la copia. En C, D y E mostramos cada parte de ese bloque; el código completo está en el script y la salida, en el punto K.2.

![]({IMG_P1}image2.png){{width=5.6in}}

*Figura #. El RECORD entrega el atraso de la copia, el VARRAY(5) la ubica en su banda y otro RECORD suma el resultado por tienda.*

## C.2 RECORD: los datos de una entidad en una sola variable

Un RECORD junta en una variable datos de distinto tipo que pertenecen a lo mismo. Declaramos cada campo con %TYPE, así que si la columna cambia de tipo en la tabla, el RECORD se ajusta sin tocar el código. El bloque 3 declara tres:

{codigo(tipos_b3)}

R_TIENDA lleva el identificador y la ubicación de la sucursal, y pasa del loop externo al interno sin volver a consultar. R_FUGA lleva los ocho datos de una copia que no ha vuelto, tal como los entrega el cursor C_FUGAS: arriendo, cliente, copia, título, costo de reposición, fecha, plazo y días de atraso. Con un solo FETCH queda todo lo necesario para clasificarla y calcular su multa.

R_RESUMEN guarda los seis acumuladores de una tienda, con su identificación y su gerente. Usamos el mismo tipo tres veces: para la tienda en curso (V_RES_TDA), para el total (V_RES_GLOB) y como plantilla vacía para reiniciar el acumulador en cada tienda (V_VACIO). Los acumuladores parten en 0 porque cada campo tiene ese valor por defecto.

El bloque 2 hace lo mismo con la puntualidad de los clientes: R_CLIENTE trae un arriendo con los días que el cliente tuvo la película, y R_RESUMEN_TIENDA suma las devoluciones a tiempo, las tardías y las que siguen fuera.

{codigo(record_b2)}

## C.3 VARRAY: una escala fija que define el negocio

Un VARRAY es una lista ordenada de elementos del mismo tipo, con un tamaño máximo fijo, que se recorre por posición. Lo usamos para la política de cobranza: cinco bandas de antigüedad del atraso, cada una con su umbral, su nombre y la acción que sugerimos. Otros tres VARRAY, en paralelo, suman por banda las copias, el capital y la multa.

{codigo(varray)}

¿Por qué tamaño 5? Porque la política tiene cinco bandas (VIGENTE, RECUPERABLE, DUDOSA, PERDIDA e INCOBRABLE), con umbrales de 0, 30, 90 y 180 días y una última sin límite. Agregar una sexta sería cambiar la política, no agrandar un arreglo. La salida del bloque lo muestra con V_UMBRAL.COUNT y V_UMBRAL.LIMIT.

Para recorrerlo, por cada copia que entrega el cursor un FOR compara el atraso con cada umbral y corta con EXIT en el primero que lo cubre, así cada copia cae en una sola banda. El RECORD entrega el dato, el VARRAY lo clasifica y los acumuladores guardan el resultado, todo en una pasada:

{codigo(clasif)}

Al final, otro FOR recorre el VARRAY para imprimir el reporte por banda:

{codigo(reporte)}

## C.4 Qué ganamos con los tipos compuestos

Sin los VARRAY, clasificar en 5 bandas y sumar 3 cosas por banda habría pedido 15 variables sueltas; con T_MONTO son 3 arreglos que se recorren con un FOR. La regla de negocio queda en un solo lugar: si la gerencia decide que una copia es RECUPERABLE hasta los 45 días y no hasta los 30, se cambia un número en el constructor y no una cadena de IF y ELSIF. Y R_FUGA permite pasar los ocho datos de una copia como un solo parámetro.

En la segunda etapa, las mismas bandas pasaron a PKG_COBRANZA_INVENTARIO como VARRAY privados del body. Quien pide un reporte no ve los umbrales y no puede cambiarlos:

{codigo(pkg_varray)}
"""
    return [("NUEVO", t)]


# ---------------------------------------------------------------------------
def punto_d():
    c_tiendas = sin_sangria(entre(entre(P1, "BLOQUE 3.", None), "-- CURSOR SIN PARÁMETROS", "ORDER BY ST.STORE_ID;", True))
    c_fugas = sin_sangria(entre(P1, "-- CURSOR CON PARÁMETRO: copias sin devolver", "ORDER BY DIAS_ATRASO DESC;", True))
    b3 = entre(P1, "BLOQUE 3.", None)
    externo = sin_sangria(entre(b3, "-- LOOP EXTERNO: recorre las tiendas", "V_RES_TDA.PAIS      := V_TIENDA.PAIS;", True))
    interno = sin_sangria(entre(b3, "-- LOOP INTERNO: recorre las copias no devueltas", "V_MULTA_COPIA := GREATEST", True))
    esqueleto = externo + "\n\n    -- (bloque anidado: gerente de la tienda, punto E)\n\n    " + interno.replace("\n", "\n    ") + \
        "\n\n        -- (clasificación con VARRAY y excepciones, puntos C y E)\n    END LOOP;\n    CLOSE C_FUGAS;\n    -- (resumen de la tienda)\nEND LOOP;\nCLOSE C_TIENDAS;"
    c_clientes_pkg = sin_sangria(entre(objeto("PKG_RESPONSABILIDAD_CLIENTE", "PACKAGE BODY"),
                                       "CURSOR C_CLIENTES(P_TIENDA", "ORDER BY", True))
    t = f"""# D. Cursores con y sin parámetros y loops anidados

## D.1 Por qué usamos cursores explícitos

Un cursor explícito es una consulta con nombre que el programa recorre fila por fila. Lo usamos cuando cada fila necesita un cálculo o una decisión propia que no cabe en un solo SELECT: ubicar una copia en su banda, decidir si un arriendo llegó tarde o detectar cuándo una multa pasa el valor de la copia. En los bloques controlamos cada paso con OPEN, FETCH, EXIT WHEN %NOTFOUND y CLOSE. En los objetos almacenados usamos la forma corta, FOR registro IN cursor LOOP, que abre, recorre y cierra el cursor sola.

La pregunta que ordena los bloques 2 y 3 tiene dos niveles, primero la tienda y después lo que pasa en esa tienda. Por eso combinamos dos cursores.

## D.2 Cursor sin parámetros: las tiendas

C_TIENDAS recorre las sucursales con su ciudad y su país. No depende de nada externo y siempre devuelve lo mismo, así que no necesita parámetros.

{codigo(c_tiendas)}

## D.3 Cursor con parámetro: lo que pasa en cada tienda

C_FUGAS recibe la tienda y devuelve sus copias sin devolver, ya unidas con INVENTORY y FILM y con el atraso calculado contra la fecha de corte. Gracias al parámetro, la consulta se escribe una vez y sirve para cualquier sucursal. Si Sakila abriera una tercera tienda, el código seguiría igual: el loop externo daría una vuelta más.

{codigo(c_fugas)}

## D.4 Dos loops anidados que trabajan a la vez

El cursor externo abre el interno una vez por tienda, con el STORE_ID de la fila en curso. Mientras el loop interno recorre las copias de esa tienda, el externo espera en su fila. Cuando el interno termina y se cierra, el externo pasa a la tienda siguiente y vuelve a abrir C_FUGAS con otro parámetro. Este es el esqueleto del bloque 3:

{codigo(esqueleto)}

El bloque 2 tiene la misma forma, con C_TIENDAS afuera y C_CLIENTES(P_STORE_ID) adentro, que trae todos los arriendos de la tienda con los días que el cliente tuvo la película. Así saca el resumen de cada tienda y el total en un solo recorrido.

| **Criterio** | **C_TIENDAS (sin parámetros)** | **C_FUGAS y C_CLIENTES (con parámetro)** |
|---|---|---|
| Consulta | Une STORE, ADDRESS, CITY y COUNTRY | Unen RENTAL, INVENTORY y FILM y calculan los días con TRUNC |
| Parámetro | Ninguno: siempre devuelve las mismas tiendas | P_STORE_ID: el resultado cambia según la tienda en curso |
| Cuántas veces se abre | Una, en el loop externo | Una por cada tienda, dentro del loop externo |
| Qué entrega | El RECORD R_TIENDA | El RECORD R_FUGA o R_CLIENTE |

## D.5 Qué ganamos con los cursores y los loops anidados

C_FUGAS procesa una copia a la vez, así que en memoria solo vive el RECORD de la fila actual, aunque RENTAL tenga 16.044 filas. El parámetro evita repetir el SQL por sucursal, y cada fila llega ya unida con INVENTORY y FILM, sin consultas extra dentro del loop. Además, el loop externo cierra el resumen de cada tienda y lo suma al total antes de pasar a la siguiente, de modo que salen las dos cosas en un solo recorrido.

## D.6 Cursores dentro de los objetos almacenados

Los objetos de la segunda etapa repiten la idea. PR_REPORTE_TIENDA, de PKG_RESPONSABILIDAD_CLIENTE, declara un cursor con parámetro para recorrer los clientes de una tienda:

{codigo(c_clientes_pkg)}

| **Objeto** | **Cursor** | **Para qué** |
|---|---|---|
| PKG_RESPONSABILIDAD_CLIENTE.PR_REPORTE_TIENDA | C_CLIENTES(P_TIENDA), con parámetro | Recorre los clientes de una tienda con su medalla, su límite y la respuesta de FN_PUEDE_ARRENDAR |
| PKG_COBRANZA_INVENTARIO.PR_REPORTE_FUGA_TIENDA | C_FUERA(p_tienda), con parámetro | Copias fuera de una tienda, ordenadas por banda |
| PKG_COBRANZA_INVENTARIO.PR_REPORTE_FUGA | C_TIENDAS, sin parámetros | Recorre las tiendas y llama al reporte de cada una; el loop externo y el interno quedan en dos procedimientos |
| PKG_COBRANZA_INVENTARIO.PR_REPORTE_RENTABILIDAD | C_COPIAS(p_tienda), con parámetro | Compara cada copia de la tienda con su costo de reposición |
"""
    return [("NUEVO", t)]


# ---------------------------------------------------------------------------
def punto_e():
    b3 = entre(P1, "BLOQUE 3.", None)
    decl = sin_sangria(entre(b3, "-- EXCEPCIONES DEFINIDAS POR EL USUARIO", "E_TIENDA_SIN_FUGAS EXCEPTION;", True))
    gerente = sin_sangria(entre(b3, "-- EXCEPCIONES PREDEFINIDAS: NO_DATA_FOUND", "        END;", True))
    ratio = sin_sangria(entre(b3, "-- BLOQUE ANIDADO: aquí conviven", "            END;", True))
    tienda = sin_sangria(entre(b3, "-- EXCEPCIÓN DEFINIDA POR EL USUARIO A NIVEL DE TIENDA", "        END;", True))
    pkg_body = objeto("PKG_COBRANZA_INVENTARIO", "PACKAGE BODY")
    simula = sin_sangria(entre(pkg_body, "E_DIAS_INVALIDOS   EXCEPTION;", "RAISE_APPLICATION_ERROR(-20203", True))
    sp_med = objeto("SP_MEDALLA_CLIENTE", "PROCEDURE")
    sp_med_exc = sin_sangria(entre(sp_med, "EXCEPTION", "END SP_MEDALLA_CLIENTE;", True))
    act = objeto("SP_ACTUALIZA_MEDALLAS", "PROCEDURE")
    savepoint = sin_sangria(entre(act, "SAVEPOINT SV_ACTUALIZA_MEDALLAS;", "END SP_ACTUALIZA_MEDALLAS;", True))
    t = f"""# E. Control de excepciones

## E.1 Excepciones de Oracle y excepciones propias

Oracle lanza una excepción **predefinida** cuando algo falla técnicamente: un SELECT INTO que no encuentra filas, una división por cero, una fila duplicada. Ya vienen con nombre y no hay que declararlas. Pero a veces la sentencia funciona bien y aun así el resultado rompe una regla del negocio, como una multa que ya vale más que la copia, una tienda sin copias pendientes que no queremos confundir con un error o un pago sin arriendo. Oracle no tiene cómo saberlo, y para eso declaramos y lanzamos nuestras propias excepciones, **definidas por el usuario**.

En el proyecto aparecen de tres maneras:

| **Forma** | **Cuándo la usamos** | **Ejemplos del proyecto** |
|---|---|---|
| Excepción predefinida de Oracle | El motor detecta un problema técnico | NO_DATA_FOUND, TOO_MANY_ROWS, ZERO_DIVIDE |
| Excepción declarada con EXCEPTION y lanzada con RAISE | El bloque detecta una regla del negocio y la maneja ahí mismo | E_MULTA_SUPERA_VALOR, E_TIENDA_SIN_FUGAS, E_DIAS_INVALIDOS |
| RAISE_APPLICATION_ERROR con un código propio (-20000 a -20999) | La regla tiene que llegar a quien llamó, con un mensaje claro | -20101 cliente que no existe, -20301 pago sin arriendo, -20303 cliente que no puede arrendar |

## E.2 Excepciones predefinidas en el proyecto

| **Excepción** | **Cuándo salta** | **Dónde puede pasar** | **Qué hacemos** |
|---|---|---|---|
| NO_DATA_FOUND | Un SELECT INTO no encuentra filas | El gerente de una tienda que quedó sin MANAGER_STAFF_ID (dependencia circular STORE ↔ STAFF); un cliente, una tienda o una copia que no existen | En el bloque 3 anotamos «(sin gerente asignado)» y seguimos; en los objetos lo convertimos en un error -201xx o -202xx con un mensaje de negocio |
| TOO_MANY_ROWS | Un SELECT INTO encuentra más de una fila | La misma consulta del gerente | Anotamos «(más de un gerente registrado)» |
| ZERO_DIVIDE | Se divide por cero | La razón multa / costo de reposición, si una película tuviera costo 0 | Informamos la copia y seguimos con la siguiente |
| OTHERS | Cualquier error que no previmos | Al final de los bloques 2 y 3 | Cerramos los cursores abiertos e informamos SQLERRM y SQLCODE |

Así queda el bloque anidado del gerente, que usa dos predefinidas sin detener el análisis de las otras tiendas:

{codigo(gerente)}

## E.3 Excepciones definidas por el usuario

{codigo(decl)}

**E_MULTA_SUPERA_VALOR** cuida que la multa no pase el valor de reposición de la copia. Oracle no lo detecta solo, porque la división da un número perfectamente válido, por ejemplo 8,1. El bloque calcula la razón y lanza la excepción cuando pasa de 1. En el mismo bloque anidado conviven una predefinida y una propia, y el recorrido sigue con la copia siguiente:

{codigo(ratio)}

Con los datos reales salta una vez, con la copia 6 de ACADEMY DINOSAUR: 171 días de atraso, una multa de 171 USD y un costo de 20,99 USD (punto K.2). Ese caso es el que justifica FN_MULTA_CON_TOPE y el trigger que cobra la multa con tope.

**E_TIENDA_SIN_FUGAS** separa una buena noticia de un error. Si una tienda no tiene copias pendientes, el loop interno simplemente no encuentra filas; para Oracle eso es normal, pero para el negocio merece un mensaje propio y no un resumen lleno de ceros:

{codigo(tienda)}

**E_DIAS_INVALIDOS**, en PKG_COBRANZA_INVENTARIO.PR_SIMULA_PLAZO, rechaza una simulación con días de plazo negativos y la devuelve como error con código a quien llamó:

{codigo(simula)}

## E.4 Errores de negocio con RAISE_APPLICATION_ERROR

Cuando una regla tiene que detener la operación y avisarle a quien llamó, usamos RAISE_APPLICATION_ERROR con un código propio. Cada integrante tomó un rango distinto para no repetir códigos:

| **Código** | **Objeto** | **Regla que cuida** |
|---|---|---|
| -20101 | SP_MEDALLA_CLIENTE | El cliente consultado tiene que existir |
| -20102 | FN_PUEDE_ARRENDAR | El cliente consultado tiene que existir |
| -20103 | PKG_RESPONSABILIDAD_CLIENTE.PR_REPORTE_TIENDA | La tienda tiene que existir |
| -20201 | FN_MULTA_CON_TOPE | La copia tiene que existir |
| -20202 | FN_RENTABILIDAD_COPIA | La copia tiene que existir |
| -20203 | PKG_COBRANZA_INVENTARIO.PR_SIMULA_PLAZO | Los días extra de plazo no pueden ser negativos |
| -20204 | PKG_COBRANZA_INVENTARIO | La tienda tiene que existir |
| -20301 | TRG_VALIDA_PAGO_RENTAL | Todo pago tiene que decir a qué arriendo corresponde |
| -20303 | TRG_VALIDA_ARRIENDO | Solo arrienda un cliente activo, sin atraso y bajo su límite |
| -20304 | TRG_BLOQUEA_BORRADO_RENTAL | Los arriendos no se borran |

SP_MEDALLA_CLIENTE, por ejemplo, convierte el NO_DATA_FOUND técnico en un error que se entiende:

{codigo(sp_med_exc)}

## E.5 Cuándo usar cada una y dónde capturarla

Usamos una predefinida cuando el motor detecta el problema y es algo técnico de la operación. Una definida por el usuario, cuando la sentencia funciona pero el resultado rompe una regla que Oracle no conoce; se declara con EXCEPTION y se lanza con RAISE. Y RAISE_APPLICATION_ERROR cuando esa regla tiene que detener la operación y avisarle a otro programa o al usuario con un código que se pueda capturar.

Dónde capturarla depende del alcance. Si el problema afecta a una fila o a una tienda, lo manejamos en un BEGIN ... EXCEPTION anidado para que el recorrido siga. Si es inesperado y compromete todo el bloque, lo dejamos subir hasta el WHEN OTHERS final, que cierra los cursores e informa el error.

Para no dejar datos a medias, ningún procedimiento ni trigger hace COMMIT ni ROLLBACK. El que escribe abre un SAVEPOINT; si algo falla, vuelve a él y relanza el error con RAISE, y la transacción la cierra quien lo llamó. Así un error a mitad del proceso mensual no deja la mitad de las medallas guardadas:

{codigo(savepoint)}
"""
    return [("NUEVO", t)]


# ---------------------------------------------------------------------------
def punto_f():
    rel = tablas(EP2.seccion("3.4 "))[0]
    t = f"""# F. Evaluación de la implementación de procedimientos, funciones, packages y triggers

## F.1 Qué implementamos y para qué

La segunda etapa convierte los hallazgos en 22 objetos que viven dentro de la base, sin modificar la estructura original de Sakila. Para cada uno elegimos el tipo según lo que tenía que hacer:

| **Tipo** | **Cantidad** | **Qué hace en la solución** | **Por qué ese tipo** |
|---|---|---|---|
| Funciones | 6 sueltas, 2 públicas en packages y 3 privadas | Calculan: fecha de corte, porcentaje a tiempo, si un cliente puede arrendar, multa con tope, rentabilidad de una copia, capital en riesgo, medalla y límite de copias | Devuelven un valor y se pueden usar dentro de un SELECT, de otros programas y de los triggers |
| Procedimientos | 2 sueltos, 7 públicos en packages y 3 privados | Procesan en masa y escriben: la medalla de los 599 clientes con un MERGE, los reportes, la simulación del plazo y los procesos del mes | Modifican datos o imprimen reportes, así que no tiene sentido usarlos en un SELECT |
| Packages | 2, con especificación y cuerpo (4 objetos en USER_OBJECTS) | Agrupan cada área del negocio con una parte pública y otra privada | Esconden los umbrales y las bandas, y el body se puede cambiar sin invalidar a quien los usa |
| Triggers | 6 (3 de fila y 3 de sentencia) | Aplican las reglas solos en el momento del pago, del arriendo, de la devolución o del borrado | La regla se cumple venga de donde venga la operación |
| Tablas y secuencias | 2 y 2 | Guardan la medalla de cada cliente y la auditoría, y numeran la auditoría y los pagos nuevos | Sin tocar las tablas de Sakila |

## F.2 Cómo se conectan: tres situaciones del negocio

Los objetos se llaman entre sí, de modo que cada regla está escrita una sola vez y se aplica cuando corresponde.

**Un arriendo en el mesón.** El INSERT en RENTAL dispara TRG_VALIDA_ARRIENDO. El trigger no repite la regla: le pregunta a FN_PUEDE_ARRENDAR, que revisa si el cliente está activo, si tiene copias vencidas a la fecha de FN_FECHA_CORTE y si está bajo el límite de su medalla, que saca de SP_MEDALLA_CLIENTE y de FN_LIMITE_ARRIENDOS del package. Si la respuesta no es SI, el trigger rechaza el arriendo con el error -20303 y el motivo. TRG_AUDITA_RENTAL deja anotada la operación.

**Una devolución.** El UPDATE de RETURN_DATE dispara TRG_TOPE_MULTA_DEVOLUCION, que llama a FN_MULTA_CON_TOPE y, si hay multa, inserta el pago con SEQ_PAYMENT_ID. Ese INSERT dispara a su vez TRG_VALIDA_PAGO_RENTAL, que revisa que el pago traiga su arriendo, y TRG_AUDITA_PAYMENT. Con un solo UPDATE corren cuatro triggers, y ninguno repite lo que hace otro.

**El cierre del mes.** PKG_RESPONSABILIDAD_CLIENTE.PR_PROCESO_MENSUAL llama a SP_ACTUALIZA_MEDALLAS, que calcula con FN_MEDALLA y FN_PORCENTAJE_EN_PLAZO la medalla de los 599 clientes y la guarda en CLIENTE_MEDALLA con un MERGE. PKG_COBRANZA_INVENTARIO le entrega a la gerencia financiera las copias fuera por banda de atraso, la rentabilidad del inventario y la simulación del plazo, con FN_MULTA_CON_TOPE, FN_RENTABILIDAD_COPIA y FN_CAPITAL_EN_RIESGO.

![]({IMG_EP2}image6.png){{width=6in}}

*Figura #. Qué dispara cada evento y a quién llama cada trigger.*

![]({IMG_EP2}image7.png){{width=6in}}

*Figura #. Qué funciones y procedimientos usa cada package.*

*Tabla #. Relación entre los packages y los procedimientos y funciones sueltos.*

{rel}
## F.3 Lo que gana la solución

Las reglas ya no dependen de que alguien corra un bloque o se acuerde de validar: viven en la base y se cumplen igual si la operación viene de SQL Developer, de un script o de otra aplicación. Además cada regla está en un solo lugar. El tope de la multa existe solo en FN_MULTA_CON_TOPE, y lo usan el package de cobranza y el trigger de devolución; quién puede arrendar se decide solo en FN_PUEDE_ARRENDAR, que usan el mesón, el reporte por tienda y el trigger de arriendo.

La gerencia, por su parte, puede ver cuánto cuesta cada política antes de aplicarla: alargar el plazo en 3 días baja los atrasos de 45,8% a 14,0%, pero deja de cobrar 16.410 USD en multas. Y la instalación se puede comprobar: el script consolidado instala los 22 objetos en 31 segundos sobre un esquema recién creado, sin errores de compilación, y revisa las 33 cifras (punto K.1).

## F.4 Lo que asume y sus límites

El rendimiento nos obligó a corregir. La primera versión del proceso mensual tardaba **2 minutos y 41 segundos**, porque cada llamada recalculaba las tasas de los 16.044 arriendos. Al guardar ese cálculo en la caché de resultados de Oracle (RESULT_CACHE) bajó a **unos 2 segundos**. El script también recolecta las estadísticas del esquema, que la instalación de Sakila no calcula.

Hay una limitación conocida con la tabla mutante. Un INSERT ... SELECT sobre RENTAL hace que TRG_VALIDA_ARRIENDO llame a FN_PUEDE_ARRENDAR, que lee RENTAL mientras se modifica, y Oracle responde ORA-04091. Por eso los arriendos se registran de a uno, como en el mesón; la solución sería un trigger compuesto.

Los triggers, además, trabajan escondidos: quien escribe un UPDATE no ve los cuatro que corren detrás. Lo compensamos con una cabecera de comentario en cada objeto y con la auditoría, que registra quién hizo cada orden y cuándo, aunque no qué filas cambió ni sus valores anteriores. Por último, los cortes de medalla, los límites de copias y las bandas de atraso se calibraron con datos de 2005 y 2006 y habrá que revisarlos. Por eso quedaron privados en los packages, donde se cambian sin tocar a quien los usa.
"""
    return [("NUEVO", t)]
