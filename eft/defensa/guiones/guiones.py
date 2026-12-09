"""Texto de los guiones de la defensa, uno por integrante.

Marcas: [[palabra clave]], {{cifra}}, ((indicación de lo que se hace o señala)).
Orden de la presentación: Gabriel 1 a 5, Catalina 6 a 9, Simón 10 a 13, Gabriel 14.
"""

TITULOS = {
    1: ("", "Sakila: de registrar a controlar"),
    2: ("A", "Sakila registra todo, pero no controla nada"),
    3: ("B", "Tres etapas y un resultado medible por cada objetivo"),
    4: ("C", "Un RECORD trae cada copia y un VARRAY la clasifica"),
    5: ("C", "Dos loops anidados y excepciones que avisan del negocio"),
    6: ("D", "Cada regla está escrita una sola vez y se aplica sola"),
    7: ("D", "Packages: lo público se pide, lo privado es la política"),
    8: ("D", "Probado desde cero y listo para otras aplicaciones"),
    9: ("E", "Película-actor: 2 JOIN en Oracle, una lectura en MongoDB"),
    10: ("E", "Mismo negocio, dos formas de guardarlo"),
    11: ("F", "Documentos: Sakila se lee por entidades completas"),
    12: ("G", "Arriendo en el mesón (1 de 2): buscar y validar"),
    13: ("G", "Arriendo en el mesón (2 de 2): crear, devolver y borrar"),
    14: ("H", "Lo que aprendimos y lo que los datos no cuadran"),
}

ORDEN = [("Gabriel", "Diapositivas 1 a 5"), ("Catalina", "Diapositivas 6 a 9"), ("Simón", "Diapositivas 10 a 13"), ("Gabriel", "Diapositiva 14")]

# Lo que dice cada uno justo antes de pasar la palabra
RELEVO = {
    5: "De esa alerta sale la función de multa con tope, y eso ya es la etapa de control. Cata les explica cómo se conectan los objetos.",
    9: "Simón les explica en qué más se diferencian los dos modelos y por qué elegimos documentos.",
    13: "Con esto cerramos el CRUD. Gabriel cierra con las conclusiones.",
}

