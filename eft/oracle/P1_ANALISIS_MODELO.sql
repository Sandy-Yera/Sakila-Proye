/*
================================================================================
ANÁLISIS DEL MODELO RELACIONAL DE SAKILA
================================================================================
Esto queda como documentación; no lo aplicamos porque el proyecto no cambia la
estructura original de Sakila. Sí explica varias decisiones de los objetos y del
modelo en MongoDB.

1. Primera forma normal: FILM.SPECIAL_FEATURES
    Guarda una lista en un solo VARCHAR2, por ejemplo
    "Trailers,Commentaries,Deleted Scenes". Para filtrar hay que usar LIKE, nada
    valida que los valores estén bien escritos y no se puede contar cuántas
    películas tienen cada característica.
    Propuesta: un catálogo FEATURE con las 4 características y una tabla puente
    FILM_FEATURE (FILM_ID, FEATURE_ID), igual que CATEGORY y FILM_CATEGORY.
    En MongoDB no hace falta tabla: specialFeatures pasa a ser un arreglo.

2. Tercera forma normal: PAYMENT.CUSTOMER_ID
    Hay una dependencia transitiva PAYMENT_ID -> RENTAL_ID -> CUSTOMER_ID. El
    cliente ya se sabe por el arriendo, y repetirlo en PAYMENT deja que un pago
    quede a nombre de otro cliente.
    RENTAL.CUSTOMER_ID, RENTAL.STAFF_ID y PAYMENT.STAFF_ID se quedan, porque
    dependen de su propia clave: quien despacha y quien cobra pueden ser
    personas distintas.
    Propuesta: RENTAL_ID obligatorio y sacar PAYMENT.CUSTOMER_ID. Hoy RENTAL_ID
    acepta nulos y 5 de 16.049 pagos no tienen arriendo (H1). Mientras tanto,
    TRG_VALIDA_PAGO_RENTAL impide nuevos casos sin tocar la tabla.

3. Integridad referencial: dependencia circular STORE <-> STAFF
    STORE.MANAGER_STAFF_ID apunta a STAFF y STAFF.STORE_ID apunta a STORE, y las
    dos son NOT NULL. No se puede insertar la primera tienda ni su primer
    empleado sin romper la FK de la otra tabla.
    Propuesta: permitir nulos en STORE.MANAGER_STAFF_ID, porque una tienda puede
    quedar un tiempo sin gerente. El bloque 3 ya considera ese caso con
    NO_DATA_FOUND. Más adelante convendría una tabla STORE_MANAGER con fechas de
    inicio y término.

4. Dominio: FILM.RELEASE_YEAR es VARCHAR2(4)
    Un año se guarda como texto. Acepta cualquier valor y complica comparar por
    rango.
*/
