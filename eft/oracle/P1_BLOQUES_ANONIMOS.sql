PROMPT Bloques anónimos de análisis: tipos compuestos, cursores y excepciones

/*
================================================================================
BLOQUE 1. DIAGNÓSTICO DE PAGOS SIN ARRIENDO
================================================================================
¿A qué problema responde?
    PAYMENT.RENTAL_ID acepta nulos, así que puede entrar un pago que no dice a
    qué arriendo corresponde. Queremos saber cuántos hay y cuánta plata suman.
¿Qué dicen los datos?
    Son 5 de 16.049 pagos (H1). Pocos, pero no deberían existir.
Supuestos:
    El bloque solo lee. Los dos SELECT INTO usan COUNT y NVL(SUM), que siempre
    devuelven una fila, así que no hace falta una sección EXCEPTION.
Qué hicimos después:
    TRG_VALIDA_PAGO_RENTAL rechaza cualquier pago nuevo que llegue sin arriendo.
Hallazgo e indicador:
    H1, indicadores IE1.1.1 e IE1.3.1
*/
DECLARE
    V_COUNT_REAL   NUMBER;
    V_SUM_REAL     NUMBER;
    V_COUNT_NULL   NUMBER;
    V_SUM_NULL     NUMBER;
    V_COUNT_TOTAL  NUMBER;
    V_SUM_TOTAL    NUMBER;
BEGIN
    SELECT COUNT(*), NVL(SUM(P.AMOUNT), 0)
    INTO V_COUNT_REAL, V_SUM_REAL
    FROM PAYMENT P
    JOIN RENTAL R ON P.RENTAL_ID = R.RENTAL_ID;

    SELECT COUNT(*), NVL(SUM(P.AMOUNT), 0)
    INTO V_COUNT_NULL, V_SUM_NULL
    FROM PAYMENT P
    LEFT JOIN RENTAL R ON P.RENTAL_ID = R.RENTAL_ID
    WHERE R.RENTAL_ID IS NULL;

    V_COUNT_TOTAL := V_COUNT_REAL + V_COUNT_NULL;
    V_SUM_TOTAL   := V_SUM_REAL   + V_SUM_NULL;

    DBMS_OUTPUT.PUT_LINE('===== DIAGNÓSTICO DE PAGOS SIN ARRIENDO =====');
    DBMS_OUTPUT.PUT_LINE('Pagos asociados a un arriendo : ' || V_COUNT_REAL);
    DBMS_OUTPUT.PUT_LINE('Monto de esos pagos (USD)     : ' || TO_CHAR(V_SUM_REAL, 'FM999G999D00'));
    DBMS_OUTPUT.PUT_LINE('Pagos sin arriendo            : ' || V_COUNT_NULL);
    DBMS_OUTPUT.PUT_LINE('Monto sin trazabilidad (USD)  : ' || TO_CHAR(V_SUM_NULL, 'FM999G999D00'));
    DBMS_OUTPUT.PUT_LINE('Pagos en total                : ' || V_COUNT_TOTAL);
    DBMS_OUTPUT.PUT_LINE('Monto total (USD)             : ' || TO_CHAR(V_SUM_TOTAL, 'FM999G999D00'));
END;
/


