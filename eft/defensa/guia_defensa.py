"""Genera la guía de defensa (docx) con las preguntas probables por punto de la
pauta y respuestas cortas. Uso: python3 guia_defensa.py <referencia.docx> <salida.docx>
"""
import subprocess
import sys
import tempfile
from pathlib import Path

GUIA = r"""
# Guía de defensa

Esta guía es para estudiar, no se entrega. La nota de la presentación es individual: cada uno tiene que poder responder sobre **todo** el proyecto, no solo sobre lo suyo. El profe dijo que en la EP2 lo que hicimos estaba justificado, pero nos costó explicarlo; aquí van las respuestas en dos o tres frases, para decirlas sin leer.

## Tres reglas para responder

1.  **Primero la cifra, después el objeto.** No «creamos FN_MULTA_CON_TOPE», sino «sin tope, la copia más atrasada debe 171 USD por una película de 20,99; esta función pone el techo y la llama el trigger de devolución». Eso es lo que el profe llamó «mente tiburón»: hablar del negocio y de la plata.
2.  **Problema → qué hace → por qué ese tipo de objeto.** Es el mismo orden de las fichas del informe.
3.  **Si no sabes algo, dilo y explica cómo lo verificarías.** Por ejemplo: «lo comprobaría con USER_DEPENDENCIES» o «lo vería en el plan de ejecución».

## Las cifras que hay que saber de memoria

| Cifra | Qué es |
|---|---|
| 16.044 / 16.049 / 599 / 4.581 / 1.000 | Arriendos, pagos, clientes, copias y películas |
| 30% (20.192 de 67.417 USD) | Parte del ingreso que son multas (H4) |
| 45,8% | Devoluciones tarde (66,9% con plazo de 3 días, 23,3% con plazo de 7) (H3) |
| 490 clientes / 1.709 arriendos | Arrendaron teniendo otra copia vencida en casa (H5) |
| 5 pagos (9,95 USD) | Pagos sin RENTAL_ID (H1) |
| 3.331 copias / 35.009 USD | Copias que no recuperan su costo y su brecha (H7) |
| 183 copias fuera: 182 en plazo, 1 vencida | Copia 6 de ACADEMY DINOSAUR: 171 días, costo 20,99, multa sin tope 171 (8,1 veces) (H9) |
| 14/02/2006 15:16:03 | Fecha de corte: el último arriendo (FN_FECHA_CORTE) |
| 583 SI, 15 INACTIVO, 1 ATRASO | Respuesta de FN_PUEDE_ARRENDAR para los 599 clientes |
| 78 ORO, 347 PLATA, 174 BRONCE | Medallas |
| +3 días de plazo | Atrasos de 45,8% a 14,0%, pero se dejan de cobrar 16.410 USD |
| 22 objetos, 31 s, 33 cifras OK | Instalación del script consolidado y verificación |
| 7 colecciones, 5.462 relaciones, 147 OK | Modelo MongoDB y verificaciones del script .txt |
| 108 países, 5 clientes en Canadá o Australia | La incoherencia de los datos (conclusión) |

## A y B. Contexto y objetivos

**¿Cuál es el problema del negocio en una frase?** Sakila registra todo, pero no controla nada: acepta pagos sin arriendo, deja arrendar a clientes atrasados o inactivos, cobra multas sin tope y no sabe quién cambia los datos.

**¿Cómo sabemos que la solución cumple los objetivos?** Porque cada objetivo tiene un resultado medido: 583 de 599 clientes pueden arrendar y los 16 bloqueados tienen motivo; la multa nunca supera la copia; 33 cifras verificadas contra Oracle.

**¿Por qué dos bases de datos?** No reemplazamos una por otra. Oracle sigue siendo la fuente de verdad del dinero y las reglas; MongoDB guarda el mismo negocio para leer fichas completas sin JOIN. Es la evolución del proyecto: análisis, control, migración.

## C. Bloques PL/SQL: RECORD, VARRAY, cursores y excepciones

**¿Qué es un RECORD y para qué lo usaron?** Una variable que agrupa campos de distinto tipo de una misma entidad. R_FUGA trae los 8 datos de una copia fuera en un solo FETCH; R_RESUMEN acumula los totales de una tienda y se reutiliza para el total general.

**¿Por qué %TYPE?** Para que cada campo tome el tipo de la columna. Si cambia la tabla, el RECORD se adapta sin tocar el código.

**¿Qué es un VARRAY y por qué tamaño 5?** Una lista ordenada de tamaño máximo fijo, que se recorre por posición. Tiene 5 porque la política de cobranza define 5 bandas: es una regla del negocio, no un límite técnico. Cambiar un umbral es editar un literal.

**¿Por qué VARRAY y no una tabla anidada o un arreglo asociativo?** Porque el número de bandas es fijo y conocido, el orden importa (de menor a mayor atraso) y se recorre completo. Un arreglo asociativo convendría si buscáramos por clave; una tabla anidada, si el tamaño fuera variable.

**¿Cursor explícito o implícito?** Explícito cuando cada fila necesita un cálculo o decisión propia y queremos controlar OPEN, FETCH y CLOSE. Para un solo valor usamos SELECT INTO (implícito). En los objetos usamos la forma FOR registro IN cursor, que abre y cierra sola.

**¿Por qué un cursor con parámetros?** C_FUGAS(P_STORE_ID) se declara una vez y se reutiliza para cada tienda. Si Sakila abre una tercera tienda, el código no cambia.

**¿Qué significa que los loops trabajen en forma simultánea?** El loop externo (C_TIENDAS) queda detenido en una tienda mientras el interno recorre sus copias; al terminar, el externo avanza y vuelve a abrir el interno con otra tienda.

**¿Cuándo una excepción predefinida y cuándo una propia?** Predefinida cuando el motor detecta una falla técnica (NO_DATA_FOUND, ZERO_DIVIDE). Propia cuando la sentencia funciona pero el resultado viola una regla del negocio que Oracle no conoce, como una multa que vale más que la copia.

**¿Para qué el bloque BEGIN ... EXCEPTION anidado?** Para que un problema en una fila o en una tienda no detenga el análisis completo: se maneja ahí y el recorrido sigue. WHEN OTHERS al final es la red de seguridad: cierra los cursores e informa el error.

**¿Por qué cambiaron la fecha de corte respecto del primer análisis?** Al principio usamos fechas escritas a mano y las cifras no calzaban. Ahora todo usa FN_FECHA_CORTE, el último arriendo registrado. Con SYSDATE las 183 copias parecerían perdidas; con la fecha real, 182 están en plazo y solo 1 está vencida.

## D. Funciones, procedimientos, packages y triggers

**¿Por qué FN_PUEDE_ARRENDAR es función y no procedimiento?** Devuelve un valor y se necesita dentro de un SELECT (el mesón) y dentro del trigger C3. Un procedimiento no se puede usar en un SELECT y el trigger tendría que repetir la regla.

**¿Por qué SP_ACTUALIZA_MEDALLAS es procedimiento?** Modifica datos (un MERGE de 599 filas) y no devuelve un valor. No tiene sentido dentro de un SELECT.

**¿Por qué ningún objeto hace COMMIT?** Para que la transacción la cierre quien llama: la prueba hace ROLLBACK y el proceso mensual hace COMMIT. Si algo falla, el procedimiento vuelve a su SAVEPOINT y relanza el error con RAISE, y no quedan datos a medias.

**¿Qué es público y qué es privado en un package, y para qué sirve?** Lo público está en la especificación: es lo que otros pueden llamar. Lo privado vive solo en el body: umbrales, bandas y cálculos internos. Se pueden cambiar recompilando el body sin invalidar a quien usa el package. Si alguien llama a un miembro privado, Oracle responde PLS-00302.

**¿Qué es la caché de resultados (RESULT_CACHE)?** Oracle guarda el resultado de la función para los mismos parámetros. La tasa esperada por plazo se calculaba miles de veces; con la caché, el proceso mensual bajó de 2 minutos 41 segundos a unos 2 segundos.

**¿Diferencia entre trigger de fila y de sentencia?** El de fila (FOR EACH ROW) corre una vez por cada fila y lee :NEW y :OLD; lo usamos cuando la regla depende de los datos de cada arriendo o pago. El de sentencia corre una vez por orden; lo usamos para bloquear cualquier DELETE y para auditar quién hizo cada orden.

**¿BEFORE o AFTER?** BEFORE para detener la operación antes de que se guarde (validar pago, validar arriendo, bloquear borrado). AFTER para reaccionar a algo que ya ocurrió (cobrar la multa cuando la devolución ya quedó registrada, auditar).

**¿Qué es una tabla mutante (ORA-04091)?** Un trigger de fila que lee la misma tabla que se está modificando. Pasa con INSERT ... SELECT sobre RENTAL, porque C3 llama a FN_PUEDE_ARRENDAR, que lee RENTAL. Por eso los arriendos se registran de a uno, como en el mesón. La mejora es un trigger compuesto.

**¿Por qué no pusieron un NOT NULL en PAYMENT.RENTAL_ID en vez del trigger?** No modificamos las tablas de Sakila y la columna ya tiene 5 nulos. El trigger impide nuevos casos sin tocar la estructura.

**¿Cómo se reutilizan en otras aplicaciones?** Las funciones se llaman dentro de un SELECT desde cualquier aplicación (SELECT FN_PUEDE_ARRENDAR(:id) FROM DUAL); los procedimientos con CALL o en un bloque; los procesos mensuales con DBMS_SCHEDULER. Los triggers protegen a todas las aplicaciones a la vez.

**¿Por qué dicen 22 objetos si la tabla suma 20?** Son 20 nombres: 6 funciones, 2 procedimientos, 2 packages, 6 triggers, 2 tablas y 2 secuencias. Cada package tiene especificación y cuerpo, y USER_OBJECTS los cuenta por separado, así que quedan 22.

**¿Cómo verificaron que todo funciona?** Instalamos el script completo sobre un esquema recién creado: 22 objetos VALID, USER_ERRORS vacío, 33 cifras OK. Cada objeto tiene una prueba que termina en ROLLBACK.

## E. Relacional y no relacional

**¿Cuál es la diferencia principal?** El relacional reparte una entidad en tablas normalizadas y la integridad la garantiza el motor con PK, FK y CHECK. El de documentos guarda la entidad junta, con subdocumentos y arreglos, y la integridad entre colecciones la escribe el código.

**Muestra un ejemplo concreto.** Película-actor: en Oracle son FILM, FILM_ACTOR y ACTOR con dos JOIN. En MongoDB el reparto vive dentro de la película como arreglo actors, y se lee con un findOne. Conservamos las 5.462 relaciones.

**¿Qué se pierde al pasar a MongoDB?** Las claves foráneas. El mapeo automático perdió 5 idiomas y 1 ciudad que nadie referenciaba, y trajo 2 pagos y 1 copia de prueba sin aviso. Por eso verificamos cada cifra contra Oracle y protegemos los borrados con filtros.

**¿Qué es una referencia extendida?** Guardar el id y los campos que se muestran (el nombre del actor) dentro del documento, mientras el catálogo sigue siendo la fuente de verdad. Evita un $lookup en la lectura frecuente, a cambio de propagar los cambios de nombre.

**¿MongoDB tiene transacciones?** Cada escritura sobre un documento es atómica: por eso el arriendo y su pago entran juntos con un $push. Entre varios documentos existen transacciones, pero hay que pedirlas.

## F. Por qué el modelo de documentos

**¿Cuáles son los cuatro tipos de NoSQL?** Clave-valor, columnar, grafos y documentos.

**¿Por qué documentos y no los otros?** Clave-valor solo busca por clave y Sakila consulta por categoría, actor y fechas. Columnar está pensada para escrituras masivas que Sakila no tiene. Grafos serviría solo para película-actor. El negocio es jerárquico: cliente con arriendos y pagos, película con reparto, tienda con copias.

**¿Cómo decidieron qué embeber y qué referenciar?** Embeber si la relación es 1:1 o 1:pocos y se lee junta (el pago en su arriendo, la dirección en el cliente). Referenciar si es muchos a muchos o un catálogo que debe existir solo (actor, idioma). Referencia extendida si se necesitan las dos cosas.

**¿Por qué eliminaron location?** Comprobamos que cada una de las 603 direcciones la usa una sola entidad. Por eso la dirección quedó dentro del cliente, la tienda o el encargado, y la colección sobraba.

**¿Hay riesgo con documentos que crecen?** El límite es 16 MB por documento. El cliente con más arriendos tiene 46, lejos del límite; si el negocio creciera, los arriendos antiguos irían a una colección de historial.

## G. Operaciones CRUD

**Resume el flujo del mesón.** Read: fecha de corte, buscar al cliente, ver si puede arrendar, su categoría favorita y copias libres. Create: el arriendo con su pago con $push. Update: la devolución tarde con arrayFilters y multa con tope. Delete: un deleteOne protegido que no borra a un cliente con historial, y $pull para anular el arriendo de prueba.

**¿Cómo replicaron FN_PUEDE_ARRENDAR en MongoDB?** Con una agregación: $filter saca las copias sin devolver del cliente, $lookup trae el plazo de cada película desde store y film, y $dateDiff cuenta los días de calendario. Da lo mismo que Oracle: MARY SMITH puede, el cliente 554 tiene ATRASO.

**¿Qué hace arrayFilters?** Permite actualizar solo los elementos del arreglo que cumplen una condición; aquí, solo el arriendo 16050 dentro de los arriendos del cliente.

**¿Cómo se protege un borrado sin FK?** Con el filtro: deleteOne({ customerId: 1, rentals: { $size: 0 } }) solo borra si el cliente no tiene arriendos. Para MARY SMITH devuelve deletedCount: 0.

**¿Para qué sirven los índices?** Los únicos (filmId, customerId) hacen el papel de las PK. El multikey sobre actors.actorId permite buscar las películas de un actor sin recorrer las 1.000; el plan de ejecución muestra IXSCAN.

## H. Conclusiones y recomendaciones

**¿Qué aprendieron?** Que la regla debe vivir donde nadie la pueda saltar (triggers y FK en Oracle), que cada motor se usa donde rinde, y que un modelo de documentos se diseña relación por relación, no se copia tabla por tabla.

**¿Qué incoherencia encontraron en los datos?** Dos tiendas físicas, pero los 599 clientes viven en 108 países y solo 5 en Canadá o Australia. Como videoclub local no cuadra; como servicio de arriendo a distancia sí, y entonces el plazo debería contar el envío.

**¿Qué mejorarían?** Programar el proceso mensual con DBMS_SCHEDULER, un trigger compuesto para arriendos de varias filas, auditoría de fila con :OLD y :NEW, validadores $jsonSchema en MongoDB y una sincronización periódica entre Oracle y MongoDB con sus verificaciones.
"""


