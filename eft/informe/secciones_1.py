"""Portada, índice y puntos A a F del informe."""
import re
from lib import Md, sub, etiqueta, prosa, codigo, objeto, entre, sin_sangria, P1, limpiar

MD = "/tmp/claude-0/s/348288290228/scratchpad/md/"
EP2 = Md(__import__("pathlib").Path(MD + "EP2.md"), "EP2")
EP3 = Md(__import__("pathlib").Path(MD + "EP3.md"), "EP3")
IMG_P1 = MD + "media_P1/media/"
IMG_EP2 = MD + "media_EP2/media/"
IMG_EP3 = MD + "media_EP3/media/"
CAP = "/home/user/Sakila-Proye/eft/capturas/img/"


def tablas(texto: str):
    """Tablas grid de un fragmento de Markdown, en orden."""
    return re.findall(r"(?:^\+[-+:=]+\+\n(?:^[|+].*\n?)+)", texto + "\n", flags=re.M)


def portada():
    return [("NUEVO", "[[PORTADA]]\n\n[[INDICE]]")]


# ---------------------------------------------------------------------------
def punto_a():
    t = """# A. Contexto del negocio

## A.1 Sakila, un videoclub que registra todo pero no controla nada

Sakila es una cadena de arriendo de películas con dos tiendas: Lethbridge, en Canadá, y Woodridge, en Australia. Entre el 24/05/2005 y el 14/02/2006 registró **16.044 arriendos y 16.049 pagos** de **599 clientes**, sobre un catálogo de **1.000 películas** y **4.581 copias físicas**. Cada película define su plazo de arriendo (de 3 a 7 días), su tarifa y su costo de reposición, y si el cliente devuelve tarde Sakila le cobra 1 USD por cada día de calendario de atraso.

La base de datos guarda cada arriendo, cada pago y cada copia, pero no aplica ninguna regla del negocio. Acepta pagos que no dicen a qué arriendo corresponden, deja arrendar a clientes inactivos o con copias vencidas en casa, cobra multas sin tope que pueden valer más que la propia película y no deja registro de quién cambia los datos. Cuatro cifras muestran lo que eso le cuesta al negocio:

-   **El 30% del ingreso son multas:** 20.192 de los 67.417 USD (H4). La multa no es solo un castigo: es una palanca de ingreso que hay que administrar.
-   **El 45,8% de las devoluciones llega tarde** (H3), y 490 clientes hicieron 1.709 arriendos teniendo otra copia vencida en casa (H5). Nada les impidió llevarse otra.
-   **3.331 de las 4.581 copias todavía no recuperan su costo de reposición**, con una brecha de 35.009 USD (H7). Es capital inmovilizado que ningún reporte muestra.
-   **5 pagos no tienen arriendo asociado** (H1) y la única copia vencida acumula 171 días de atraso: sin tope, su multa (171 USD) vale 8 veces la copia (20,99 USD) (H9).

## A.2 Objetivo del proyecto y cómo evolucionó

El objetivo del proyecto semestral es construir una solución integral que convierta esos datos en control y en información para decidir. Lo desarrollamos en tres etapas sobre la misma empresa:

| **Etapa** | **Qué hicimos** | **Tecnología** |
|---|---|---|
| 1. Análisis | Recorrimos los datos con bloques anónimos que usan RECORD, VARRAY, cursores con y sin parámetros y excepciones, y encontramos los problemas que se cuantifican como H1 a H10. | Oracle 21c XE, PL/SQL |
| 2. Control | Convertimos cada hallazgo en un objeto que vive dentro de la base: 8 funciones y procedimientos, 2 packages con 9 miembros públicos y 6 triggers, más 2 tablas y 2 secuencias. Sin modificar la estructura original de Sakila. | Oracle 21c XE, PL/SQL |
| 3. Migración | Sakila lleva su información a una base de documentos para leer cada entidad completa sin JOIN y para que el catálogo crezca sin cambiar el esquema. Partimos del mapeo automático que entregó el curso, lo corregimos, lo verificamos contra Oracle y lo manipulamos con operaciones CRUD. | MongoDB 9.0.8, mongosh |

Oracle sigue siendo la **fuente de verdad** de las transacciones y de las reglas (multas, bloqueos, auditoría), y MongoDB guarda el mismo negocio con un modelo de documentos pensado para las lecturas del mesón y del catálogo. Cada cifra de MongoDB se verificó contra Oracle.

## A.3 Objetivos de negocio y cómo los cumple la solución

| **Objetivo de negocio** | **Cómo lo cumple la solución** | **Objetos** |
|---|---|---|
| Que nadie arriende si está inactivo, atrasado o sobre su límite | Una función responde SI o el motivo del bloqueo, y un trigger la vuelve obligatoria en cada arriendo. Hoy 583 de 599 clientes pueden arrendar; 15 quedan bloqueados por inactivos y 1 por atraso. | FN_PUEDE_ARRENDAR, TRG_VALIDA_ARRIENDO |
| Premiar al cliente puntual en vez de solo multar | Medalla ORO, PLATA o BRONCE según el porcentaje de devoluciones en plazo, con un límite de copias por medalla: 78 ORO, 347 PLATA y 174 BRONCE. | PKG_RESPONSABILIDAD_CLIENTE, SP_ACTUALIZA_MEDALLAS |
| Que la multa nunca supere el valor de la copia | La multa se calcula con tope en el costo de reposición y se cobra sola al registrar la devolución. | FN_MULTA_CON_TOPE, TRG_TOPE_MULTA_DEVOLUCION |
| Que todo pago corresponda a un arriendo y que no se pierdan pagos | Se rechaza el pago sin RENTAL_ID y se bloquea el borrado de arriendos. | TRG_VALIDA_PAGO_RENTAL, TRG_BLOQUEA_BORRADO_RENTAL |
| Saber quién cambió qué | Una línea de auditoría por cada operación sobre arriendos y pagos. | TRG_AUDITA_RENTAL, TRG_AUDITA_PAYMENT |
| Que la gerencia decida con cifras | Reportes de copias fuera por banda de atraso, rentabilidad del inventario y simulación del plazo: con 3 días más de plazo los atrasos bajan de 45,8% a 14,0%, pero se dejan de cobrar 16.410 USD. | PKG_COBRANZA_INVENTARIO |
| Leer la ficha de un cliente o de una película en una sola consulta | Modelo de 7 colecciones con los arriendos y pagos dentro del cliente, y el reparto dentro de la película. | MongoDB: customer, film, store y catálogos |

## A.4 Alcance

-   **Incluido.** Los bloques anónimos de análisis; los objetos almacenados con sus pruebas; el script Oracle consolidado, que se instala de una sola vez sobre el esquema del curso; el modelo de documentos con sus 7 colecciones; las correcciones del mapeo automático, y las operaciones CRUD, incluido un flujo de negocio completo en el mesón.
-   **Fuera del alcance.** Modificar las tablas o restricciones originales de Sakila, una interfaz gráfica para el usuario final y la sincronización automática entre Oracle y MongoDB. Todo se ejecuta desde SQL Developer o sqlplus y desde mongosh.

## A.5 Tecnologías utilizadas

| **Tecnología** | **Versión** | **Uso en el proyecto** |
|---|---|---|
| Oracle Database | 21c XE | Motor relacional: esquema SAKILA_BDY1103 con los scripts 1 a 4 del curso |
| PL/SQL | 21c | Bloques anónimos, funciones, procedimientos, packages y triggers |
| SQL Developer y sqlplus | 21c | Ejecución de los scripts y de las pruebas |
| MongoDB Server | 9.0.8 | Motor de documentos donde vive la base sakila |
| mongosh | 2.14.1 | Consola de MongoDB: ejecuta las operaciones MQL del proyecto |
| MongoDB Database Tools | 100.20.1 | mongoimport para cargar los 4 JSON del mapeo automático |
| MongoDB Compass | 1.53.3 | Revisión visual de documentos e índices |
| Git y GitHub | — | Repositorio Sakila-Proye: una rama por integrante y revisión antes de unir |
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
Además del volumen, importa la calidad del modelo. Al analizarlo encontramos cuatro problemas que condicionan la solución. No los corregimos en las tablas, porque el proyecto no modifica la estructura original de Sakila, pero los objetos y el modelo de documentos los resuelven:

| **Problema del modelo** | **Qué implica** | **Cómo lo resolvemos** |
|---|---|---|
| FILM.SPECIAL_FEATURES guarda una lista en un texto (1FN) | No se puede filtrar sin LIKE ni contar películas por característica | En MongoDB pasa a ser un arreglo (specialFeatures) |
| PAYMENT.CUSTOMER_ID depende del arriendo (3FN) y RENTAL_ID acepta nulos | Un pago puede quedar sin arriendo o a nombre de otro cliente: hay 5 (H1) | TRG_VALIDA_PAGO_RENTAL; en MongoDB el pago vive dentro de su arriendo |
| Dependencia circular STORE ↔ STAFF, ambas NOT NULL | No se puede crear la primera tienda ni su primer empleado sin violar una FK | El bloque 3 tolera una tienda sin gerente (NO_DATA_FOUND); en MongoDB el encargado vive dentro de la tienda |
| FK_PAYMENT_RENTAL es ON DELETE SET NULL (H2) | Borrar un arriendo deja sus pagos huérfanos | TRG_BLOQUEA_BORRADO_RENTAL |

![]({IMG_P1}image5.png){{width=6.2in}}

*Figura #. Modelo relacional de Sakila en el esquema SAKILA_BDY1103.*

## B.2 Hallazgos: lo que dicen los datos

Cada objeto de la solución responde a un hallazgo medido en Oracle. Las cifras se comprueban con una consulta que compara 33 datos contra lo esperado (punto K.1), y todas dan OK:

| **Hallazgo** | **Dato verificado en Oracle** | **Qué significa para el negocio** |
|---|---|---|
| H1 | 5 de 16.049 pagos sin RENTAL_ID (9,95 USD) | Dinero que no se puede asociar a ninguna copia |
| H2 | FK_PAYMENT_RENTAL es ON DELETE SET NULL | Borrar un arriendo crea más pagos huérfanos |
| H3 | 45,8% de las devoluciones llega tarde: 66,9% con plazo de 3 días y 23,3% con plazo de 7 | El atraso depende más del plazo de la película que del cliente |
| H4 | Las multas son 20.192 de 67.417 USD (30% del ingreso) | La multa es ingreso: cambiarla tiene costo |
| H5 | 490 clientes hicieron 1.709 arriendos con otra copia vencida en casa | Se presta a quien ya debe |
| H6 | 15 clientes inactivos registran 404 arriendos | Arriendan clientes que no deberían |
| H7 | 3.331 de 4.581 copias no recuperan su costo; brecha de 35.009 USD | Capital inmovilizado |
| H8 | 42 de 1.000 películas no tienen ninguna copia | Catálogo que no se puede arrendar |
| H9 | 1 copia vencida con 171 días de atraso sobre un costo de 20,99 USD | Sin tope, la multa vale 8 veces la copia |
| H10 | 15 de 16 tablas guardan solo LAST_UPDATE; ninguna guarda usuario ni operación | No se sabe quién cambia los datos |

## B.3 Información que se necesita generar

*Tabla #. Información de salida en Oracle.*

{salida_ep2}
## B.4 Datos de entrada para MongoDB

Para la etapa de migración, el curso entregó cuatro JSON generados por un mapeo automático desde Oracle. Cada archivo es un arreglo de documentos y se importa con mongoimport \\--jsonArray (punto N.1).

*Tabla 3. Datos de entrada.*

{t3}
Antes de corregir, comparamos una por una las 15 tablas de Oracle con datos contra los JSON: conteos, ids, columnas, montos y fechas. Estas fueron las diferencias, y el punto N corrige cada una.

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

La primera etapa del proyecto recorre los datos con tres bloques anónimos. Cada uno responde una pregunta del negocio y en conjunto usan todos los elementos de esta parte: tipos compuestos, cursores con y sin parámetros, loops anidados y excepciones. Los tres usan la misma fecha de corte que el resto del proyecto, FN_FECHA_CORTE (14/02/2006 15:16:03, el último arriendo registrado), y cuentan los días como los cobra Sakila, por días de calendario. Así sus cifras calzan con las de los objetos almacenados.

| **Bloque** | **Pregunta de negocio** | **Resultado** | **Elementos que usa** |
|---|---|---|---|
| 1. Pagos sin arriendo | ¿Cuánto dinero entró sin que se sepa de qué arriendo viene? | 5 pagos por 9,95 USD | SELECT INTO con agregados |
| 2. Responsabilidad por tienda | ¿Qué tan puntuales son los clientes de cada tienda? | 45,8% de las devoluciones llega tarde (46,3% en la tienda 1 y 45,4% en la 2) | 3 RECORD, cursor sin parámetros, cursor con parámetro, loops anidados, WHEN OTHERS |
| 3. Copias fuera de tienda y riesgo de la multa sin tope | ¿Qué copias siguen fuera, cuál es su riesgo y cuándo la multa supera el valor de la copia? | 183 copias fuera: 182 en plazo y 1 vencida con 171 días, cuya multa ya es 8,1 veces su costo | 3 RECORD, 4 tipos VARRAY, cursor sin parámetros, cursor con parámetro, loops anidados, 3 excepciones predefinidas y 2 definidas por el usuario |

El bloque 3 es el más completo: un loop externo recorre las tiendas y, por cada una, un loop interno recorre sus copias fuera. Cada copia llega en un RECORD, un VARRAY la clasifica en una banda de antigüedad y otro RECORD acumula el resultado de la tienda. Mientras tanto, un bloque anidado detecta con una excepción propia cuándo la multa ya supera el valor de la copia. Los puntos C, D y E muestran cada parte de este bloque; su código completo está en el script consolidado y su salida, en el punto K.2.

![]({IMG_P1}image2.png){{width=5.6in}}

*Figura #. El RECORD entrega el atraso de la copia, el VARRAY(5) lo clasifica en su banda y otro RECORD acumula el resultado por tienda.*

## C.2 RECORD: una ficha con los datos de una entidad

Un RECORD agrupa en una sola variable datos de distinto tipo que pertenecen a una misma entidad. Declaramos cada campo con %TYPE, así que si cambia el tipo de una columna en la tabla, el RECORD lo sigue sin tocar el código. El bloque 3 declara tres:

{codigo(tipos_b3)}

-   **R_TIENDA** agrupa el identificador y la ubicación de cada sucursal. Viaja del loop externo al interno sin repetir consultas.
-   **R_FUGA** agrupa los ocho datos de una copia que no ha vuelto, tal como los entrega el cursor C_FUGAS: arriendo, cliente, copia, título, costo de reposición, fecha, plazo y días de atraso. Con un solo FETCH queda todo lo necesario para clasificarla y calcular su multa.
-   **R_RESUMEN** agrupa los seis acumuladores de una tienda junto con su identificación y gerente. El mismo tipo se usa tres veces: para la tienda en curso (V_RES_TDA), para el total (V_RES_GLOB) y como plantilla en blanco para reiniciar el acumulador en cada tienda (V_VACIO). Los acumuladores parten en 0 gracias al valor por defecto de cada campo.

El bloque 2 usa el mismo patrón para resumir la responsabilidad de los clientes: R_CLIENTE trae un arriendo con los días que el cliente tuvo la película, y R_RESUMEN_TIENDA acumula entregas en plazo, tardías y sin devolver.

{codigo(record_b2)}

## C.3 VARRAY: una escala fija definida por el negocio

Un VARRAY es una lista ordenada de elementos del mismo tipo, con un tamaño máximo fijo, que se recorre por posición. Lo usamos para la política de cobranza: cinco bandas de antigüedad del atraso, cada una con su umbral, su nombre y su acción sugerida. Además, tres VARRAY paralelos acumulan por banda las copias, el capital y la multa.

{codigo(varray)}

**Por qué tamaño 5.** El límite no es técnico: lo fija la política del negocio, que define cinco bandas (VIGENTE, RECUPERABLE, DUDOSA, PERDIDA e INCOBRABLE) con umbrales de 0, 30, 90, 180 días y sin límite. Agregar una sexta banda es cambiar la política, no ampliar un arreglo, y la salida del bloque lo deja a la vista con V_UMBRAL.COUNT y V_UMBRAL.LIMIT.

**Cómo se recorre.** Por cada copia que entrega el cursor, un FOR sobre el VARRAY compara el atraso con cada umbral y se detiene con EXIT en el primero que lo cubre, así que las bandas son excluyentes. El RECORD entrega el dato, el VARRAY lo clasifica y los acumuladores guardan el resultado, todo en una sola pasada:

{codigo(clasif)}

Al final, otro FOR recorre el VARRAY para imprimir el reporte por banda:

{codigo(reporte)}

## C.4 Qué aportan los tipos compuestos

-   **Menos variables sueltas.** Clasificar en 5 bandas y acumular 3 métricas por banda habría exigido 15 variables independientes. Con T_MONTO son 3 arreglos que se recorren con un FOR.
-   **La regla de negocio queda en un solo lugar.** Si la gerencia decide que una copia es RECUPERABLE hasta los 45 días y no hasta los 30, se cambia un literal en el constructor, no una cadena de IF y ELSIF.
-   **Estructuras completas entre módulos.** R_FUGA transporta los ocho datos de una copia en una sola variable, listos para pasarse como parámetro.
-   **De bloque a objeto almacenado.** En la segunda etapa, las mismas bandas pasaron a PKG_COBRANZA_INVENTARIO como VARRAY privados del body. Quien pide un reporte no ve ni puede cambiar los umbrales:

{codigo(pkg_varray)}
"""
    return [("NUEVO", t)]