/*
================================================================================
BLOQUE 2. RESPONSABILIDAD DE LOS CLIENTES POR TIENDA
================================================================================
¿A qué problema responde?
    Queremos saber qué tan puntuales son los clientes de cada tienda. Sin ese
    dato no se puede premiar al que devuelve a tiempo ni saber dónde actuar.
¿Qué dicen los datos?
    De 15.861 devoluciones, el 45,8% llegó tarde (H3). Las dos tiendas dan casi
    lo mismo, así que el problema está en la política y no en una sucursal.
Supuestos:
    Usamos la fecha de corte de FN_FECHA_CORTE (14/02/2006 15:16:03), la misma
    de todos los objetos del proyecto.
    Contamos días de calendario, igual que Sakila al cobrar:
    TRUNC(fecha final) - TRUNC(RENTAL_DATE). Con esa regla calzan los cobros.
    Un arriendo que sigue sin devolver no cuenta como tarde ni como a tiempo;
    va en su propio contador.
Qué hicimos después:
    Clasificar a los clientes con medallas, además de multarlos
    (PKG_RESPONSABILIDAD_CLIENTE y la tabla CLIENTE_MEDALLA).
Hallazgo e indicador:
    H3, indicadores IE1.1.1, IE1.2.1 e IE1.3.1
*/
DECLARE
    FECHA_DE_CORTE CONSTANT DATE := FN_FECHA_CORTE;

    -- RECORD: un arriendo de un cliente, con los días que lo tuvo
    TYPE R_CLIENTE IS RECORD(
        CUSTOMER_ID        CUSTOMER.CUSTOMER_ID%TYPE,
        RENTAL_ID          RENTAL.RENTAL_ID%TYPE,
        RENTAL_DATE        RENTAL.RENTAL_DATE%TYPE,
        RETURN_DATE        RENTAL.RETURN_DATE%TYPE,
        RENTAL_DURATION    FILM.RENTAL_DURATION%TYPE,
        DIAS_TRANSCURRIDOS NUMBER
    );

    -- RECORD: identificación y ubicación de una tienda
    TYPE R_TIENDA IS RECORD(
        STORE_ID STORE.STORE_ID%TYPE,
        CIUDAD   CITY.CITY%TYPE,
        PAIS     COUNTRY.COUNTRY%TYPE
    );

    -- RECORD: acumuladores de una tienda; el mismo tipo sirve para el total
    TYPE R_RESUMEN_TIENDA IS RECORD(
        TIENDA_ID          STORE.STORE_ID%TYPE,
        CIUDAD             CITY.CITY%TYPE,
        PAIS               COUNTRY.COUNTRY%TYPE,
        ENTREGAS_TOTALES   NUMBER := 0,
        ENTREGA_MISMO_DIA  NUMBER := 0,
        ENTREGA_TARDIA     NUMBER := 0,
        ENTREGA_MUY_TARDIA NUMBER := 0,
        NO_ENTREGO         NUMBER := 0,
        ENTREGA_EN_PLAZO   NUMBER := 0
    );

    -- CURSOR CON PARÁMETRO: arriendos de una tienda
    CURSOR C_CLIENTES(P_STORE_ID STORE.STORE_ID%TYPE) IS
        SELECT R.CUSTOMER_ID,
               R.RENTAL_ID,
               R.RENTAL_DATE,
               R.RETURN_DATE,
               F.RENTAL_DURATION,
               TRUNC(NVL(R.RETURN_DATE, FECHA_DE_CORTE)) - TRUNC(R.RENTAL_DATE) AS DIAS_TRANSCURRIDOS
        FROM RENTAL R
        JOIN INVENTORY I ON R.INVENTORY_ID = I.INVENTORY_ID
        JOIN FILM F      ON F.FILM_ID      = I.FILM_ID
        WHERE I.STORE_ID = P_STORE_ID;

    -- CURSOR SIN PARÁMETROS: tiendas y su ubicación
    CURSOR C_TIENDAS IS
        SELECT ST.STORE_ID,
               CI.CITY,
               CO.COUNTRY
        FROM STORE ST
        JOIN ADDRESS AD ON ST.ADDRESS_ID = AD.ADDRESS_ID
        JOIN CITY CI    ON AD.CITY_ID    = CI.CITY_ID
        JOIN COUNTRY CO ON CO.COUNTRY_ID = CI.COUNTRY_ID
        ORDER BY ST.STORE_ID;

    V_CLIENTE        R_CLIENTE;
    V_TIENDA         R_TIENDA;
    V_RESUMEN_TIENDA R_RESUMEN_TIENDA;   -- acumulador de la tienda en curso
    V_RESUMEN_TOTAL  R_RESUMEN_TIENDA;   -- acumulador de ambas tiendas
    V_RESUMEN_VACIO  R_RESUMEN_TIENDA;   -- plantilla en blanco para reiniciar
    V_DEVUELTAS      NUMBER;
