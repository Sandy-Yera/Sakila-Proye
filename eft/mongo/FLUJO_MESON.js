// =====================================================================
// PARTE 5. Flujo de negocio completo: un arriendo en el mesón de la tienda 1
// =====================================================================
// Simula lo que hace el encargado del mesón cuando llega un cliente, usando
// las 4 operaciones CRUD sobre el modelo final de 7 colecciones:
//   PASO 0  READ    fecha de corte del dataset         (Oracle: FN_FECHA_CORTE)
//   PASO 1  READ    buscar al cliente                  (Oracle: SELECT ... FROM CUSTOMER)
//   PASO 2  READ    ¿puede arrendar?                   (Oracle: FN_PUEDE_ARRENDAR)
//   PASO 3  READ    recomendación por categoría favorita
//   PASO 4  READ    copias disponibles en la tienda    (Oracle: INVENTORY sin RENTAL abierto)
//   PASO 5  CREATE  registrar el arriendo y su pago    (Oracle: INSERT en RENTAL y PAYMENT)
//   PASO 6  UPDATE  devolución tarde y multa con tope  (Oracle: FN_MULTA_CON_TOPE y
//                                                        TRG_TOPE_MULTA_DEVOLUCION)
//   PASO 7  DELETE  borrado protegido y anulación      (Oracle: TRG_BLOQUEA_BORRADO_RENTAL)
//   PASO 8  READ    la base queda como estaba
//
// Requisito: haber corrido las PARTES 1 a 4 (modelo final de 7 colecciones).
// Se puede correr las veces que se quiera: el PASO 7 deja la base como estaba.
// =====================================================================
db = db.getSiblingDB('sakila');

const TIENDA = 1;          // mesón de Lethbridge, Canadá
const CLIENTE = 1;         // MARY SMITH, cliente de la tienda 1
const CLIENTE_ATRASO = 554; // cliente con la única copia vencida del dataset (H9)
const MULTA_DIARIA = 1;    // 1 USD por día de calendario de atraso

function titulo(t) { print('\n' + '='.repeat(72) + '\n' + t + '\n' + '='.repeat(72)); }

// Si una corrida anterior quedó a medias, quitamos su arriendo de prueba
db.customer.updateOne({ customerId: CLIENTE }, { $pull: { rentals: { rentalId: { $gt: 16049 } } } });


// ---------------------------------------------------------------------
// PASO 0. READ: fecha de corte = último arriendo registrado
// Igual que FN_FECHA_CORTE: no se escribe a mano, se lee de los datos.
// ---------------------------------------------------------------------
titulo('PASO 0. READ: fecha de corte');
const corte = db.customer.aggregate([
  { $unwind: '$rentals' },
  { $group: { _id: null, fechaCorte: { $max: '$rentals.rentalDate' } } }
]).toArray()[0].fechaCorte;
print('Fecha de corte: ' + corte.toISOString());


// ---------------------------------------------------------------------
// PASO 1. READ: el encargado busca al cliente por su apellido
// find con proyección: solo los campos que el mesón necesita ver, y el
// número de arriendos calculado con $size sobre el arreglo embebido.
// Usa el índice { storeId: 1, active: 1 }.
// ---------------------------------------------------------------------
titulo('PASO 1. READ: buscar al cliente');
printjson(db.customer.find(
  { lastName: 'SMITH', storeId: TIENDA },
  { _id: 0, customerId: 1, firstName: 1, lastName: 1, email: 1, active: 1,
    arriendos: { $size: '$rentals' } }
).toArray());


