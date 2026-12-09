"""Puntos G a K del informe: fichas de los objetos, reutilización y validación."""
import re
from lib import etiqueta, prosa, codigo, objeto, demo, entre, sin_sangria
from secciones_1 import EP2, tablas, CAP

EVID = str(__import__("pathlib").Path(__file__).resolve().parents[2] / "evidencias") + "/"

# Frases de la EP2 que hablaban de la fecha de corte antigua de la P1. En este
# informe los bloques de análisis ya usan FN_FECHA_CORTE, así que las reescribimos.
REEMPLAZOS = {
    "En la P1 usamos dos fechas de corte distintas, 01/01/2026 y 14/02/2006, y las cifras de un bloque no calzaban con las del otro. ":
        "Todos los análisis y objetos necesitan la misma fecha de corte; si cada uno la escribiera a mano, las cifras de un objeto no calzarían con las de otro. ",
    " Con una fecha de corte de 2026, como usamos en parte de la P1, las 183 habrían parecido perdidas.":
        " Con SYSDATE como fecha de corte, las 183 habrían parecido perdidas.",
    "Un procedimiento no se puede usar en un SELECT, y una fecha escrita a mano en cada objeto fue justamente lo que falló en la P1.":
        "Un procedimiento no se puede usar en un SELECT, y una fecha escrita a mano en cada objeto haría que las cifras dejaran de calzar.",
    "En la P1, para conocer la responsabilidad de los clientes había que correr un bloque anónimo a mano.":
        "Con el bloque anónimo de análisis, conocer la responsabilidad de los clientes exige correrlo a mano.",
    "y en la P1 con bloques sueltos.": "y con bloques anónimos sueltos.",
    "las bandas de atraso de la P1": "las bandas de atraso del bloque de análisis",
    "Las bandas de atraso (0, 30, 90 y 180 días) vienen de la P1.": "Las bandas de atraso (0, 30, 90 y 180 días) vienen del bloque de análisis.",
    "(Anexo C)": "(punto K)",
    "Las bandas son las de la P1:": "Las bandas son las del bloque de análisis:",
    "Son la política de cobranza de la P1": "Son la política de cobranza del bloque de análisis",
    "Corrección a la P1": "Fecha única de corte",
    "en la ficha de ese package (3.5.2)": "en la ficha de ese package (H.3)",
}


def ajustar(texto: str) -> str:
    for a, b in REEMPLAZOS.items():
        texto = texto.replace(a, b)
    return texto


def por_que(ficha: str) -> str:
    for l in ficha.split("\n"):
        if l.startswith("**Por qué"):
            nombre = l.strip("*")
            return f"**{nombre}**\n\n" + ajustar(etiqueta(ficha, nombre))
    return ""


def tabla_ficha(filas):
    t = "| **Característica** | **Detalle** |\n|---|---|\n"
    return t + "\n".join(f"| {a} | {b} |" for a, b in filas) + "\n"