BEGIN
    DBMS_OUTPUT.PUT_LINE('===== RESPONSABILIDAD DE LOS CLIENTES =====');
    DBMS_OUTPUT.PUT_LINE('Fecha de corte: ' || TO_CHAR(FECHA_DE_CORTE, 'DD/MM/YYYY HH24:MI:SS'));

    -- LOOP EXTERNO: recorre las tiendas
    OPEN C_TIENDAS;
    LOOP
        FETCH C_TIENDAS INTO V_TIENDA;
        EXIT WHEN C_TIENDAS%NOTFOUND;

        V_RESUMEN_TIENDA           := V_RESUMEN_VACIO;
        V_RESUMEN_TIENDA.TIENDA_ID := V_TIENDA.STORE_ID;
        V_RESUMEN_TIENDA.CIUDAD    := V_TIENDA.CIUDAD;
        V_RESUMEN_TIENDA.PAIS      := V_TIENDA.PAIS;

        -- LOOP INTERNO: recorre los arriendos de esa tienda
        OPEN C_CLIENTES(V_TIENDA.STORE_ID);
        LOOP
            FETCH C_CLIENTES INTO V_CLIENTE;
            EXIT WHEN C_CLIENTES%NOTFOUND;

            V_RESUMEN_TIENDA.ENTREGAS_TOTALES := V_RESUMEN_TIENDA.ENTREGAS_TOTALES + 1;

            IF V_CLIENTE.RETURN_DATE IS NULL THEN
                -- Sin devolver a la fecha de corte
                V_RESUMEN_TIENDA.NO_ENTREGO := V_RESUMEN_TIENDA.NO_ENTREGO + 1;
            ELSIF V_CLIENTE.DIAS_TRANSCURRIDOS <= V_CLIENTE.RENTAL_DURATION THEN
                V_RESUMEN_TIENDA.ENTREGA_EN_PLAZO := V_RESUMEN_TIENDA.ENTREGA_EN_PLAZO + 1;
            ELSE
                V_RESUMEN_TIENDA.ENTREGA_TARDIA := V_RESUMEN_TIENDA.ENTREGA_TARDIA + 1;
            END IF;

            -- Entre las devueltas, contamos aparte las del mismo día y las que
            -- pasaron el doble del plazo
            IF V_CLIENTE.RETURN_DATE IS NOT NULL THEN
                IF V_CLIENTE.DIAS_TRANSCURRIDOS = 0 THEN
                    V_RESUMEN_TIENDA.ENTREGA_MISMO_DIA := V_RESUMEN_TIENDA.ENTREGA_MISMO_DIA + 1;
                ELSIF V_CLIENTE.DIAS_TRANSCURRIDOS > V_CLIENTE.RENTAL_DURATION * 2 THEN
                    V_RESUMEN_TIENDA.ENTREGA_MUY_TARDIA := V_RESUMEN_TIENDA.ENTREGA_MUY_TARDIA + 1;
                END IF;
            END IF;
        END LOOP;
        CLOSE C_CLIENTES;

        V_DEVUELTAS := V_RESUMEN_TIENDA.ENTREGA_EN_PLAZO + V_RESUMEN_TIENDA.ENTREGA_TARDIA;

        DBMS_OUTPUT.PUT_LINE(' ');
        DBMS_OUTPUT.PUT_LINE('=== TIENDA ' || V_RESUMEN_TIENDA.TIENDA_ID || ' | '
                             || V_RESUMEN_TIENDA.CIUDAD || ', ' || V_RESUMEN_TIENDA.PAIS || ' ===');
        DBMS_OUTPUT.PUT_LINE('Arriendos                : ' || V_RESUMEN_TIENDA.ENTREGAS_TOTALES);
        DBMS_OUTPUT.PUT_LINE('Devueltos en plazo       : ' || V_RESUMEN_TIENDA.ENTREGA_EN_PLAZO);
        DBMS_OUTPUT.PUT_LINE('Devueltos tarde          : ' || V_RESUMEN_TIENDA.ENTREGA_TARDIA
                             || ' (' || TO_CHAR(ROUND(V_RESUMEN_TIENDA.ENTREGA_TARDIA * 100 / V_DEVUELTAS, 1), 'FM990D0')
                             || '% de los devueltos)');
        DBMS_OUTPUT.PUT_LINE('Sin devolver al corte    : ' || V_RESUMEN_TIENDA.NO_ENTREGO);
        DBMS_OUTPUT.PUT_LINE('  devueltos el mismo día : ' || V_RESUMEN_TIENDA.ENTREGA_MISMO_DIA);
        DBMS_OUTPUT.PUT_LINE('  más del doble del plazo: ' || V_RESUMEN_TIENDA.ENTREGA_MUY_TARDIA);

        V_RESUMEN_TOTAL.ENTREGAS_TOTALES   := V_RESUMEN_TOTAL.ENTREGAS_TOTALES   + V_RESUMEN_TIENDA.ENTREGAS_TOTALES;
        V_RESUMEN_TOTAL.ENTREGA_MISMO_DIA  := V_RESUMEN_TOTAL.ENTREGA_MISMO_DIA  + V_RESUMEN_TIENDA.ENTREGA_MISMO_DIA;
        V_RESUMEN_TOTAL.ENTREGA_TARDIA     := V_RESUMEN_TOTAL.ENTREGA_TARDIA     + V_RESUMEN_TIENDA.ENTREGA_TARDIA;
        V_RESUMEN_TOTAL.ENTREGA_MUY_TARDIA := V_RESUMEN_TOTAL.ENTREGA_MUY_TARDIA + V_RESUMEN_TIENDA.ENTREGA_MUY_TARDIA;
        V_RESUMEN_TOTAL.NO_ENTREGO         := V_RESUMEN_TOTAL.NO_ENTREGO         + V_RESUMEN_TIENDA.NO_ENTREGO;
        V_RESUMEN_TOTAL.ENTREGA_EN_PLAZO   := V_RESUMEN_TOTAL.ENTREGA_EN_PLAZO   + V_RESUMEN_TIENDA.ENTREGA_EN_PLAZO;
    END LOOP;
    CLOSE C_TIENDAS;

    V_DEVUELTAS := V_RESUMEN_TOTAL.ENTREGA_EN_PLAZO + V_RESUMEN_TOTAL.ENTREGA_TARDIA;

    DBMS_OUTPUT.PUT_LINE(' ');
    DBMS_OUTPUT.PUT_LINE('=== AMBAS TIENDAS ===');
    DBMS_OUTPUT.PUT_LINE('Arriendos                : ' || V_RESUMEN_TOTAL.ENTREGAS_TOTALES);
    DBMS_OUTPUT.PUT_LINE('Devueltos en plazo       : ' || V_RESUMEN_TOTAL.ENTREGA_EN_PLAZO);
    DBMS_OUTPUT.PUT_LINE('Devueltos tarde          : ' || V_RESUMEN_TOTAL.ENTREGA_TARDIA
                         || ' (' || TO_CHAR(ROUND(V_RESUMEN_TOTAL.ENTREGA_TARDIA * 100 / V_DEVUELTAS, 1), 'FM990D0')
                         || '% de los devueltos)');
    DBMS_OUTPUT.PUT_LINE('Sin devolver al corte    : ' || V_RESUMEN_TOTAL.NO_ENTREGO);
    DBMS_OUTPUT.PUT_LINE('  devueltos el mismo día : ' || V_RESUMEN_TOTAL.ENTREGA_MISMO_DIA);
    DBMS_OUTPUT.PUT_LINE('  más del doble del plazo: ' || V_RESUMEN_TOTAL.ENTREGA_MUY_TARDIA);