// ---------------------------------------------------------------------
// PASO 2. READ: ¿puede arrendar? (equivale a FN_PUEDE_ARRENDAR)
// Regla: un cliente inactivo no arrienda; uno con una copia vencida en casa,
// tampoco. Las copias sin devolver están embebidas en el cliente ($filter);
// el plazo de cada película se busca con $lookup a store (la copia) y a film.
// $dateDiff en días cuenta días de calendario, igual que
// TRUNC(fecha de corte) - TRUNC(RENTAL_DATE) en Oracle.
// ---------------------------------------------------------------------
titulo('PASO 2. READ: ¿puede arrendar?');
const puedeArrendar = id => db.customer.aggregate([
  { $match: { customerId: id } },
  { $project: {
      _id: 0, customerId: 1, active: 1,
      nombre: { $concat: ['$firstName', ' ', '$lastName'] },
      pendientes: { $filter: { input: '$rentals', as: 'r', cond: { $eq: ['$$r.returnDate', null] } } } } },
  { $unwind: { path: '$pendientes', preserveNullAndEmptyArrays: true } },
  { $lookup: {
      from: 'store', let: { inv: '$pendientes.inventoryId' },
      pipeline: [
        { $unwind: '$inventories' },
        { $match: { $expr: { $eq: ['$inventories.inventoryId', '$$inv'] } } },
        { $project: { _id: 0, filmId: '$inventories.filmId' } }],
      as: 'copia' } },
  { $lookup: { from: 'film', localField: 'copia.filmId', foreignField: 'filmId', as: 'pelicula' } },
  { $set: {
      titulo: { $first: '$pelicula.title' },
      diasAtraso: { $cond: [{ $gt: [{ $size: '$pelicula' }, 0] },
        { $subtract: [
          { $dateDiff: { startDate: '$pendientes.rentalDate', endDate: corte, unit: 'day' } },
          { $first: '$pelicula.rentalDuration' }] },
        null] } } },
  { $group: {
      _id: '$customerId',
      nombre: { $first: '$nombre' },
      activo: { $first: '$active' },
      enCasa: { $sum: { $cond: [{ $ifNull: ['$pendientes', false] }, 1, 0] } },
      vencidas: { $sum: { $cond: [{ $gt: ['$diasAtraso', 0] }, 1, 0] } },
      peorAtraso: { $max: '$diasAtraso' },
      copiaVencida: { $max: { $cond: [{ $gt: ['$diasAtraso', 0] }, '$titulo', null] } } } },
  { $replaceWith: {
      customerId: '$_id', nombre: '$nombre', activo: '$activo', enCasa: '$enCasa', vencidas: '$vencidas',
      peorAtraso: { $cond: [{ $gt: ['$vencidas', 0] }, { $toInt: '$peorAtraso' }, '$$REMOVE'] },
      copiaVencida: { $ifNull: ['$copiaVencida', '$$REMOVE'] },
      respuesta: { $switch: { branches: [
        { case: { $eq: ['$activo', false] }, then: 'INACTIVO' },
        { case: { $gt: ['$vencidas', 0] }, then: 'ATRASO' }],
        default: 'SI' } } } }
]).toArray()[0];

printjson(puedeArrendar(CLIENTE));
print('Contraste: el mismo chequeo para el cliente ' + CLIENTE_ATRASO);
printjson(puedeArrendar(CLIENTE_ATRASO));


// ---------------------------------------------------------------------
// PASO 3. READ: recomendación según la categoría que más ve el cliente
// 3a. Películas que ya vio: sus inventoryId (embebidos en customer) se
//     traducen a filmId con las copias de store.
// 3b. Categoría favorita: agrupa esas películas por film.category.
// ---------------------------------------------------------------------
titulo('PASO 3. READ: categoría favorita del cliente');
const copiasVistas = db.customer.distinct('rentals.inventoryId', { customerId: CLIENTE });
const vistas = db.store.aggregate([
  { $unwind: '$inventories' },
  { $match: { 'inventories.inventoryId': { $in: copiasVistas } } },
  { $group: { _id: null, peliculas: { $addToSet: '$inventories.filmId' } } }
]).toArray()[0].peliculas;

const ranking = db.film.aggregate([
  { $match: { filmId: { $in: vistas } } },
  { $group: { _id: '$category.name', peliculas: { $sum: 1 } } },
  { $sort: { peliculas: -1, _id: 1 } },
  { $limit: 3 },
  { $replaceWith: { categoria: '$_id', peliculas: '$peliculas' } }
]).toArray();
printjson(ranking);
const favorita = ranking[0].categoria;
print('Películas distintas que ya vio: ' + vistas.length + ' | categoría favorita: ' + favorita);


