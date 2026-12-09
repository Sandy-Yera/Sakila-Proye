// Repite los pasos del flujo de mesón que van en la presentación e imprime cada
// resultado en formato compacto para que quepa en una consola de la diapositiva.
// Al final deja la base como estaba. Uso: mongosh --quiet --file salidas_mongo.js
const util = require('util');
db = db.getSiblingDB('sakila');
const ver = (x) => print(util.inspect(x, { compact: 3, breakLength: 64, depth: 6 }));
const marca = (t) => print('@@ ' + t);

// Las definiciones de la fecha de corte y de puedeArrendar se copian aquí desde
// FLUJO_MESON.js antes de ejecutar (ver generar_salidas.sh), para usar la misma regla.
// @@DEFINICIONES@@

marca('puede_1'); ver(puedeArrendar(1));
marca('puede_554'); ver(puedeArrendar(554));

db.customer.updateOne({ customerId: 1 }, { $pull: { rentals: { rentalId: 16050 } } });
const fecha = new Date(corte.getTime() + 60 * 60 * 1000);
marca('create');
ver(db.customer.updateOne(
  { customerId: 1, 'rentals.rentalId': { $ne: 16050 } },
  { $push: { rentals: { rentalId: 16050, inventoryId: 167, rentalDate: fecha, returnDate: null, staffId: 1,
    payment: { paymentId: 16050, staffId: 1, amount: 2.99, paymentDate: fecha } } } }));
const dev = new Date(fecha.getTime() + 5 * 24 * 60 * 60 * 1000);
marca('update');
ver(db.customer.updateOne(
  { customerId: 1 },
  { $set: { 'rentals.$[r].returnDate': dev, 'rentals.$[r].payment.amount': 4.99 } },
  { arrayFilters: [{ 'r.rentalId': 16050 }] }));
marca('update_lectura');
ver(db.customer.aggregate([{ $match: { customerId: 1 } }, { $unwind: '$rentals' },
  { $match: { 'rentals.rentalId': 16050 } },
  { $project: { _id: 0, rentalId: '$rentals.rentalId', pago: '$rentals.payment.amount' } }]).toArray()[0]);
marca('delete');
ver(db.customer.deleteOne({ customerId: 1, rentals: { $size: 0 } }));
marca('pull');
ver(db.customer.updateOne({ customerId: 1 }, { $pull: { rentals: { rentalId: 16050 } } }));
marca('fin');
ver(db.customer.findOne({ customerId: 1 }, { _id: 0, customerId: 1, arriendos: { $size: '$rentals' } }));