EXCEPTION
    -- Red de seguridad: cerramos los cursores antes de informar el error
    WHEN OTHERS THEN
        IF C_CLIENTES%ISOPEN THEN CLOSE C_CLIENTES; END IF;
        IF C_TIENDAS%ISOPEN  THEN CLOSE C_TIENDAS;  END IF;
        DBMS_OUTPUT.PUT_LINE('ERROR INESPERADO: ' || SQLERRM);
END;
/


/*
================================================================================
BLOQUE 3. COPIAS FUERA DE TIENDA Y RIESGO DE LA MULTA SIN TOPE
================================================================================
¿A qué problema responde?
    Sakila cobra 1 USD por día de atraso, sin límite, y nunca cobra la copia
    perdida aunque FILM.REPLACEMENT_COST existe. Llega un punto en que la multa
    vale más que la película y al cliente le sale más barato quedársela. El
    bloque ordena las copias que están fuera según su atraso y marca ese punto.
¿Qué dicen los datos?
    Al corte hay 183 copias fuera. 182 se arrendaron el último día del dataset y
    siguen en plazo. Solo una está vencida: una copia de ACADEMY DINOSAUR con 171
    días de atraso, que debe 171 USD por una película de 20,99 (H9). Hoy es un
    solo caso; lo preocupante es que la multa no tenga techo.
Supuestos:
    Misma fecha de corte y mismo conteo de días que el bloque 2.
    Una copia con atraso de 0 o menos sigue en plazo; no la contamos como perdida.
    Tomamos REPLACEMENT_COST como valor de la copia, porque la base no guarda el
    precio de compra.
    Las 5 bandas y sus acciones son la política de cobranza que proponemos.
Qué hicimos después:
    FN_MULTA_CON_TOPE y TRG_TOPE_MULTA_DEVOLUCION dejan la multa con tope en el
    costo de la copia.
Hallazgo e indicador:
    H9, indicadores IE1.1.1, IE1.2.1 e IE1.3.1
*/
DECLARE
    -- CONSTANTES DE POLÍTICA
    FECHA_DE_CORTE CONSTANT DATE   := FN_FECHA_CORTE;
    MULTA_DIARIA   CONSTANT NUMBER := 1;   -- 1 USD por cada día de atraso

    -- RECORD: identificación y ubicación de la tienda
    TYPE R_TIENDA IS RECORD(
        STORE_ID STORE.STORE_ID%TYPE,
        CIUDAD   CITY.CITY%TYPE,
        PAIS     COUNTRY.COUNTRY%TYPE
    );

    -- RECORD: una copia fuera de tienda (arriendo sin devolución)
    TYPE R_FUGA IS RECORD(
        RENTAL_ID        RENTAL.RENTAL_ID%TYPE,
        CUSTOMER_ID      RENTAL.CUSTOMER_ID%TYPE,
        INVENTORY_ID     INVENTORY.INVENTORY_ID%TYPE,
        TITULO           FILM.TITLE%TYPE,
        REPLACEMENT_COST FILM.REPLACEMENT_COST%TYPE,
        RENTAL_DATE      RENTAL.RENTAL_DATE%TYPE,
        RENTAL_DURATION  FILM.RENTAL_DURATION%TYPE,
        DIAS_ATRASO      NUMBER
    );

    -- RECORD: resumen acumulado; sirve por tienda y para el total
    TYPE R_RESUMEN IS RECORD(
        TIENDA_ID           STORE.STORE_ID%TYPE,
        CIUDAD              CITY.CITY%TYPE,
        PAIS                COUNTRY.COUNTRY%TYPE,
        GERENTE             VARCHAR2(100),
        COPIAS_FUERA        NUMBER := 0,   -- todas las no devueltas
        COPIAS_VIGENTES     NUMBER := 0,   -- plazo aún no vencido al corte
        COPIAS_FUGADAS      NUMBER := 0,   -- vencidas al corte
        CAPITAL_PERDIDO     NUMBER := 0,   -- REPLACEMENT_COST de las vencidas
        MULTA_TEORICA       NUMBER := 0,   -- multa sin tope de las vencidas
        CASOS_MULTA_ABSURDA NUMBER := 0    -- multa que ya supera el valor de la copia
    );

    -- VARRAY: las 5 bandas de la política de cobranza. Para mover un umbral o
    -- cambiar una acción basta con editar el literal; la lógica queda igual.
    TYPE T_UMBRAL IS VARRAY(5) OF NUMBER;
    TYPE T_BANDA  IS VARRAY(5) OF VARCHAR2(14);
    TYPE T_ACCION IS VARRAY(5) OF VARCHAR2(42);
    TYPE T_MONTO  IS VARRAY(5) OF NUMBER;

    -- Límite superior de días de atraso de cada banda
    V_UMBRAL T_UMBRAL := T_UMBRAL(0, 30, 90, 180, 999999);

    V_BANDA  T_BANDA  := T_BANDA('VIGENTE',
                                 'RECUPERABLE',
                                 'DUDOSA',
                                 'PERDIDA',
                                 'INCOBRABLE');

    V_ACCION T_ACCION := T_ACCION('Sin acción, plazo no vencido',
                                  'Recordatorio y cobro de multa',
                                  'Contacto directo, último aviso',
                                  'Facturar reposición al cliente',
                                  'Castigar activo y bloquear cliente');

    V_CONTEO  T_MONTO := T_MONTO(0, 0, 0, 0, 0);  -- copias por banda
    V_CAPITAL T_MONTO := T_MONTO(0, 0, 0, 0, 0);  -- valor de reposición por banda
    V_MULTA   T_MONTO := T_MONTO(0, 0, 0, 0, 0);  -- multa teórica por banda

    -- CURSOR SIN PARÁMETROS: tiendas y su ubicación
    CURSOR C_TIENDAS IS
        SELECT ST.STORE_ID,
               CI.CITY,
               CO.COUNTRY
        FROM STORE ST
        JOIN ADDRESS AD ON ST.ADDRESS_ID = AD.ADDRESS_ID
        JOIN CITY CI    ON AD.CITY_ID    = CI.CITY_ID
        JOIN COUNTRY CO ON CO.COUNTRY_ID = CI.COUNTRY_ID
        ORDER BY ST.STORE_ID;

    -- CURSOR CON PARÁMETRO: copias sin devolver de una tienda. Se abre una vez
    -- por cada tienda del cursor externo, y así los dos loops trabajan a la vez.
    CURSOR C_FUGAS(P_STORE_ID STORE.STORE_ID%TYPE) IS
        SELECT R.RENTAL_ID,
               R.CUSTOMER_ID,
               I.INVENTORY_ID,
               F.TITLE,
               F.REPLACEMENT_COST,
               R.RENTAL_DATE,
               F.RENTAL_DURATION,
               TRUNC(FECHA_DE_CORTE) - TRUNC(R.RENTAL_DATE) - F.RENTAL_DURATION AS DIAS_ATRASO
        FROM RENTAL R
        JOIN INVENTORY I ON R.INVENTORY_ID = I.INVENTORY_ID
        JOIN FILM F      ON F.FILM_ID      = I.FILM_ID
        WHERE R.RETURN_DATE IS NULL
          AND I.STORE_ID = P_STORE_ID
        ORDER BY DIAS_ATRASO DESC;

    -- EXCEPCIONES DEFINIDAS POR EL USUARIO
    -- La multa ya pasó el valor de la copia. Para Oracle no hay error, pero para
    -- el negocio es justo el defecto de la política de cobro.
    E_MULTA_SUPERA_VALOR EXCEPTION;
    -- Una tienda sin copias fuera. Es buena noticia y la informamos aparte.
    E_TIENDA_SIN_FUGAS EXCEPTION;

    V_TIENDA      R_TIENDA;
    V_FUGA        R_FUGA;
    V_RES_TDA     R_RESUMEN;   -- acumulador de la tienda en curso
    V_RES_GLOB    R_RESUMEN;   -- acumulador global
    V_VACIO       R_RESUMEN;   -- plantilla en blanco para reiniciar
    V_RATIO       NUMBER;      -- multa / valor de la copia
    V_MULTA_COPIA NUMBER;