// ---------------------------------------------------------------------
// PASO 4. READ: copias disponibles en la tienda de películas que no ha visto
// Una copia está disponible si ningún cliente la tiene sin devolver.
// 4a. Copias fuera: arriendos embebidos con returnDate null (183 en total).
// 4b. Películas de la categoría favorita, no vistas, con copia libre en la
//     tienda 1: $lookup con pipeline sobre store.inventories.
// ---------------------------------------------------------------------
titulo('PASO 4. READ: copias disponibles en la tienda ' + TIENDA);
const fuera = db.customer.aggregate([
  { $unwind: '$rentals' },
  { $match: { 'rentals.returnDate': null } },
  { $group: { _id: null, copias: { $addToSet: '$rentals.inventoryId' } } }
]).toArray()[0].copias;
print('Copias fuera de las tiendas: ' + fuera.length);

const recomendadas = db.film.aggregate([
  { $match: { 'category.name': favorita, filmId: { $nin: vistas } } },
  { $lookup: {
      from: 'store', let: { f: '$filmId' },
      pipeline: [
        { $match: { storeId: TIENDA } },
        { $unwind: '$inventories' },
        { $match: { $expr: { $and: [
          { $eq: ['$inventories.filmId', '$$f'] },
          { $not: [{ $in: ['$inventories.inventoryId', fuera] }] }] } } },
        { $project: { _id: 0, inventoryId: '$inventories.inventoryId' } }],
      as: 'libres' } },
  { $match: { 'libres.0': { $exists: true } } },
  { $replaceWith: {
      filmId: '$filmId', title: '$title', rentalRate: '$rentalRate', rentalDuration: '$rentalDuration',
      replacementCost: '$replacementCost', copiasLibres: { $size: '$libres' }, copia: { $first: '$libres.inventoryId' } } },
  { $sort: { copiasLibres: -1, title: 1 } },
  { $limit: 3 }
]).toArray();
printjson(recomendadas);
const elegida = recomendadas[0];
print('El cliente elige ' + elegida.title + ', copia ' + elegida.copia);


// ---------------------------------------------------------------------
// PASO 5. CREATE: registrar el arriendo con su pago
// El arriendo se agrega dentro del cliente con $push y el pago va dentro
// del arriendo: en Oracle son dos INSERT (RENTAL y PAYMENT) y aquí es una
// sola escritura atómica sobre un documento.
// Los ID siguen al mayor existente (en Oracle: MAX(RENTAL_ID) + 1 y
// SEQ_PAYMENT_ID). El filtro rentalId $ne evita registrarlo dos veces.
// ---------------------------------------------------------------------
titulo('PASO 5. CREATE: nuevo arriendo y su pago');
const maxIds = db.customer.aggregate([
  { $project: {
      rentalIds: '$rentals.rentalId',
      paymentIds: { $concatArrays: ['$rentals.payment.paymentId', '$pagosSinArriendo.paymentId'] } } },
  { $group: { _id: null, maxRental: { $max: { $max: '$rentalIds' } }, maxPayment: { $max: { $max: '$paymentIds' } } } }
]).toArray()[0];
const nuevoRental = maxIds.maxRental + 1;
const nuevoPago = maxIds.maxPayment + 1;
const fechaArriendo = new Date(corte.getTime() + 60 * 60 * 1000);   // una hora después del corte

printjson(db.customer.updateOne(
  { customerId: CLIENTE, 'rentals.rentalId': { $ne: nuevoRental } },
  { $push: { rentals: {
      rentalId: nuevoRental,
      inventoryId: elegida.copia,
      rentalDate: fechaArriendo,
      returnDate: null,
      staffId: 1,
      payment: { paymentId: nuevoPago, staffId: 1, amount: elegida.rentalRate, paymentDate: fechaArriendo } } } }
));
printjson(db.customer.aggregate([
  { $match: { customerId: CLIENTE } },
  { $unwind: '$rentals' },
  { $match: { 'rentals.rentalId': nuevoRental } },
  { $project: { _id: 0, rental: '$rentals' } }
]).toArray()[0]);