DIAPOSITIVAS = {
    1: [
        "Buenos días, profe. Somos el grupo G01 de la sección 003D: Catalina Lobos, Simón Inostroza y yo, Gabriel Sandoval.",
        "Les vamos a presentar el proyecto del semestre sobre Sakila, que hicimos en {{tres etapas}}: primero analizamos los datos con [[bloques anónimos]], después llevamos las reglas del negocio a [[objetos PL/SQL]] dentro de Oracle y al final pasamos el negocio a un [[modelo de documentos]] en MongoDB.",
        "((Señala las dos consolas de la derecha.)) Aquí está la misma consulta escrita en los dos motores. Esa comparación, Oracle al lado de MongoDB, la van a ver durante toda la presentación.",
        "Vamos en el orden de la pauta, de la A a la H. Yo parto con el contexto, los objetivos y los bloques PL/SQL; Cata sigue con cómo se integran los objetos en Oracle, y Simón con MongoDB. Al final vuelvo yo con las conclusiones.",
    ],
    2: [
        "Sakila es un videoclub con {{dos tiendas}}: una en Lethbridge, Canadá, y otra en Woodridge, Australia. Entre mayo de {{2005}} y febrero de {{2006}} hizo {{16.044}} arriendos a {{599}} clientes, con {{4.581}} copias de {{1.000}} películas. Y cobra {{1 dólar}} por cada día de atraso, [[sin tope]].",
        "El problema es que la base guarda todo, pero no aplica ninguna regla. Hay {{490}} clientes que arrendaron teniendo otra copia vencida en la casa, {{5}} pagos que no dicen a qué arriendo corresponden, y ninguna tabla guarda quién cambió los datos.",
        "((Señala las cuatro cifras.)) Puesto en plata: el {{30 %}} de lo que entra son [[multas]], {{20.192}} de {{67.417}} dólares. O sea, casi un tercio de la caja depende de que la gente se atrase. Casi la mitad de las devoluciones, el {{45,8 %}}, llega tarde. A {{3.331}} copias todavía les faltan {{35.009}} dólares para pagar lo que costaron.",
        "Y la copia más atrasada ya debe {{171}} dólares por una película que vale {{20,99}}: más de {{8 veces}} su valor. Sin tope, al cliente le conviene quedarse con la película.",
    ],
    3: [
        "Para atacar esto trabajamos en {{tres etapas}}. ((Señala los títulos de arriba.)) En el [[análisis]] usamos bloques anónimos con RECORD, VARRAY, cursores y excepciones para medir los problemas, que en el informe llamamos H1 a H10.",
        "En el [[control]] creamos {{22}} objetos: {{6}} funciones, {{2}} procedimientos, {{2}} packages con su cuerpo, {{6}} triggers, {{2}} tablas y {{2}} secuencias, sin cambiar ninguna tabla de Sakila. Y en la [[migración]] llevamos el negocio a {{7}} colecciones de MongoDB, corregimos lo que dejó el mapeo automático y comparamos cada cifra con Oracle.",
        "((Señala la tabla.)) Cada objetivo terminó con un resultado que se puede medir. Hoy {{583}} de {{599}} clientes pueden arrendar, y los {{16}} bloqueados tienen su motivo: {{15}} están inactivos y {{1}} tiene una copia atrasada. Al cliente puntual lo premiamos con [[medallas]]: {{78}} ORO, {{347}} PLATA y {{174}} BRONCE, cada una con su límite de copias.",
        "La [[multa]] ahora se cobra sola al devolver, con tope en lo que vale la copia. Y la gerencia puede decidir con números: con {{3 días}} más de plazo los atrasos bajan de {{45,8 %}} a {{14 %}}, pero se dejan de cobrar {{16.410}} dólares.",
    ],
    4: [
        "Ahora, cómo los bloques procesan los datos. Este es el bloque {{3}}, el que recorre las copias que no han vuelto a la tienda.",
        "((Señala el código de la izquierda.)) Cada copia llega en un [[RECORD]], R_FUGA, con sus {{8}} datos: el arriendo, el cliente, la copia, el título, el costo de reposición, la fecha, el plazo y los días de atraso. Todo eso llega en un solo [[FETCH]].",
        "((Señala el código de la derecha.)) El [[VARRAY]] de {{5}} posiciones es la política de cobranza: {{5}} bandas, con umbrales de {{0}}, {{30}}, {{90}} y {{180}} días, y la última sin límite. No son cinco por algo técnico; son cinco porque la política tiene cinco bandas. Si la gerencia quiere mover un umbral, se cambia un número y listo.",
        "El [[FOR]] compara el atraso de la copia con cada umbral y corta con [[EXIT]] en el primero que la cubre. Como acumulamos copias, capital y multa por banda, son {{3}} arreglos en vez de {{15}} variables sueltas.",
        "((Señala la salida.)) El resultado real: {{182}} copias todavía en plazo y {{1}} perdida, que vale {{20,99}} y ya acumula {{171}} dólares de multa.",
    ],
    5: [
        "Las preguntas del negocio tienen dos niveles: primero la tienda y después sus copias. Por eso usamos [[dos cursores anidados]]. ((Señala el código.)) El externo, C_TIENDAS, no lleva parámetros. El interno, C_FUGAS, recibe la tienda como [[parámetro]] y se abre una vez por cada tienda.",
        "((Señala la salida.)) Esta es la salida de la tienda {{2}}, en Woodridge: {{91}} copias fuera, {{90}} en plazo y {{1}} vencida, con {{20,99}} dólares de capital en riesgo y {{171}} de multa sin tope.",
        "Las excepciones las separamos en dos grupos. Las [[predefinidas]] de Oracle cubren fallas técnicas: NO_DATA_FOUND si una tienda no tuviera gerente, TOO_MANY_ROWS si tuviera más de uno y ZERO_DIVIDE si una copia costara {{0}}.",
        "Las [[definidas por nosotros]] cubren reglas que Oracle no conoce. E_MULTA_SUPERA_VALOR saltó {{1}} vez, justo con esa copia cuya multa ya es {{8,1}} veces su valor. E_TIENDA_SIN_FUGAS, en cambio, es una buena noticia, no un error. Y en los objetos almacenados usamos RAISE_APPLICATION_ERROR con códigos del {{-20101}} al {{-20304}}.",
        "Si el problema es de una fila o de una tienda, lo maneja un [[bloque anidado]] y el recorrido sigue. Si es algo inesperado, WHEN OTHERS cierra los cursores.",
    ],
    6: [
        "Gracias, Gabriel. En la etapa de control la idea fue que cada regla estuviera escrita {{una sola vez}} y se aplicara sola. ((Señala el diagrama.)) Lo mostramos con tres situaciones del negocio.",
        "Primero, un [[arriendo]] en el mesón. El INSERT en RENTAL dispara TRG_VALIDA_ARRIENDO, un trigger de fila que corre antes de guardar. El trigger no repite la regla: le pregunta a [[FN_PUEDE_ARRENDAR]], que responde SI, INACTIVO, ATRASO o LIMITE según la medalla del cliente y su límite de copias. Si la respuesta no es SI, el trigger rechaza el arriendo con el error {{-20303}} y el motivo.",
        "Segundo, una [[devolución]]. El UPDATE de la fecha de devolución dispara TRG_TOPE_MULTA_DEVOLUCION, que llama a [[FN_MULTA_CON_TOPE]] e inserta el pago con su secuencia. Ese pago dispara a su vez la validación y la auditoría del pago. Con un solo UPDATE corren {{4}} triggers, contando la auditoría del arriendo, y nadie tiene que acordarse de cobrar.",
        "Tercero, el [[cierre del mes]]. PR_PROCESO_MENSUAL llama a SP_ACTUALIZA_MEDALLAS, que calcula la medalla de los {{599}} clientes y la guarda con un solo [[MERGE]]. Usa SAVEPOINT y no hace COMMIT.",
    ],
    7: [
        "Estos objetos los agrupamos en {{2}} [[packages]], uno por área del negocio. ((Señala la izquierda.)) PKG_RESPONSABILIDAD_CLIENTE ve cómo se comporta cada cliente, y PKG_COBRANZA_INVENTARIO es lo que mira la gerencia financiera.",
        "En la especificación, la parte [[pública]], dejamos solo lo que otros pueden llamar: la medalla, el límite, los reportes, la simulación y el proceso del mes. La parte [[privada]] es la política: los umbrales de ORO y PLATA, los límites por medalla y las bandas de cobranza. Eso se cambia recompilando el body, y si alguien de afuera intenta usarlo, Oracle responde PLS-00302.",
        "((Señala la consola.)) Aquí se ve para qué sirve. La gerencia pide simular {{3}} días más de plazo. De {{15.861}} arriendos devueltos, los que llegan tarde bajan de {{7.269}}, el {{45,8 %}}, a {{2.215}}, el {{14 %}}. Pero la multa cobrada cae de {{20.192}} a {{3.782}} dólares: se dejan de cobrar {{16.410}}, casi un cuarto del ingreso.",
        "O sea, menos atrasos a cambio de bastante plata. El package entrega los números; la decisión es de la gerencia.",
        "((Si alcanza el tiempo, señala el texto de abajo.)) Los triggers de [[fila]] leen cada fila con :NEW; los de [[sentencia]] corren una vez por orden, como los de auditoría.",
    ],
    8: [
        "Todo esto lo probamos desde cero. ((Señala la consola de la izquierda.)) Instalamos el script completo sobre un esquema limpio y quedaron {{22}} objetos VALID y {{0}} errores de compilación. Ojo: son {{20}} nombres, pero cada package tiene especificación y cuerpo, y por eso Oracle cuenta {{22}}.",
        "La instalación tarda {{31}} segundos, y las {{33}} cifras del informe dan OK.",
        "((Señala la consola de la derecha.)) Y esto es lo que llamaría una aplicación del mesón: la misma función que usa el trigger, dentro de un [[SELECT]]. Responde que {{583}} clientes pueden arrendar, {{15}} están inactivos y {{1}} tiene atraso.",
        "Un detalle que importa para reutilizarlos: ningún objeto hace [[COMMIT]]. Se suman a la transacción de quien los llame, y el proceso mensual se puede programar con DBMS_SCHEDULER para que el job haga el commit.",
    ],
    9: [
        "Ahora pasamos a la diferencia entre los dos modelos, con un caso muchos a muchos: película y actor. ((Señala la izquierda.)) En Oracle, para saber el reparto de una película hay que unir {{3}} tablas con {{2}} [[JOIN]], porque el reparto vive en la tabla puente FILM_ACTOR.",
        "((Señala la derecha.)) En MongoDB es un solo [[findOne]]: el reparto viaja dentro de la película. Guardamos el id del actor, para poder cruzar con su colección, y su nombre, para mostrarlo sin otra consulta. Eso es una [[referencia extendida]].",
        "El resultado es el mismo en los dos: los {{10}} actores de ACADEMY DINOSAUR. Y no se pierde nada: las {{5.462}} relaciones se conservan, y con un [[índice multikey]] en actors.actorId buscamos las películas de un actor sin recorrer las {{1.000}}.",
    ],
    10: [
        "Gracias, Cata. ((Señala la tabla.)) Aquí está la comparación completa. Oracle trabaja con tablas de [[esquema fijo]] y normalizadas; MongoDB, con documentos que tienen subdocumentos y arreglos, con un [[esquema flexible]].",
        "En Oracle la [[integridad]] la garantiza el motor, con PK, FK, CHECK y triggers. En MongoDB la garantizamos nosotros desde el código, con índices únicos y filtros antes de borrar.",
        "Para leer la ficha de un cliente, en Oracle hay que unir {{6}} tablas: cliente, dirección, ciudad, país, arriendos y pagos. En MongoDB es un findOne, porque los arriendos y los pagos ya vienen adentro.",
        "Cambiar el esquema en Oracle es un ALTER TABLE sobre tablas con datos; en MongoDB basta con agregar el campo en los documentos nuevos. Y en [[transacciones]], Oracle es ACID entre varias tablas, mientras que MongoDB es atómico por documento y, entre documentos, solo si uno lo pide.",
        "((Señala abajo.)) Por eso no reemplazamos una base por la otra. Oracle se queda con lo que no puede fallar: multas, pagos, bloqueos y auditoría. Es la [[fuente de verdad]], y cada cifra de MongoDB la comparamos con ella. MongoDB se queda con lo que se lee completo: la ficha del cliente en el mesón y un catálogo que crece.",
    ],
    11: [
        "¿Y por qué documentos y no otro tipo de NoSQL? ((Señala la lista.)) Revisamos los {{cuatro}}. [[Clave-valor]] solo busca por la clave, y Sakila consulta por categoría, por actor y por fechas. Una base [[columnar]] está pensada para escrituras masivas, y Sakila, con {{16.044}} arriendos, no tiene ese volumen. Una de [[grafos]] serviría para película-actor, pero el resto del negocio no es de relaciones.",
        "Sakila es jerárquico: un cliente tiene sus arriendos y cada arriendo su pago; una película tiene su reparto; una tienda tiene sus copias. Eso se lee junto, y eso es un [[documento]].",
        "((Señala el modelo.)) Quedamos con {{7}} colecciones y una regla para cada relación: [[embebemos]] si es uno a uno o uno a pocos y se lee junto; [[referenciamos]] si es muchos a muchos o un catálogo que existe por sí solo, y usamos referencia extendida cuando hacen falta las dos cosas, como en el reparto.",
    ],
    12: [
        "Para el CRUD no hicimos operaciones sueltas: armamos el flujo de lo que hace el encargado del mesón cuando llega una clienta, en este caso MARY SMITH. ((Señala los pasos de arriba.))",
        "Primero lee. Fija la [[fecha de corte]], la misma que usamos en Oracle, busca a la clienta y revisa si puede arrendar. ((Señala las dos consolas.)) A la izquierda está FN_PUEDE_ARRENDAR en Oracle y a la derecha la misma regla escrita como [[agregación]] en MongoDB: un $filter saca los arriendos sin devolver, dos $lookup buscan la copia y el plazo de la película, y $dateDiff cuenta los días de atraso por calendario, igual que Oracle.",
        "Los dos dan lo mismo: MARY SMITH puede arrendar, y el cliente {{554}}, DWAYNE OLVERA, queda bloqueado por la copia de ACADEMY DINOSAUR, con {{171}} días de atraso.",
        "Después, el flujo ve qué categoría prefiere la clienta, que es Classics, y busca copias libres en la tienda {{1}}. Ella elige ARIZONA BANG, la copia {{167}}.",
    ],
    13: [
        "Después escribe. ((Señala la consola de Create.)) El [[Create]] es un $push: el arriendo {{16050}} entra dentro de la clienta con su pago de {{2,99}} adentro, en una sola escritura atómica. En Oracle eso son {{dos}} INSERT.",
        "((Señala la consola de Update.)) En el [[Update]] la clienta devuelve a los {{5}} días y el plazo era de {{3}}: llega {{2}} días tarde. Con arrayFilters cambiamos solo ese arriendo dentro del arreglo y aplicamos la misma multa con tope que en Oracle: {{2}} dólares, lejos del tope de {{28,99}}, que es lo que vale la copia. El pago final queda en {{4,99}}.",
        "((Señala la consola de Oracle.)) Y FN_MULTA_CON_TOPE, en Oracle, da exactamente los mismos {{2}} dólares.",
        "((Señala la consola de Delete.)) En el [[Delete]], el filtro solo deja borrar a un cliente sin arriendos, así que deletedCount queda en {{0}}: un cliente con historial no se borra. En Oracle eso lo cuidan la FK y el trigger que bloquea el borrado.",
        "Al final, un $pull anula el arriendo de prueba y MARY SMITH vuelve a sus {{32}} arriendos. La base queda como estaba.",
    ],
    14: [
        "Para cerrar, nos quedamos con cuatro ideas. ((Señala la lista.))",
        "La primera: la regla tiene que vivir donde nadie se la pueda saltar. Los [[triggers]] y las [[FK]] de Oracle la cumplen venga de donde venga la operación.",
        "La segunda: cada base hace lo que mejor sabe. Oracle se queda con la plata y los bloqueos; MongoDB, con las fichas completas y un catálogo que crece.",
        "La tercera: los documentos se diseñan, no se copian. El [[mapeo automático]] nos dejó el modelo relacional metido dentro de documentos, y lo tuvimos que rehacer relación por relación.",
        "Y la cuarta: cada objeto responde a una cifra. Comprobamos {{33}} cifras en Oracle y {{147}} verificaciones en MongoDB.",
        "((Señala el recuadro oscuro.)) Pero mirando los datos con ojos de negocio apareció algo que no cuadra. Sakila tiene {{2}} tiendas, y sus {{599}} clientes viven en {{108}} países y {{597}} ciudades. Solo {{5}} viven en Canadá o Australia, donde están las tiendas. Para un videoclub de barrio no tiene sentido: nadie viaja desde Japón a devolver una película en {{3}} días. Para un servicio de arriendo a distancia, sí.",
        "Por eso nuestra recomendación principal es [[confirmar el negocio real]] antes de mover plazos o multas. Si Sakila arrienda a distancia, el plazo debería contar el envío, y eso explicaría parte del {{45,8 %}} de atrasos. Si siguiéramos con el proyecto, lo próximo sería programar el cierre del mes con [[DBMS_SCHEDULER]] y agregar [[validadores]] en MongoDB.",
        "Eso es todo. Muchas gracias, quedamos atentos a sus preguntas.",
    ],
}

PERSONAS = {
    "Gabriel": {"nombre": "Gabriel Sandoval", "archivo": "Guion_Gabriel.pdf", "tramos": [[1, 2, 3, 4, 5], [14]]},
    "Catalina": {"nombre": "Catalina Lobos", "archivo": "Guion_Catalina.pdf", "tramos": [[6, 7, 8, 9]]},
    "Simón": {"nombre": "Simón Inostroza", "archivo": "Guion_Simon.pdf", "tramos": [[10, 11, 12, 13]]},
}