def limpiar_metadatos(docx: Path):
    """Propiedades del documento con el título y los autores del grupo."""
    import re
    import zipfile
    autores = "Gabriel Sandoval, Simón Inostroza, Catalina Lobos"
    with zipfile.ZipFile(docx) as z:
        partes = {n: z.read(n) for n in z.namelist()}
    core = partes["docProps/core.xml"].decode("utf-8")
    core = re.sub(r"<dc:title>.*?</dc:title>|<dc:title/>", "<dc:title>Guía de defensa</dc:title>", core)
    core = re.sub(r"<dc:creator>.*?</dc:creator>|<dc:creator/>", f"<dc:creator>{autores}</dc:creator>", core)
    core = re.sub(r"<cp:keywords>.*?</cp:keywords>|<cp:keywords/>", "", core)
    partes["docProps/core.xml"] = core.encode("utf-8")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "informe"))
    from orden_ooxml import arreglar_docx
    partes = arreglar_docx(partes)
    with zipfile.ZipFile(docx, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in partes.items():
            z.writestr(n, d)


def main():
    ref, salida = sys.argv[1], sys.argv[2]
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(GUIA)
        md = f.name
    subprocess.run(["pandoc", md, "-o", salida, f"--reference-doc={ref}"], check=True)
    Path(md).unlink()
    limpiar_metadatos(Path(salida))
    print("guía lista:", salida)


if __name__ == "__main__":
    main()
