/*
================================================================================
ANÁLISIS DEL MODELO RELACIONAL DE SAKILA
================================================================================
Lo dejamos documentado y no lo aplicamos: el proyecto no modifica la estructura
original de Sakila. Explica varias decisiones de los objetos y del modelo NoSQL.

1. Primera forma normal: FILM.SPECIAL_FEATURES
    Guarda una lista en un solo VARCHAR2 ("Trailers,Commentaries,Deleted Scenes").
    Impide filtrar sin LIKE, no valida los valores y no permite contar cuántas
    películas tienen cada característica.
    Solución propuesta: catálogo FEATURE con las 4 características y tabla puente
    FILM_FEATURE (FILM_ID, FEATURE_ID), el mismo patrón de CATEGORY y FILM_CATEGORY.
    En MongoDB se resuelve sin tablas: specialFeatures pasa a ser un arreglo.

2. Tercera forma normal: PAYMENT.CUSTOMER_ID
    Dependencia transitiva PAYMENT_ID -> RENTAL_ID -> CUSTOMER_ID: el cliente ya
    se obtiene por el arriendo, y guardarlo de nuevo permite que un pago quede a
    nombre de un cliente distinto al del arriendo.
    RENTAL.CUSTOMER_ID, RENTAL.STAFF_ID y PAYMENT.STAFF_ID se mantienen: dependen
    directamente de su propia clave (quien despacha y quien cobra pueden ser
    personas distintas).
    Solución propuesta: RENTAL_ID obligatorio y eliminar PAYMENT.CUSTOMER_ID.
    Hoy RENTAL_ID acepta nulos y 5 de 16.049 pagos no tienen arriendo (H1):
    TRG_VALIDA_PAGO_RENTAL cierra esa puerta sin cambiar la tabla.

3. Integridad referencial: dependencia circular STORE <-> STAFF
    STORE.MANAGER_STAFF_ID apunta a STAFF y STAFF.STORE_ID apunta a STORE, ambas
    NOT NULL: no se puede insertar el primer registro de ninguna sin violar la
    FK de la otra.
    Solución propuesta: permitir nulos en STORE.MANAGER_STAFF_ID (una tienda
    puede quedar sin gerente un tiempo). El bloque 3 ya contempla ese caso con
    NO_DATA_FOUND. Mejora futura: tabla STORE_MANAGER con vigencia desde y hasta.

4. Dominio: FILM.RELEASE_YEAR es VARCHAR2(4)
    Es un valor numérico y ordenable guardado como texto. Acepta cualquier texto
    y complica las comparaciones por rango.
*/