# ---------------------------------------------------------------------------
def punto_d():
    c_tiendas = sin_sangria(entre(entre(P1, "BLOQUE 3.", None), "-- CURSOR SIN PARÁMETROS", "ORDER BY ST.STORE_ID;", True))
    c_fugas = sin_sangria(entre(P1, "-- CURSOR CON PARÁMETRO: copias no devueltas", "ORDER BY DIAS_ATRASO DESC;", True))
    b3 = entre(P1, "BLOQUE 3.", None)
    externo = sin_sangria(entre(b3, "-- LOOP EXTERNO: recorre las tiendas", "V_RES_TDA.PAIS      := V_TIENDA.PAIS;", True))
    interno = sin_sangria(entre(b3, "-- LOOP INTERNO: recorre las copias no devueltas", "V_MULTA_COPIA := GREATEST", True))
    esqueleto = externo + "\n\n    -- (bloque anidado: gerente de la tienda, punto E)\n\n    " + interno.replace("\n", "\n    ") + \
        "\n\n        -- (clasificación con VARRAY y excepciones, puntos C y E)\n    END LOOP;\n    CLOSE C_FUGAS;\n    -- (resumen de la tienda)\nEND LOOP;\nCLOSE C_TIENDAS;"
    c_clientes_pkg = sin_sangria(entre(objeto("PKG_RESPONSABILIDAD_CLIENTE", "PACKAGE BODY"),
                                       "CURSOR C_CLIENTES(P_TIENDA", "ORDER BY", True))
    t = f"""# D. Cursores con y sin parámetros y loops anidados

## D.1 Por qué usamos cursores explícitos

Un cursor explícito es una consulta con nombre que el programa recorre fila por fila. Lo usamos cuando cada fila necesita un cálculo o una decisión propia que no cabe en un solo SELECT: clasificar una copia por banda, decidir si un arriendo llegó tarde o detectar cuándo una multa supera el valor de la copia. Con OPEN, FETCH, EXIT WHEN %NOTFOUND y CLOSE controlamos cada fase, y en los objetos almacenados usamos la forma corta FOR registro IN cursor LOOP, que abre, recorre y cierra solo.

La pregunta de negocio que ordena los bloques 2 y 3 tiene dos niveles: primero la tienda y después el detalle de esa tienda. Por eso combinamos dos cursores.

## D.2 Cursor sin parámetros: el maestro

C_TIENDAS recorre las sucursales con su ciudad y su país. No depende de ningún valor externo: siempre devuelve lo mismo, sin importar cuándo se abra, y por eso no lleva parámetros.

{codigo(c_tiendas)}

## D.3 Cursor con parámetros: el detalle de cada tienda

C_FUGAS recibe la tienda como parámetro y devuelve sus copias sin devolver, ya unidas con INVENTORY y FILM y con el atraso calculado contra la fecha de corte. El parámetro permite declarar la consulta una sola vez y reutilizarla para cada sucursal: si Sakila abre una tercera tienda, el código no cambia, el loop externo da una vuelta más.

{codigo(c_fugas)}

## D.4 Loops anidados trabajando en forma simultánea

El cursor externo abre el interno una vez por cada tienda, con el STORE_ID de la fila en curso. Mientras el loop interno recorre las copias de esa tienda, el externo queda detenido en su fila; al cerrarse el interno, el externo avanza a la siguiente tienda y vuelve a abrir C_FUGAS con otro parámetro. Este es el esqueleto del bloque 3:

{codigo(esqueleto)}

El bloque 2 tiene la misma estructura con otro detalle: C_TIENDAS afuera y C_CLIENTES(P_STORE_ID) adentro, que trae todos los arriendos de la tienda con los días que el cliente tuvo la película. Así obtiene el resumen por tienda y el total en un solo recorrido.

| **Criterio** | **C_TIENDAS (sin parámetros)** | **C_FUGAS y C_CLIENTES (con parámetro)** |
|---|---|---|
| Consulta | Une STORE, ADDRESS, CITY y COUNTRY | Unen RENTAL, INVENTORY y FILM, y calculan días con TRUNC sobre las fechas |
| Parámetro | Ninguno: devuelve siempre las mismas tiendas | P_STORE_ID: el resultado cambia según la tienda en curso |
| Cuántas veces se abre | Una vez, en el loop externo | Una vez por cada tienda, dentro del loop externo |
| Qué entrega | El RECORD R_TIENDA | El RECORD R_FUGA o R_CLIENTE |

## D.5 Qué ganamos con cursores y loops anidados

-   **Fila por fila y con poca memoria.** C_FUGAS procesa una copia a la vez; solo el RECORD de la fila actual vive en memoria, aunque RENTAL tenga 16.044 filas.
-   **Una consulta, varias tiendas.** El parámetro evita duplicar el SQL por sucursal.
-   **Varias tablas en un solo FETCH.** Cada fila llega ya unida con INVENTORY y FILM, sin consultas extra dentro del loop.
-   **Resultados por tienda y totales a la vez.** El loop externo cierra el resumen de cada tienda y lo suma al global antes de pasar a la siguiente.

## D.6 Cursores dentro de los objetos almacenados

Los objetos de la segunda etapa reutilizan el mismo patrón. Por ejemplo, PR_REPORTE_TIENDA de PKG_RESPONSABILIDAD_CLIENTE declara un cursor con parámetro para recorrer los clientes de una tienda:

{codigo(c_clientes_pkg)}

| **Objeto** | **Cursor** | **Para qué** |
|---|---|---|
| PKG_RESPONSABILIDAD_CLIENTE.PR_REPORTE_TIENDA | C_CLIENTES(P_TIENDA), con parámetro | Recorre los clientes de una tienda con su medalla, límite y respuesta de FN_PUEDE_ARRENDAR |
| PKG_COBRANZA_INVENTARIO.PR_REPORTE_FUGA_TIENDA | C_FUERA(p_tienda), con parámetro | Copias fuera de una tienda, clasificadas por banda |
| PKG_COBRANZA_INVENTARIO.PR_REPORTE_FUGA | C_TIENDAS, sin parámetros | Recorre las tiendas y llama al reporte de cada una: loop externo y loop interno en dos procedimientos |
| PKG_COBRANZA_INVENTARIO.PR_REPORTE_RENTABILIDAD | C_COPIAS(p_tienda), con parámetro | Mide cada copia de la tienda contra su costo de reposición |
"""
    return [("NUEVO", t)]