FUNCIONES = [
    ("2.4.1", "FN_FECHA_CORTE", "FUNCTION", "función sin parámetros", [
        ("Tipo", "Función almacenada suelta"),
        ("Parámetros", "Ninguno"),
        ("Devuelve", "DATE: la fecha y hora exactas del último arriendo, 14/02/2006 15:16:03"),
        ("Visibilidad", "Pública para todo el esquema"),
        ("La usan", "Los bloques de análisis 2 y 3, FN_PORCENTAJE_EN_PLAZO, FN_PUEDE_ARRENDAR, FN_MULTA_CON_TOPE, FN_CAPITAL_EN_RIESGO y los dos packages"),
    ]),
    ("2.4.2", "FN_PORCENTAJE_EN_PLAZO", "FUNCTION", "función con parámetro", [
        ("Tipo", "Función almacenada suelta"),
        ("Parámetros", "P_CUSTOMER_ID IN CUSTOMER.CUSTOMER_ID%TYPE"),
        ("Devuelve", "NUMBER: porcentaje de devoluciones en plazo del cliente, contando días de calendario"),
        ("Visibilidad", "Pública para todo el esquema; se usa dentro de un SELECT"),
        ("La usan", "PKG_RESPONSABILIDAD_CLIENTE (índice ajustado) y SP_ACTUALIZA_MEDALLAS (dentro de su MERGE)"),
    ]),
    ("2.4.3", "FN_PUEDE_ARRENDAR", "FUNCTION", "función con parámetro", [
        ("Tipo", "Función almacenada suelta"),
        ("Parámetros", "P_CUSTOMER_ID IN CUSTOMER.CUSTOMER_ID%TYPE"),
        ("Devuelve", "VARCHAR2: SI, INACTIVO, ATRASO o LIMITE"),
        ("Errores", "-20102 si el cliente no existe"),
        ("Visibilidad", "Pública para todo el esquema; se usa dentro de un SELECT"),
        ("La usan", "TRG_VALIDA_ARRIENDO antes de cada arriendo y PR_REPORTE_TIENDA del package"),
    ]),
    ("2.4.4", "SP_MEDALLA_CLIENTE", "PROCEDURE", "procedimiento con parámetros IN y OUT", [
        ("Tipo", "Procedimiento almacenado suelto"),
        ("Parámetros", "P_CUSTOMER_ID IN CUSTOMER.CUSTOMER_ID%TYPE; P_MEDALLA OUT CLIENTE_MEDALLA.MEDALLA%TYPE"),
        ("Devuelve", "La medalla vigente por el parámetro OUT: la guardada en CLIENTE_MEDALLA o, si no hay, la calculada en el momento"),
        ("Errores", "-20101 si el cliente no existe"),
        ("Visibilidad", "Pública para todo el esquema"),
        ("La usan", "FN_PUEDE_ARRENDAR, PR_REPORTE_TIENDA y el sistema del mesón"),
    ]),
    ("2.4.5", "SP_ACTUALIZA_MEDALLAS", "PROCEDURE", "procedimiento sin parámetros", [
        ("Tipo", "Procedimiento almacenado suelto"),
        ("Parámetros", "Ninguno"),
        ("Hace", "Calcula la medalla de los 599 clientes y la guarda en CLIENTE_MEDALLA con un solo MERGE"),
        ("Transacción", "Abre un SAVEPOINT; si falla vuelve a él y relanza el error. No hace COMMIT"),
        ("La usan", "PKG_RESPONSABILIDAD_CLIENTE.PR_PROCESO_MENSUAL"),
    ]),
    ("2.4.6", "FN_MULTA_CON_TOPE", "FUNCTION", "función con parámetros", [
        ("Tipo", "Función almacenada suelta"),
        ("Parámetros", "p_inventory_id, p_rental_date y p_return_date (esta última puede ser nula: entonces mide hasta FN_FECHA_CORTE)"),
        ("Devuelve", "NUMBER: 1 USD por día de calendario de atraso, nunca negativa ni mayor que el costo de reposición"),
        ("Errores", "-20201 si la copia no existe"),
        ("Visibilidad", "Pública para todo el esquema; se usa dentro de un SELECT"),
        ("La usan", "TRG_TOPE_MULTA_DEVOLUCION, PR_REPORTE_FUGA_TIENDA y PR_SIMULA_PLAZO"),
    ]),
    ("2.4.7", "FN_RENTABILIDAD_COPIA", "FUNCTION", "función con parámetro", [
        ("Tipo", "Función almacenada suelta"),
        ("Parámetros", "p_inventory_id"),
        ("Devuelve", "NUMBER: lo cobrado en los arriendos de la copia menos su costo de reposición"),
        ("Errores", "-20202 si la copia no existe"),
        ("Visibilidad", "Pública para todo el esquema; se usa dentro de un SELECT"),
        ("La usan", "PKG_COBRANZA_INVENTARIO.PR_REPORTE_RENTABILIDAD"),
    ]),
    ("2.4.8", "FN_CAPITAL_EN_RIESGO", "FUNCTION", "función sin parámetros", [
        ("Tipo", "Función almacenada suelta"),
        ("Parámetros", "Ninguno"),
        ("Devuelve", "NUMBER: costo de reposición de las copias que siguen fuera y ya vencieron a la fecha de corte"),
        ("Visibilidad", "Pública para todo el esquema; se usa dentro de un SELECT"),
        ("La usan", "PKG_COBRANZA_INVENTARIO.PR_REPORTE_FUGA"),
    ]),
]