BEGIN
    DBMS_OUTPUT.PUT_LINE('================================================================');
    DBMS_OUTPUT.PUT_LINE(' COPIAS FUERA DE TIENDA Y RIESGO DE LA MULTA SIN TOPE');
    DBMS_OUTPUT.PUT_LINE(' Fecha de corte: ' || TO_CHAR(FECHA_DE_CORTE, 'DD/MM/YYYY HH24:MI:SS'));
    DBMS_OUTPUT.PUT_LINE('================================================================');

    -- LOOP EXTERNO: recorre las tiendas
    OPEN C_TIENDAS;
    LOOP
        FETCH C_TIENDAS INTO V_TIENDA;
        EXIT WHEN C_TIENDAS%NOTFOUND;

        V_RES_TDA           := V_VACIO;
        V_RES_TDA.TIENDA_ID := V_TIENDA.STORE_ID;
        V_RES_TDA.CIUDAD    := V_TIENDA.CIUDAD;
        V_RES_TDA.PAIS      := V_TIENDA.PAIS;

        -- EXCEPCIONES PREDEFINIDAS: NO_DATA_FOUND y TOO_MANY_ROWS.
        -- Por la dependencia circular STORE <-> STAFF una tienda podría quedar
        -- sin gerente. El bloque anidado lo resuelve y seguimos con las demás.
        BEGIN
            SELECT S.FIRST_NAME || ' ' || S.LAST_NAME
            INTO V_RES_TDA.GERENTE
            FROM STORE ST
            JOIN STAFF S ON S.STAFF_ID = ST.MANAGER_STAFF_ID
            WHERE ST.STORE_ID = V_TIENDA.STORE_ID;
        EXCEPTION
            WHEN NO_DATA_FOUND THEN
                V_RES_TDA.GERENTE := '(sin gerente asignado)';
            WHEN TOO_MANY_ROWS THEN
                V_RES_TDA.GERENTE := '(más de un gerente registrado)';
        END;

        DBMS_OUTPUT.PUT_LINE(' ');
        DBMS_OUTPUT.PUT_LINE('=== TIENDA ' || V_RES_TDA.TIENDA_ID || ' | '
                             || V_RES_TDA.CIUDAD || ', ' || V_RES_TDA.PAIS || ' ===');
        DBMS_OUTPUT.PUT_LINE('Responsable: ' || V_RES_TDA.GERENTE);

        -- LOOP INTERNO: recorre las copias no devueltas de esta tienda
        OPEN C_FUGAS(V_TIENDA.STORE_ID);
        LOOP
            FETCH C_FUGAS INTO V_FUGA;
            EXIT WHEN C_FUGAS%NOTFOUND;

            V_RES_TDA.COPIAS_FUERA := V_RES_TDA.COPIAS_FUERA + 1;
            V_MULTA_COPIA := GREATEST(V_FUGA.DIAS_ATRASO, 0) * MULTA_DIARIA;

            -- CLASIFICACIÓN CON VARRAY: el EXIT corta en el primer umbral que
            -- cubre el atraso, así cada copia cae en una sola banda.
            FOR I IN 1 .. V_UMBRAL.COUNT LOOP
                IF V_FUGA.DIAS_ATRASO <= V_UMBRAL(I) THEN
                    V_CONTEO(I)  := V_CONTEO(I)  + 1;
                    V_CAPITAL(I) := V_CAPITAL(I) + V_FUGA.REPLACEMENT_COST;
                    V_MULTA(I)   := V_MULTA(I)   + V_MULTA_COPIA;

                    IF I = 1 THEN
                        V_RES_TDA.COPIAS_VIGENTES := V_RES_TDA.COPIAS_VIGENTES + 1;
                    ELSE
                        V_RES_TDA.COPIAS_FUGADAS  := V_RES_TDA.COPIAS_FUGADAS + 1;
                        V_RES_TDA.CAPITAL_PERDIDO := V_RES_TDA.CAPITAL_PERDIDO + V_FUGA.REPLACEMENT_COST;
                        V_RES_TDA.MULTA_TEORICA   := V_RES_TDA.MULTA_TEORICA + V_MULTA_COPIA;
                        DBMS_OUTPUT.PUT_LINE('  Vencida: copia ' || V_FUGA.INVENTORY_ID || ' '
                                             || V_FUGA.TITULO || ', ' || V_FUGA.DIAS_ATRASO
                                             || ' días de atraso, banda ' || V_BANDA(I));
                    END IF;

                    EXIT;
                END IF;
            END LOOP;

            -- BLOQUE ANIDADO: aquí conviven una excepción de Oracle (ZERO_DIVIDE)
            -- y una nuestra (E_MULTA_SUPERA_VALOR). Si salta alguna, pasamos a la
            -- copia siguiente sin cortar el recorrido.
            BEGIN
                V_RATIO := V_MULTA_COPIA / V_FUGA.REPLACEMENT_COST;

                IF V_RATIO > 1 THEN
                    RAISE E_MULTA_SUPERA_VALOR;
                END IF;
            EXCEPTION
                WHEN ZERO_DIVIDE THEN
                    DBMS_OUTPUT.PUT_LINE('  [DATO] Copia ' || V_FUGA.INVENTORY_ID
                                         || ' tiene costo de reposición 0.');
                WHEN E_MULTA_SUPERA_VALOR THEN
                    V_RES_TDA.CASOS_MULTA_ABSURDA := V_RES_TDA.CASOS_MULTA_ABSURDA + 1;
                    DBMS_OUTPUT.PUT_LINE('  ALERTA: la multa (' || V_MULTA_COPIA || ' USD) ya es '
                                         || TO_CHAR(ROUND(V_RATIO, 1), 'FM990D0')
                                         || ' veces el costo de la copia ('
                                         || TO_CHAR(V_FUGA.REPLACEMENT_COST, 'FM990D00') || ' USD)');
            END;
        END LOOP;
        CLOSE C_FUGAS;

        -- EXCEPCIÓN DEFINIDA POR EL USUARIO A NIVEL DE TIENDA
        BEGIN
            IF V_RES_TDA.COPIAS_FUERA = 0 THEN
                RAISE E_TIENDA_SIN_FUGAS;
            END IF;

            DBMS_OUTPUT.PUT_LINE('Copias fuera de la tienda : ' || V_RES_TDA.COPIAS_FUERA);
            DBMS_OUTPUT.PUT_LINE('  - vigentes al corte     : ' || V_RES_TDA.COPIAS_VIGENTES);
            DBMS_OUTPUT.PUT_LINE('  - vencidas al corte     : ' || V_RES_TDA.COPIAS_FUGADAS);
            DBMS_OUTPUT.PUT_LINE('Capital en riesgo (USD)   : ' || TO_CHAR(V_RES_TDA.CAPITAL_PERDIDO, 'FM999G990D00'));
            DBMS_OUTPUT.PUT_LINE('Multa sin tope (USD)      : ' || TO_CHAR(V_RES_TDA.MULTA_TEORICA, 'FM999G990D00'));
            DBMS_OUTPUT.PUT_LINE('Casos con multa > valor   : ' || V_RES_TDA.CASOS_MULTA_ABSURDA);
        EXCEPTION
            WHEN E_TIENDA_SIN_FUGAS THEN
                DBMS_OUTPUT.PUT_LINE('Esta tienda no registra copias pendientes de devolución.');
        END;

        V_RES_GLOB.COPIAS_FUERA        := V_RES_GLOB.COPIAS_FUERA        + V_RES_TDA.COPIAS_FUERA;
        V_RES_GLOB.COPIAS_VIGENTES     := V_RES_GLOB.COPIAS_VIGENTES     + V_RES_TDA.COPIAS_VIGENTES;
        V_RES_GLOB.COPIAS_FUGADAS      := V_RES_GLOB.COPIAS_FUGADAS      + V_RES_TDA.COPIAS_FUGADAS;
        V_RES_GLOB.CAPITAL_PERDIDO     := V_RES_GLOB.CAPITAL_PERDIDO     + V_RES_TDA.CAPITAL_PERDIDO;
        V_RES_GLOB.MULTA_TEORICA       := V_RES_GLOB.MULTA_TEORICA       + V_RES_TDA.MULTA_TEORICA;
        V_RES_GLOB.CASOS_MULTA_ABSURDA := V_RES_GLOB.CASOS_MULTA_ABSURDA + V_RES_TDA.CASOS_MULTA_ABSURDA;
    END LOOP;
    CLOSE C_TIENDAS;

    -- REPORTE POR BANDA: recorrido del VARRAY
    DBMS_OUTPUT.PUT_LINE(' ');
    DBMS_OUTPUT.PUT_LINE('================================================================');
    DBMS_OUTPUT.PUT_LINE(' CLASIFICACIÓN POR ANTIGÜEDAD DEL ATRASO');
    DBMS_OUTPUT.PUT_LINE('================================================================');
    DBMS_OUTPUT.PUT_LINE(RPAD('BANDA', 14) || LPAD('COPIAS', 7) || LPAD('CAPITAL', 11)
                         || LPAD('MULTA', 11) || '  ACCIÓN SUGERIDA');

    FOR I IN 1 .. V_BANDA.COUNT LOOP
        DBMS_OUTPUT.PUT_LINE(RPAD(V_BANDA(I), 14)
                             || LPAD(V_CONTEO(I), 7)
                             || LPAD(TO_CHAR(V_CAPITAL(I), 'FM999G990D00'), 11)
                             || LPAD(TO_CHAR(V_MULTA(I),   'FM999G990D00'), 11)
                             || '  ' || V_ACCION(I));
    END LOOP;

    DBMS_OUTPUT.PUT_LINE(' ');
    DBMS_OUTPUT.PUT_LINE('Bandas definidas: ' || V_UMBRAL.COUNT || ' | Capacidad del VARRAY: ' || V_UMBRAL.LIMIT);

    -- RESUMEN GLOBAL
    DBMS_OUTPUT.PUT_LINE(' ');
    DBMS_OUTPUT.PUT_LINE('================================================================');
    DBMS_OUTPUT.PUT_LINE(' RESUMEN GLOBAL');
    DBMS_OUTPUT.PUT_LINE('================================================================');
    DBMS_OUTPUT.PUT_LINE('Copias fuera de las tiendas : ' || V_RES_GLOB.COPIAS_FUERA);
    DBMS_OUTPUT.PUT_LINE('  vigentes al corte         : ' || V_RES_GLOB.COPIAS_VIGENTES);
    DBMS_OUTPUT.PUT_LINE('  vencidas al corte         : ' || V_RES_GLOB.COPIAS_FUGADAS);
    DBMS_OUTPUT.PUT_LINE('Capital en riesgo (USD)     : ' || TO_CHAR(V_RES_GLOB.CAPITAL_PERDIDO, 'FM999G990D00'));
    DBMS_OUTPUT.PUT_LINE('Multa sin tope (USD)        : ' || TO_CHAR(V_RES_GLOB.MULTA_TEORICA, 'FM999G990D00'));
    DBMS_OUTPUT.PUT_LINE('Casos con multa > valor     : ' || V_RES_GLOB.CASOS_MULTA_ABSURDA);
    DBMS_OUTPUT.PUT_LINE('Sin tope, cada día extra aleja más al cliente de devolver la copia:');
    DBMS_OUTPUT.PUT_LINE('la política de cobro trabaja en contra de recuperar el activo.');
EXCEPTION
    -- RED DE SEGURIDAD: un error que no previmos llega aquí; cerramos los
    -- cursores y lo informamos
    WHEN OTHERS THEN
        IF C_FUGAS%ISOPEN   THEN CLOSE C_FUGAS;   END IF;
        IF C_TIENDAS%ISOPEN THEN CLOSE C_TIENDAS; END IF;
        DBMS_OUTPUT.PUT_LINE('ERROR INESPERADO: ' || SQLERRM);
        DBMS_OUTPUT.PUT_LINE('Código Oracle: ' || SQLCODE);
END;
/