# ---------------------------------------------------------------------------
def punto_e():
    b3 = entre(P1, "BLOQUE 3.", None)
    decl = sin_sangria(entre(b3, "-- EXCEPCIONES DEFINIDAS POR EL USUARIO", "E_TIENDA_SIN_FUGAS EXCEPTION;", True))
    gerente = sin_sangria(entre(b3, "-- EXCEPCIONES PREDEFINIDAS: NO_DATA_FOUND", "        END;", True))
    ratio = sin_sangria(entre(b3, "-- BLOQUE ANIDADO: conviven", "            END;", True))
    tienda = sin_sangria(entre(b3, "-- EXCEPCIÓN DEFINIDA POR EL USUARIO A NIVEL DE TIENDA", "        END;", True))
    red = sin_sangria(entre(b3, "-- RED DE SEGURIDAD DEL BLOQUE COMPLETO", "END;", True))
    pkg_body = objeto("PKG_COBRANZA_INVENTARIO", "PACKAGE BODY")
    simula = sin_sangria(entre(pkg_body, "E_DIAS_INVALIDOS   EXCEPTION;", "RAISE_APPLICATION_ERROR(-20203", True))
    sp_med = objeto("SP_MEDALLA_CLIENTE", "PROCEDURE")
    sp_med_exc = sin_sangria(entre(sp_med, "EXCEPTION", "END SP_MEDALLA_CLIENTE;", True))
    act = objeto("SP_ACTUALIZA_MEDALLAS", "PROCEDURE")
    savepoint = sin_sangria(entre(act, "SAVEPOINT SV_ACTUALIZA_MEDALLAS;", "END SP_ACTUALIZA_MEDALLAS;", True))
    t = f"""# E. Control de excepciones

## E.1 Excepciones predefinidas y definidas por el usuario

Oracle lanza una excepción **predefinida** cuando algo falla técnicamente: un SELECT INTO que no encuentra filas, una división por cero, una fila duplicada. Ya traen nombre y no hay que declararlas. Pero hay situaciones en que la sentencia funciona perfectamente y aun así el resultado viola una regla del negocio: una multa que ya vale más que la copia, una tienda sin copias pendientes que no debe confundirse con un error, un pago sin arriendo. Oracle no tiene cómo saberlo. Ahí corresponde una excepción **definida por el usuario**, que declaramos y lanzamos nosotros.

En el proyecto usamos tres formas:

| **Forma** | **Cuándo la usamos** | **Ejemplos del proyecto** |
|---|---|---|
| Excepción predefinida de Oracle | El motor detecta una condición técnica | NO_DATA_FOUND, TOO_MANY_ROWS, ZERO_DIVIDE |
| Excepción declarada con EXCEPTION y RAISE | Una regla del negocio que el propio bloque detecta y maneja | E_MULTA_SUPERA_VALOR, E_TIENDA_SIN_FUGAS, E_DIAS_INVALIDOS |
| RAISE_APPLICATION_ERROR con código propio (-20000 a -20999) | Una regla del negocio que debe llegar a quien llamó, con un mensaje claro | -20101 cliente inexistente, -20301 pago sin arriendo, -20303 cliente que no puede arrendar |

## E.2 Excepciones predefinidas en el proyecto

| **Excepción** | **Se dispara cuando** | **Dónde puede ocurrir** | **Tratamiento** |
|---|---|---|---|
| NO_DATA_FOUND | Un SELECT INTO no encuentra filas | Gerente de una tienda que quedó sin MANAGER_STAFF_ID (dependencia circular STORE ↔ STAFF); cliente, tienda o copia que no existen en los objetos almacenados | En el bloque 3 se asigna «(sin gerente asignado)» y el análisis sigue; en los objetos se convierte en un error -201xx o -202xx con mensaje de negocio |
| TOO_MANY_ROWS | Un SELECT INTO encuentra más de una fila | La misma consulta del gerente | Se informa «(más de un gerente registrado)» |
| ZERO_DIVIDE | Se divide por cero | Razón multa / costo de reposición si una película tuviera costo 0 | Se informa la copia y el recorrido continúa |
| OTHERS | Cualquier error no previsto | Red de seguridad al final de los bloques 2 y 3 | Cierra los cursores abiertos e informa SQLERRM y SQLCODE |

El bloque anidado del gerente muestra el uso de dos predefinidas sin detener el análisis de las demás tiendas:

{codigo(gerente)}

## E.3 Excepciones definidas por el usuario

{codigo(decl)}

**E_MULTA_SUPERA_VALOR** protege la regla de que la multa no debería superar el valor de reposición de la copia. Oracle no la detecta solo: la división da un número válido, por ejemplo 8,1. El bloque calcula la razón y lanza la excepción cuando pasa de 1. En el mismo bloque anidado conviven una predefinida y una propia, y el recorrido sigue con la copia siguiente:

{codigo(ratio)}

Con los datos reales se dispara una vez: la copia 6 de ACADEMY DINOSAUR, con 171 días de atraso, tiene una multa de 171 USD sobre un costo de 20,99 USD (punto K.2). Ese caso es el que justifica FN_MULTA_CON_TOPE y el trigger que cobra la multa con tope.

**E_TIENDA_SIN_FUGAS** distingue una buena noticia de un error. Si una tienda no tiene copias pendientes, el loop interno simplemente no encuentra filas, lo que para Oracle es normal; para el negocio merece un mensaje propio y no un resumen de puros ceros:

{codigo(tienda)}

**E_DIAS_INVALIDOS**, en PKG_COBRANZA_INVENTARIO.PR_SIMULA_PLAZO, rechaza una simulación con días de plazo negativos y la convierte en un error con código para quien llamó:

{codigo(simula)}

## E.4 Errores de negocio con RAISE_APPLICATION_ERROR

Cuando una regla tiene que detener la operación y llegar a quien llamó, usamos RAISE_APPLICATION_ERROR con un código propio. Cada integrante reservó un rango para no repetir códigos:

| **Código** | **Objeto** | **Regla que protege** |
|---|---|---|
| -20101 | SP_MEDALLA_CLIENTE | El cliente consultado debe existir |
| -20102 | FN_PUEDE_ARRENDAR | El cliente consultado debe existir |
| -20103 | PKG_RESPONSABILIDAD_CLIENTE.PR_REPORTE_TIENDA | La tienda debe existir |
| -20201 | FN_MULTA_CON_TOPE | La copia debe existir |
| -20202 | FN_RENTABILIDAD_COPIA | La copia debe existir |
| -20203 | PKG_COBRANZA_INVENTARIO.PR_SIMULA_PLAZO | Los días extra de plazo no pueden ser negativos |
| -20204 | PKG_COBRANZA_INVENTARIO | La tienda debe existir |
| -20301 | TRG_VALIDA_PAGO_RENTAL | Todo pago debe indicar su arriendo |
| -20303 | TRG_VALIDA_ARRIENDO | Solo arrienda un cliente activo, sin atraso y bajo su límite |
| -20304 | TRG_BLOQUEA_BORRADO_RENTAL | No se borran arriendos |

Por ejemplo, SP_MEDALLA_CLIENTE convierte el NO_DATA_FOUND técnico en un error de negocio legible:

{codigo(sp_med_exc)}

## E.5 Criterio: cuándo usar cada una y dónde capturarla

-   **Predefinida** cuando el error lo detecta el motor y corresponde a una condición técnica de la operación.
-   **Definida por el usuario** cuando la sentencia funciona sin error técnico pero el resultado viola una regla del negocio que Oracle no conoce. Se declara con EXCEPTION y se lanza con RAISE.
-   **RAISE_APPLICATION_ERROR** cuando esa regla debe detener la operación y avisar a otro programa o al usuario, con un código y un mensaje que se puedan capturar.
-   **Dónde se captura.** Si el problema afecta a una fila o a una tienda, se maneja en un BEGIN ... EXCEPTION anidado para que el recorrido siga; si es inesperado y compromete todo el bloque, se deja subir hasta el WHEN OTHERS final, que cierra los cursores e informa el error.
-   **Integridad de los datos.** Ningún procedimiento ni trigger hace COMMIT ni ROLLBACK. El que escribe abre un SAVEPOINT; si falla, vuelve a él y relanza el error con RAISE, y la transacción la cierra quien llamó. Así un error a mitad del proceso mensual no deja medallas a medio guardar:

{codigo(savepoint)}
"""
    return [("NUEVO", t)]