def punto_g():
    intro = EP2.seccion("2.3 ")
    tabla_obj = tablas(intro)[0]
    partes = [f"""# G. Funciones y procedimientos implementados

## G.1 Qué hace cada uno

Cada objeto responde a un hallazgo en los datos. Las funciones calculan un valor que se usa en un SELECT, en otros programas y en los triggers; los procedimientos procesan en masa o entregan un resultado por parámetros OUT. Ninguno hace COMMIT, porque la transacción la cierra quien los llama. En cada ficha va el problema y el dato que lo motivan, los parámetros, el código completo con su cabecera de comentario y por qué elegimos ese tipo de objeto. Las pruebas y sus salidas están en el punto K.3.

*Tabla #. Procedimientos y funciones sueltos.*

{ajustar(tabla_obj)}
El reporte de las copias fuera y la simulación del plazo quedaron como procedimientos públicos de PKG_COBRANZA_INVENTARIO, PR_REPORTE_FUGA y PR_SIMULA_PLAZO. Los presentamos en la ficha de ese package (H.3).
"""]
    for n, (sec, nombre, tipo, desc, filas) in enumerate(FUNCIONES, start=2):
        ficha = EP2.seccion(sec)
        partes.append(f"""## G.{n} {nombre}, {desc}

**Problema y dato**

{ajustar(etiqueta(ficha, "Problema y dato"))}

{tabla_ficha(filas)}
**Código**

{codigo(objeto(nombre, tipo))}

{por_que(ficha)}
""")
    return [("EP2", "\n".join(partes))]


def punto_h():
    intro = EP2.seccion("3.3 ")
    partes = [f"""# H. Packages implementados

## H.1 Cómo organizan el código

{ajustar(intro.replace("La Figura B.2 del Anexo B muestra cómo se llaman.", "La segunda figura del punto F.2 muestra cómo se llaman."))}

Los dos packages tienen una **especificación** con los miembros públicos, que es lo único que ve quien los usa, y un **body** con la implementación y con miembros privados que no aparecen en la especificación. Si un programa de afuera intenta llamar a un miembro privado, Oracle lo rechaza al compilar con PLS-00302 (punto K.4).
"""]
    for n, (sec, nombre) in enumerate([("3.5.1", "PKG_RESPONSABILIDAD_CLIENTE"), ("3.5.2", "PKG_COBRANZA_INVENTARIO")], start=2):
        ficha = EP2.seccion(sec)
        partes.append(f"""## H.{n} {nombre}

**Problema y dato**

{ajustar(etiqueta(ficha, "Problema y dato"))}

**Público y privado**

{ajustar(etiqueta(ficha, "Público y privado"))}

**Especificación**

{codigo(objeto(nombre, "PACKAGE"))}

**Body**

{codigo(objeto(nombre, "PACKAGE BODY"))}

{por_que(ficha)}
""")
    return [("EP2", "\n".join(partes))]