// ---------------------------------------------------------------------
// PASO 6. UPDATE: el cliente devuelve 2 días tarde
// 6a. READ: días de atraso por calendario con $dateDiff.
// 6b. Multa con tope: 1 USD por día, nunca más que el costo de la copia
//     (la misma regla de FN_MULTA_CON_TOPE).
// 6c. UPDATE con arrayFilters: cambia solo ese arriendo dentro del arreglo,
//     la fecha de devolución y el monto del pago en la misma operación
//     (en Oracle: UPDATE de RENTAL que dispara TRG_TOPE_MULTA_DEVOLUCION).
// ---------------------------------------------------------------------
titulo('PASO 6. UPDATE: devolución tarde y multa con tope');
const fechaDevolucion = new Date(fechaArriendo.getTime() + (elegida.rentalDuration + 2) * 24 * 60 * 60 * 1000);
const diasAtraso = db.customer.aggregate([
  { $match: { customerId: CLIENTE } },
  { $unwind: '$rentals' },
  { $match: { 'rentals.rentalId': nuevoRental } },
  { $project: { _id: 0, dias: { $max: [0, { $subtract: [
      { $dateDiff: { startDate: '$rentals.rentalDate', endDate: fechaDevolucion, unit: 'day' } },
      elegida.rentalDuration] }] } } }
]).toArray()[0].dias;
const multa = Math.min(diasAtraso * MULTA_DIARIA, elegida.replacementCost);
const montoFinal = Math.round((elegida.rentalRate + multa) * 100) / 100;
print('Plazo: ' + elegida.rentalDuration + ' días | atraso: ' + diasAtraso + ' días | multa: ' + multa +
      ' USD (tope ' + elegida.replacementCost + ') | pago final: ' + montoFinal + ' USD');

printjson(db.customer.updateOne(
  { customerId: CLIENTE },
  { $set: { 'rentals.$[r].returnDate': fechaDevolucion, 'rentals.$[r].payment.amount': montoFinal } },
  { arrayFilters: [{ 'r.rentalId': nuevoRental }] }
));
printjson(db.customer.aggregate([
  { $match: { customerId: CLIENTE } },
  { $unwind: '$rentals' },
  { $match: { 'rentals.rentalId': nuevoRental } },
  { $project: { _id: 0, rentalId: '$rentals.rentalId', returnDate: '$rentals.returnDate', pago: '$rentals.payment.amount' } }
]).toArray()[0]);


// ---------------------------------------------------------------------
// PASO 7. DELETE
// 7a. Borrado protegido: un cliente con historial no se borra. El filtro
//     exige rentals vacío, así que deleteOne no encuentra al cliente y no
//     borra nada (en Oracle lo impide TRG_BLOQUEA_BORRADO_RENTAL y la FK).
// 7b. Anulación del arriendo de prueba: $pull quita ese elemento del
//     arreglo y la base vuelve a su estado original.
// ---------------------------------------------------------------------
titulo('PASO 7. DELETE: borrado protegido y anulación del arriendo de prueba');
printjson(db.customer.deleteOne({ customerId: CLIENTE, rentals: { $size: 0 } }));
printjson(db.customer.updateOne({ customerId: CLIENTE }, { $pull: { rentals: { rentalId: nuevoRental } } }));


// ---------------------------------------------------------------------
// PASO 8. READ: verificación final
// ---------------------------------------------------------------------
titulo('PASO 8. READ: la base queda como estaba');
printjson(db.customer.findOne(
  { customerId: CLIENTE },
  { _id: 0, customerId: 1, arriendos: { $size: '$rentals' } }));
print('Arriendo de prueba restante: ' +
      db.customer.countDocuments({ 'rentals.rentalId': nuevoRental }));
print('\nFin del flujo de mesón');