# ---------------------------------------------------------------------------
def punto_f():
    rel = tablas(EP2.seccion("3.4 "))[0]
    t = f"""# F. Evaluación de la implementación de procedimientos, funciones, packages y triggers

## F.1 Qué implementamos y para qué

La segunda etapa convierte los hallazgos en 22 objetos que viven dentro de la base, sin modificar la estructura original de Sakila. Elegimos el tipo de cada objeto según el rol que cumple, no por cubrir una lista:

| **Tipo** | **Cantidad** | **Rol en la solución** | **Por qué ese tipo** |
|---|---|---|---|
| Funciones | 6 sueltas, 2 públicas en packages y 3 privadas | Calculan: fecha de corte, porcentaje en plazo, si un cliente puede arrendar, multa con tope, rentabilidad de una copia, capital en riesgo, medalla y límite de copias | Devuelven un valor y se usan dentro de un SELECT, de otros programas y de los triggers |
| Procedimientos | 2 sueltos, 7 públicos en packages y 3 privados | Procesan en masa y escriben: la medalla de los 599 clientes con un MERGE, los reportes, la simulación del plazo y los procesos mensuales | Modifican datos o imprimen reportes; no tiene sentido usarlos dentro de un SELECT |
| Packages | 2 | Ordenan cada responsabilidad del negocio con una parte pública y otra privada | Ocultan los umbrales y las bandas, y permiten cambiar el body sin invalidar a quien los usa |
| Triggers | 6 (3 de fila y 3 de sentencia) | Aplican las reglas solos, en el momento del pago, del arriendo, de la devolución o del borrado | La regla se cumple venga de donde venga la operación |
| Tablas y secuencias | 2 y 2 | Guardan la medalla de cada cliente y la auditoría; numeran la auditoría y los pagos nuevos | Sin tocar las tablas de Sakila |

## F.2 Cómo se integran: tres flujos del negocio

Los objetos no están sueltos: se llaman entre sí, de modo que cada regla queda escrita una sola vez y se aplica en el momento justo.

**1. Un arriendo en el mesón.** El INSERT en RENTAL dispara TRG_VALIDA_ARRIENDO, que no repite la regla: le pregunta a FN_PUEDE_ARRENDAR. La función revisa si el cliente está activo, si tiene copias vencidas a la fecha de FN_FECHA_CORTE y si está bajo el límite de su medalla, que obtiene de SP_MEDALLA_CLIENTE y de FN_LIMITE_ARRIENDOS del package. Si la respuesta no es SI, el trigger rechaza el arriendo con el error -20303 y el motivo. TRG_AUDITA_RENTAL deja la línea de auditoría.

**2. Una devolución.** El UPDATE de RETURN_DATE dispara TRG_TOPE_MULTA_DEVOLUCION, que llama a FN_MULTA_CON_TOPE y, si hay multa, inserta el pago con SEQ_PAYMENT_ID. Ese INSERT dispara a su vez TRG_VALIDA_PAGO_RENTAL, que confirma que el pago trae su arriendo, y TRG_AUDITA_PAYMENT. Un solo UPDATE pone en marcha cuatro triggers y ninguno repite la lógica de otro.

**3. El cierre del mes y la gerencia.** PKG_RESPONSABILIDAD_CLIENTE.PR_PROCESO_MENSUAL llama a SP_ACTUALIZA_MEDALLAS, que calcula con FN_MEDALLA y FN_PORCENTAJE_EN_PLAZO la medalla de los 599 clientes y la guarda en CLIENTE_MEDALLA con un solo MERGE. PKG_COBRANZA_INVENTARIO entrega a la gerencia financiera las copias fuera por banda de atraso, la rentabilidad del inventario y la simulación del plazo, usando FN_MULTA_CON_TOPE, FN_RENTABILIDAD_COPIA y FN_CAPITAL_EN_RIESGO.

![]({IMG_EP2}image6.png){{width=6in}}

*Figura #. Qué dispara cada evento y qué llama cada trigger.*

![]({IMG_EP2}image7.png){{width=6in}}

*Figura #. Qué funciones y procedimientos orquesta cada package.*

*Tabla #. Relación entre los packages y los procedimientos y funciones sueltos.*

{rel}
## F.3 Evaluación: lo que gana la solución

-   **Las reglas viven en la base.** Ya no dependen de que alguien ejecute un bloque o recuerde una validación: da lo mismo si la operación viene de SQL Developer, de un script o de otra aplicación.
-   **Cada regla en un solo lugar.** El tope de la multa está solo en FN_MULTA_CON_TOPE y lo usan el package de cobranza y el trigger de devolución; quién puede arrendar está solo en FN_PUEDE_ARRENDAR y lo usan el mesón, el reporte por tienda y el trigger de arriendo.
-   **Cifras para decidir.** La gerencia ve cuánto le cuesta cada política: alargar el plazo en 3 días baja los atrasos de 45,8% a 14,0%, pero deja de cobrar 16.410 USD de multas.
-   **Integridad transaccional.** Ningún objeto hace COMMIT; el que escribe usa SAVEPOINT y RAISE, y la transacción la cierra quien llama.
-   **Instalación verificable.** El script consolidado instala los 22 objetos en 31 segundos sobre un esquema recién creado, sin errores de compilación, y comprueba las 33 cifras (punto K.1).

## F.4 Evaluación: lo que asume y sus límites

-   **Rendimiento.** La primera versión del proceso mensual tardaba **2 minutos y 41 segundos**, porque cada llamada recalculaba las tasas de los 16.044 arriendos. Al guardar ese cálculo en la caché de resultados de Oracle (RESULT_CACHE) bajó a **unos 2 segundos**. Además, el script recolecta las estadísticas del esquema, que la instalación de Sakila no calcula.
-   **Tabla mutante.** Un INSERT ... SELECT sobre RENTAL hace que TRG_VALIDA_ARRIENDO llame a FN_PUEDE_ARRENDAR, que lee RENTAL mientras se modifica, y Oracle responde ORA-04091. Por eso los arriendos se registran de a uno, como en el mesón. La mejora es un trigger compuesto.
-   **Lógica escondida.** Quien escribe un UPDATE no ve los cuatro triggers que corren detrás. Lo compensamos con cabeceras de comentario en cada objeto y con la auditoría.
-   **Auditoría de sentencia.** Registra quién hizo cada orden y cuándo, pero no qué filas cambiaron ni sus valores anteriores.
-   **Umbrales calibrados con 2005-2006.** Los cortes de medalla, los límites de copias y las bandas de atraso son decisiones de política que hay que revisar con datos nuevos; por eso quedaron privados en los packages, donde se cambian sin tocar a quien los usa.
"""
    return [("NUEVO", t)]