TRIGGERS = [
    ("4.4.1", ["TRG_VALIDA_PAGO_RENTAL"], "TRG_VALIDA_PAGO_RENTAL, trigger de fila BEFORE INSERT",
     [("Tabla y evento", "PAYMENT, INSERT"), ("Momento y nivel", "BEFORE, de fila (FOR EACH ROW) con cláusula WHEN"),
      ("Hace", "Rechaza con -20301 el pago que llega sin RENTAL_ID")]),
    ("4.4.2", ["TRG_TOPE_MULTA_DEVOLUCION"], "TRG_TOPE_MULTA_DEVOLUCION, trigger de fila AFTER UPDATE",
     [("Tabla y evento", "RENTAL, UPDATE OF RETURN_DATE"), ("Momento y nivel", "AFTER, de fila con cláusula WHEN (solo si el arriendo pasa de no devuelto a devuelto)"),
      ("Hace", "Llama a FN_MULTA_CON_TOPE y, si hay multa, inserta el pago con SEQ_PAYMENT_ID")]),
    ("4.4.3", ["TRG_VALIDA_ARRIENDO"], "TRG_VALIDA_ARRIENDO, trigger de fila BEFORE INSERT",
     [("Tabla y evento", "RENTAL, INSERT"), ("Momento y nivel", "BEFORE, de fila"),
      ("Hace", "Pregunta a FN_PUEDE_ARRENDAR y rechaza con -20303 si la respuesta no es SI")]),
    ("4.4.4", ["TRG_BLOQUEA_BORRADO_RENTAL"], "TRG_BLOQUEA_BORRADO_RENTAL, trigger de sentencia BEFORE DELETE",
     [("Tabla y evento", "RENTAL, DELETE"), ("Momento y nivel", "BEFORE, de sentencia: corre una vez por orden, aunque no afecte filas"),
      ("Hace", "Rechaza todo borrado de arriendos con -20304")]),
    ("4.4.5", ["TRG_AUDITA_RENTAL", "TRG_AUDITA_PAYMENT"], "TRG_AUDITA_RENTAL y TRG_AUDITA_PAYMENT, triggers de sentencia AFTER",
     [("Tablas y eventos", "RENTAL y PAYMENT, INSERT, UPDATE o DELETE"), ("Momento y nivel", "AFTER, de sentencia: una línea por orden"),
      ("Hace", "Anota en AUDITORIA_SAKILA la tabla y la operación; USER y SYSDATE los completan los valores por defecto")]),
]


def punto_i():
    s41 = EP2.seccion("4.1 ")
    tabs41 = tablas(s41)
    s43 = EP2.seccion("4.3 ")
    tab43 = tablas(s43)[0]
    p43 = s43.split("\n\n")
    partes = [f"""# I. Triggers implementados

## I.1 Para qué usamos triggers

{p43[0]}

*Tabla #. Hallazgo que resuelve cada trigger.*

{tab43}
{p43[-1]}

## I.2 Triggers de fila y de sentencia

Un trigger BEFORE corre antes de que la fila se guarde, así que puede detener la operación; uno AFTER corre cuando ya se guardó y sirve para reaccionar a lo que pasó. Un trigger **de fila** lleva FOR EACH ROW, corre una vez por cada fila afectada y lee sus valores con :NEW y :OLD. Uno **de sentencia** corre una sola vez por orden, aunque la orden cambie miles de filas o ninguna. Usamos los dos niveles, según lo que pide cada regla:

*Tabla #. Momento y nivel de cada trigger.*

{tabs41[-1] if tabs41 else ""}
"""]
    for n, (sec, nombres, titulo, filas) in enumerate(TRIGGERS, start=3):
        ficha = EP2.seccion(sec)
        cod = "\n\n".join(codigo(objeto(x, "TRIGGER")) for x in nombres)
        partes.append(f"""## I.{n} {titulo}

**Problema y dato**

{ajustar(etiqueta(ficha, "Problema y dato"))}

{tabla_ficha(filas)}
**Código**

{cod}

{por_que(ficha)}
""")
    return [("EP2", "\n".join(partes))]


def punto_j():
    t = """# J. Reutilización en otros procesos y aplicaciones

Hicimos los objetos pensando en que sirvan fuera de las pruebas de este informe. Las funciones se pueden usar dentro de un SELECT, así que cualquier consulta, reporte o aplicación pide FN_PUEDE_ARRENDAR, FN_MEDALLA o FN_MULTA_CON_TOPE como si fuera una columna más, sin copiar la regla. Los procedimientos reciben la tienda, el cliente o los días de plazo como parámetros, y la misma lógica sirve para la tienda 1, para la 2 o para una tercera.

Las otras aplicaciones solo conocen la especificación de los packages. Si cambiamos un umbral o la forma de calcular dentro del body, no tienen que modificarse. Y como ningún objeto hace COMMIT ni ROLLBACK, se pueden meter dentro de una transacción más grande de otro programa, que decide cuándo confirmar.

| **Objeto** | **Otro proceso o aplicación donde sirve** |
|---|---|
| FN_PUEDE_ARRENDAR | Una aplicación web o del mesón la consulta antes de mostrar el botón de arrendar: SELECT FN_PUEDE_ARRENDAR(:cliente) FROM DUAL. El flujo de MongoDB del punto O.5 aplica la misma regla y da el mismo resultado para los mismos clientes. |
| FN_MEDALLA, FN_LIMITE_ARRIENDOS y CLIENTE_MEDALLA | Un programa de fidelización filtra a los clientes ORO para ofrecerles descuentos o más copias, leyendo la tabla que deja el proceso mensual. |
| FN_MULTA_CON_TOPE | La caja la usa para cobrar al devolver, la gerencia para probar otra tarifa de multa y un aviso automático para contarle al cliente cuánto lleva acumulado. |
| FN_PORCENTAJE_EN_PLAZO | Un tablero de indicadores por tienda o por cliente, o un informe que compare sucursales. |
| FN_RENTABILIDAD_COPIA y PR_REPORTE_RENTABILIDAD | Compras decide qué títulos reponer o liquidar según cuánto le falta a cada copia para pagarse sola. |
| FN_CAPITAL_EN_RIESGO y PR_REPORTE_FUGA | Contabilidad registra la provisión por copias que probablemente no vuelvan. |
| PR_SIMULA_PLAZO | La gerencia prueba otra política de plazos antes de aplicarla, viendo cuánto deja de cobrar en multas. |
| PR_PROCESO_MENSUAL (de los dos packages) | Un job de DBMS_SCHEDULER lo corre el primer día de cada mes y hace el COMMIT. |
| FN_FECHA_CORTE | Cualquier objeto nuevo usa la misma fecha de corte. Si Sakila operara en vivo, la función podría devolver SYSDATE sin tocar a quienes la usan. |
| Triggers y AUDITORIA_SAKILA | Protegen a todas las aplicaciones a la vez: un arriendo cargado desde otro sistema pasa por las mismas validaciones y queda auditado. |

Desde otra aplicación, por ejemplo una en Java o Python conectada al esquema, se usan igual que desde SQL Developer: las funciones dentro de un SELECT y los procedimientos con CALL o dentro de un bloque BEGIN ... END. Un reporte gerencial, por ejemplo, puede pedir el estado de todos los clientes de una tienda en una sola consulta:

```sql
SELECT C.CUSTOMER_ID,
       C.FIRST_NAME || ' ' || C.LAST_NAME                     AS CLIENTE,
       PKG_RESPONSABILIDAD_CLIENTE.FN_MEDALLA(C.CUSTOMER_ID)  AS MEDALLA,
       FN_PORCENTAJE_EN_PLAZO(C.CUSTOMER_ID)                  AS EN_PLAZO,
       FN_PUEDE_ARRENDAR(C.CUSTOMER_ID)                       AS PUEDE_ARRENDAR
FROM CUSTOMER C
WHERE C.STORE_ID = 1
ORDER BY EN_PLAZO DESC;

CALL PKG_COBRANZA_INVENTARIO.PR_REPORTE_RENTABILIDAD(1);
```
"""
    return [("NUEVO", t)]


def _prueba(ficha_ep2, nombre_demo, evidencias, nota=""):
    uso = ""
    for lab in ("Cómo se usa", "Cómo se dispara"):
        try:
            uso = prosa(etiqueta(ficha_ep2, lab))
            break
        except KeyError:
            pass
    cod = nombre_demo if "\n" in nombre_demo else demo(nombre_demo)
    imgs = "\n\n".join(f"![]({EVID}{e}){{width=6in}}\n\n*Figura #. {pie}*" for e, pie in evidencias)
    return f"""{ajustar(uso)}

**Prueba**

{codigo(cod)}

{nota}

**Salida**

{imgs}
"""


def punto_k():
    simon = demo("funciones y PKG_COBRANZA_INVENTARIO")
    bloques = re.split(r"\n(?=/\* =====)", simon)
    s_multa = next(b for b in bloques if "P1.2" in b)
    s_rent = next(b for b in bloques if "P2.1" in b)
    s_cap = next(b for b in bloques if "P3.1" in b)
    s_pkg = next(b for b in bloques if "P4.1" in b)
    partes = [f"""# K. Validación: los programas funcionan y generan la información esperada

Probamos tres cosas. Que el script consolidado se instale completo sobre un esquema recién creado, sin errores, y que las cifras del informe salgan de Oracle. Que los bloques anónimos entreguen lo que esperábamos. Y que cada objeto almacenado responda bien en los casos normales, en los casos límite y en los errores que controla. Las pruebas que cambian datos terminan en ROLLBACK, así que la base queda como estaba y las cifras siguen saliendo de los datos originales.

## K.1 Prueba integrada del script consolidado

Instalamos SAKILA_BDY1103 desde cero con los scripts 1 a 4 del curso y corrimos 003D-SAKILA-EFT-G01-SCRIPT.sql completo, de una vez. Tardó 31 segundos. Los 22 objetos quedaron VALID y USER_ERRORS no devolvió filas:

![]({CAP}ORA_ESTADO_OBJETOS.png){{width=4.6in}}

*Figura #. Estado de los objetos del proyecto tras ejecutar el script consolidado.*

Al final, el script compara 33 cifras calculadas en Oracle con las que aparecen en este informe. Todas dan OK:

![]({CAP}ORA_VERIFICACION_H1_H10.png){{width=6.3in}}

*Figura #. Verificación de las cifras H1 a H10 en Oracle.*

## K.2 Bloques anónimos de análisis

**Bloque 1. Pagos sin arriendo.** Confirma los 5 pagos sin RENTAL_ID, que suman 9,95 USD de 67.416,51 USD.

![]({CAP}ORA_P1_BLOQUE1_PAGOS.png){{width=4.8in}}

*Figura #. Salida del bloque 1.*

**Bloque 2. Responsabilidad de los clientes por tienda.** El loop externo entrega el resumen de cada tienda y el total. De 15.861 devoluciones, 7.269 llegaron tarde (45,8%), casi lo mismo en las dos tiendas. Quedan 183 arriendos sin devolver, y 1.481 se devolvieron después del doble del plazo.

![]({CAP}ORA_P1_BLOQUE2_RESPONSABILIDAD.png){{width=4.8in}}

*Figura #. Salida del bloque 2.*

**Bloque 3. Copias fuera de tienda y riesgo de la multa sin tope.** La tienda 1 tiene 92 copias fuera, todas en plazo. La tienda 2 tiene 91 y una está vencida: la copia 6 de ACADEMY DINOSAUR, con 171 días de atraso, que cae en la banda PERDIDA. E_MULTA_SUPERA_VALOR la marca porque su multa ya es 8,1 veces su costo. Al final, el recorrido del VARRAY imprime el reporte por banda.

![]({CAP}ORA_P1_BLOQUE3_COPIAS_FUERA.png){{width=5.4in}}

*Figura #. Salida del bloque 3.*

## K.3 Funciones y procedimientos
"""]
    gabriel = [
        ("2.4.1", "FN_FECHA_CORTE", "FN_FECHA_CORTE", [("GABRIEL_01_FN_FECHA_CORTE_EVIDENCIA.jpg", "Prueba de FN_FECHA_CORTE en SQL Developer."),
                                                       ("GABRIEL_01_FN_FECHA_CORTE_EVIDENCIA_2.jpg", "FN_FECHA_CORTE dentro de un SELECT.")]),
        ("2.4.2", "FN_PORCENTAJE_EN_PLAZO", "FN_PORCENTAJE_EN_PLAZO", [("GABRIEL_02_FN_PORCENTAJE_EN_PLAZO_EVIDENCIA.jpg", "FN_PORCENTAJE_EN_PLAZO sobre los 599 clientes."),
                                                                       ("GABRIEL_02_FN_PORCENTAJE_EN_PLAZO_EVIDENCIA_2.jpg", "FN_PORCENTAJE_EN_PLAZO dentro de un SELECT: los clientes más puntuales."),
                                                                       ("GABRIEL_02_FN_PORCENTAJE_EN_PLAZO_EVIDENCIA_3.jpg", "FN_PORCENTAJE_EN_PLAZO dentro de un bloque PL/SQL: promedio por tienda.")]),
        ("2.4.4", "SP_MEDALLA_CLIENTE", "SP_MEDALLA_CLIENTE", [("GABRIEL_03_SP_MEDALLA_CLIENTE_EVIDENCIA.jpg", "SP_MEDALLA_CLIENTE: medalla calculada, medalla guardada y cliente inexistente.")]),
        ("2.4.3", "FN_PUEDE_ARRENDAR", "FN_PUEDE_ARRENDAR", [("GABRIEL_04_FN_PUEDE_ARRENDAR_EVIDENCIA.jpg", "FN_PUEDE_ARRENDAR dentro de un SELECT: 583 SI, 15 INACTIVO y 1 ATRASO."),
                                                             ("GABRIEL_04_FN_PUEDE_ARRENDAR_EVIDENCIA_2.jpg", "FN_PUEDE_ARRENDAR: cliente que llega a su límite y cliente inexistente.")]),
        ("2.4.5", "SP_ACTUALIZA_MEDALLAS", "SP_ACTUALIZA_MEDALLAS", [("GABRIEL_05_SP_ACTUALIZA_MEDALLAS_EVIDENCIA.jpg", "SP_ACTUALIZA_MEDALLAS: primera y segunda ejecución del MERGE."),
                                                                     ("GABRIEL_05_SP_ACTUALIZA_MEDALLAS_EVIDENCIA_2.jpg", "SP_ACTUALIZA_MEDALLAS: la tabla queda vacía tras el ROLLBACK.")]),
    ]
    n = 1
    for sec, nombre, dem, evid in gabriel:
        partes.append(f"### K.3.{n} {nombre}\n\n" + _prueba(EP2.seccion(sec), dem, evid))
        n += 1
    for sec, nombre, bloque, evid in [
        ("2.4.6", "FN_MULTA_CON_TOPE", s_multa, [("SIMON_01_FN_MULTA_CON_TOPE_EVIDENCIA.jpg", "FN_MULTA_CON_TOPE dentro de un SELECT."),
                                                 ("SIMON_01_FN_MULTA_CON_TOPE_EVIDENCIA_2.jpg", "FN_MULTA_CON_TOPE dentro de un bloque PL/SQL y error controlado.")]),
        ("2.4.7", "FN_RENTABILIDAD_COPIA", s_rent, [("SIMON_02_FN_RENTABILIDAD_COPIA_EVIDENCIA.jpg", "FN_RENTABILIDAD_COPIA: copias que no recuperan su costo."),
                                                     ("SIMON_02_FN_RENTABILIDAD_COPIA_EVIDENCIA_2.jpg", "FN_RENTABILIDAD_COPIA: las 5 copias más lejos de pagarse solas.")]),
        ("2.4.8", "FN_CAPITAL_EN_RIESGO", s_cap, [("SIMON_03_FN_CAPITAL_EN_RIESGO_EVIDENCIA.jpg", "FN_CAPITAL_EN_RIESGO dentro de un SELECT.")]),
    ]:
        partes.append(f"### K.3.{n} {nombre}\n\n" + _prueba(EP2.seccion(sec), bloque.strip(), evid))
        n += 1

    partes.append("## K.4 Packages\n")
    partes.append("### K.4.1 PKG_RESPONSABILIDAD_CLIENTE\n\n" + _prueba(
        EP2.seccion("3.5.1"), "PKG_RESPONSABILIDAD_CLIENTE",
        [(f"GABRIEL_06_PKG_RESPONSABILIDAD_CLIENTE_EVIDENCIA{s}.jpg", f"Prueba de PKG_RESPONSABILIDAD_CLIENTE ({i} de 4).")
         for i, s in enumerate(["", "_2", "_3", "_4"], start=1)]))
    partes.append("### K.4.2 PKG_COBRANZA_INVENTARIO\n\n" + _prueba(
        EP2.seccion("3.5.2"), s_pkg.strip(),
        [(f"SIMON_04_PKG_COBRANZA_INVENTARIO_EVIDENCIA{s}.jpg", f"Prueba de PKG_COBRANZA_INVENTARIO ({i} de 6).")
         for i, s in enumerate(["", "_2", "_3", "_4", "_5", "_6"], start=1)],
        nota="En el script consolidado, la prueba P4.7 hace la llamada al miembro privado con EXECUTE IMMEDIATE y captura el error, para que el script termine limpio. El resultado es el mismo de la captura: PLS-00302, el componente FN_CLASIFICA_BANDA debe ser declarado."))

    partes.append("## K.5 Triggers\n\nEn cada prueba se ve el estado antes, la operación que dispara el trigger y lo que quedó después.\n")
    for i, (sec, titulo, dem, evid) in enumerate([
        ("4.4.1", "TRG_VALIDA_PAGO_RENTAL", "C1 TRG_VALIDA_PAGO_RENTAL", [("CATALINA_01_TRG_VALIDA_PAGO_RENTAL_EVIDENCIA.jpg", "Prueba de TRG_VALIDA_PAGO_RENTAL: el pago sin arriendo se rechaza y el pago con arriendo se guarda.")]),
        ("4.4.2", "TRG_TOPE_MULTA_DEVOLUCION", "C2 TRG_TOPE_MULTA_DEVOLUCION", [("CATALINA_05_TRG_TOPE_MULTA_DEVOLUCION_EVIDENCIA.jpg", "Prueba de TRG_TOPE_MULTA_DEVOLUCION: 171 días de atraso cobran 20,99 USD.")]),
        ("4.4.3", "TRG_VALIDA_ARRIENDO", "C3 TRG_VALIDA_ARRIENDO", [("CATALINA_04_TRG_VALIDA_ARRIENDO_EVIDENCIA.jpg", "Prueba de TRG_VALIDA_ARRIENDO: cliente habilitado, cliente inactivo y la limitación de INSERT ... SELECT.")]),
        ("4.4.4", "TRG_BLOQUEA_BORRADO_RENTAL", "C4 TRG_BLOQUEA_BORRADO_RENTAL", [("CATALINA_02_TRG_BLOQUEA_BORRADO_RENTAL_EVIDENCIA.jpg", "Prueba de TRG_BLOQUEA_BORRADO_RENTAL.")]),
        ("4.4.5", "TRG_AUDITA_RENTAL y TRG_AUDITA_PAYMENT", "C5 TRG_AUDITA_RENTAL", [("CATALINA_03_TRG_AUDITA_EVIDENCIA.jpg", "Prueba de TRG_AUDITA_RENTAL y TRG_AUDITA_PAYMENT: una línea por orden.")]),
    ], start=1):
        partes.append(f"### K.5.{i} {titulo}\n\n" + _prueba(EP2.seccion(sec), dem, evid))
    return [("NUEVO", partes[0]), ("EP2", "\n".join(partes[1:]))]
