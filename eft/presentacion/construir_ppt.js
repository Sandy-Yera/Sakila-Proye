// Arma la presentación del EFT en el orden A a H de la pauta, con la línea
// visual de la EP3: el rojo es Oracle, el verde es MongoDB, y cada consola
// muestra el código y su salida real (archivos de salidas/).
// Uso: NODE_PATH=<node_modules con pptxgenjs> node construir_ppt.js <salida.pptx>
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const JSZip = require(require.resolve("jszip", { paths: [require.resolve("pptxgenjs")] }));

// pptxgenjs no escribe los colores del tema: se reemplazan en theme1.xml al final
async function escribirTema(archivo, tema) {
  const zip = await JSZip.loadAsync(fs.readFileSync(archivo));
  const parte = "ppt/theme/theme1.xml";
  const huecos = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"];
  const nombre = tema.name.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
  const esquema = `<a:clrScheme name="${nombre}">` + huecos.map((k) => `<a:${k}><a:srgbClr val="${tema.colors[k]}"/></a:${k}>`).join("") + "</a:clrScheme>";
  const xml = (await zip.file(parte).async("string"))
    .replace(/<a:clrScheme\b[\s\S]*?<\/a:clrScheme>/, () => esquema)
    .replace(/(<a:(?:theme|fontScheme)\b[^>]*?\bname=")[^"]*"/g, (_, ini) => `${ini}${nombre}"`);
  zip.file(parte, xml);
  for (const n of Object.keys(zip.files)) if (zip.files[n].dir) delete zip.files[n];
  fs.writeFileSync(archivo, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}

const SALIDA = process.argv[2] || "presentacion.pptx";
const RAIZ = path.resolve(__dirname, "..", "..");
const OUT = path.join(__dirname, "salidas");
const MODELO_MONGO = path.join(__dirname, "modelo_mongo.png");

const THEME = {
  name: "Sakila EFT",
  headFontFace: "Bahnschrift SemiBold",
  bodyFontFace: "Segoe UI",
  colors: {
    dk1: "1D2733", lt1: "FFFFFF", dk2: "1D2733", lt2: "EEF0F2",
    accent1: "C74634", accent2: "00684A", accent3: "6B7684", accent4: "D3D8DE",
    accent5: "9AA3AE", accent6: "E58A7C", hlink: "00684A", folHlink: "6B7684",
  },
};
const H = THEME.colors;
const MONO = "Consolas";
const SALIDA_TXT = "E2E8F0";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 pulgadas
pres.title = "Sakila: de registrar a controlar";
pres.subject = "Evaluación Final Transversal, BDY1103 Taller de Base de Datos";
pres.author = "Gabriel Sandoval, Simón Inostroza, Catalina Lobos";
pres.company = "Grupo G01, sección 003D";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ------------------------------------------------------------------ layouts
pres.defineSlideMaster({
  title: "PORTADA",
  background: { color: H.dk1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.0, w: 6.6, h: 1.9, fontFace: THEME.headFontFace, fontSize: 46, color: C.background1, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENIDO",
  background: { color: H.lt2 },
  margin: [0.4, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 1.3, y: 0.42, w: 11.4, h: 0.6, fontFace: THEME.headFontFace, fontSize: 28, color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent3, align: "right" },
});
pres.defineSlideMaster({
  title: "CIERRE",
  background: { color: H.dk1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 1.3, y: 0.42, w: 11.4, h: 0.6, fontFace: THEME.headFontFace, fontSize: 28, color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: H.accent5, align: "right" },
});

// ------------------------------------------------------------------ utilidades
function leer(nombre) {
  return fs.readFileSync(path.join(OUT, nombre), "utf8").replace(/\t/g, "    ").replace(/\s+$/, "").split("\n");
}
function sinVacias(l) {
  while (l.length && !l[0].trim()) l.shift();
  return l;
}
function tramoMongo(marca) {
  const l = leer("mongo_ppt.out");
  const i = l.indexOf("@@ " + marca);
  const j = l.findIndex((x, k) => k > i && x.startsWith("@@ "));
  return l.slice(i + 1, j < 0 ? undefined : j);
}

function texto(slide, t, o) {
  slide.addText(t, Object.assign({ isTextBox: true, margin: 0, valign: "top", fontSize: 15, color: C.text1, fontFace: THEME.bodyFontFace }, o));
}

// Letra del punto de la pauta junto al título y nombre del punto en el pie
function punto(slide, letra, nombre, oscuro = false) {
  slide.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 0.45, w: 0.55, h: 0.55, fill: { color: oscuro ? H.lt1 : H.dk1 }, line: { color: oscuro ? H.lt1 : H.dk1 }, objectName: "Punto " + letra });
  texto(slide, letra, { x: 0.6, y: 0.45, w: 0.55, h: 0.55, fontFace: THEME.headFontFace, fontSize: 22, color: oscuro ? H.dk1 : H.lt1, align: "center", valign: "middle" });
  texto(slide, `${letra}. ${nombre}`, { x: 0.6, y: 7.0, w: 9, h: 0.3, fontSize: 10, color: oscuro ? H.accent5 : H.accent3 });
}

const KW_SQL = /\b(SELECT|FROM|JOIN|ON|WHERE|ORDER|BY|GROUP|AND|IN|AS|COUNT|BEGIN|END|TYPE|IS|RECORD|VARRAY|OF|FOR|LOOP|IF|THEN|EXIT|OPEN|FETCH|INTO|CLOSE|WHEN|EXCEPTION|RAISE|NULL|CALL|ELSE|ELSIF)\b/;
const KW_JS = /(\bdb\b|\.(?:findOne|find|aggregate|updateOne|deleteOne)\b|\$[a-zA-Z]+)/;

// Separa una línea de código en trozos con color: palabras clave, textos y comentarios
function colorear(linea, motor) {
  const acento = motor === "oracle" ? H.accent1 : H.accent2;
  const kw = motor === "oracle" ? KW_SQL : KW_JS;
  const partes = [];
  let resto = linea;
  const com = motor === "oracle" ? resto.indexOf("--") : resto.indexOf("//");
  let comentario = "";
  if (com >= 0) { comentario = resto.slice(com); resto = resto.slice(0, com); }
  const re = new RegExp(`('[^']*'|${kw.source})`, "g");
  let ult = 0, m;
  while ((m = re.exec(resto))) {
    if (m.index > ult) partes.push({ t: resto.slice(ult, m.index) });
    const tok = m[0];
    partes.push(tok.startsWith("'") ? { t: tok, c: "8A5A00" } : { t: tok, c: acento, b: true });
    ult = m.index + tok.length;
  }
  if (ult < resto.length) partes.push({ t: resto.slice(ult) });
  if (comentario) partes.push({ t: comentario, c: H.accent5, i: true });
  return partes;
}

// Consola: etiqueta del motor, editor con el código y franja oscura con la salida real
// Ancho de un carácter monoespaciado por punto de tamaño, en pulgadas (caso más ancho)
const ANCHO_MONO = 0.6 / 72;
function lineasVisuales(lineas, tam, ancho, extra, nombre) {
  const porLinea = Math.floor(ancho / (tam * ANCHO_MONO));
  return lineas.reduce((n, l) => {
    const v = Math.max(1, Math.ceil((l.length + extra) / porLinea));
    if (v > 1) console.warn(`  se parte en ${nombre}: ${l}`);
    return n + v;
  }, 0);
}

function consola(slide, o) {
  const { x, y, w, motor, codigo, salida } = o;
  const tc = o.tamCodigo || 11, ts = o.tamSalida || 10.5;
  const oracle = motor === "oracle";
  const acento = oracle ? H.accent1 : H.accent2;
  const lh = (t) => (t * 1.22) / 72;
  texto(slide, o.etiqueta || (oracle ? "Oracle SQL" : "MongoDB (mongosh)"), { x, y, w, h: 0.28, fontSize: 12, bold: true, color: acento });
  let yy = y + 0.32;
  if (codigo && codigo.length) {
    const hc = lineasVisuales(codigo, tc, w - 0.24, 4, o.etiqueta || motor) * lh(tc) + 0.26;
    slide.addShape(pres.shapes.RECTANGLE, { x, y: yy, w, h: hc, fill: { color: H.lt1 }, line: { color: H.accent4, width: 0.75 }, objectName: (oracle ? "Código Oracle" : "Código MongoDB") });
    const runs = [];
    codigo.forEach((l, i) => {
      runs.push({ text: String(i + 1).padStart(2, " ") + "  ", options: { color: H.accent5 } });
      colorear(l, motor).forEach((p) => runs.push({ text: p.t, options: { color: p.c || H.dk1, bold: !!p.b, italic: !!p.i } }));
      runs[runs.length - 1].options.breakLine = i < codigo.length - 1;
    });
    slide.addText(runs, { isTextBox: true, x: x + 0.12, y: yy + 0.13, w: w - 0.24, h: hc - 0.26, fontFace: MONO, fontSize: tc, margin: 0, valign: "top", lineSpacing: tc * 1.22, paraSpaceAfter: 0 });
    yy += hc;
  }
  if (salida && salida.length) {
    const hs = lineasVisuales(salida, ts, w - 0.3, 0, (o.etiqueta || motor) + " (salida)") * lh(ts) + 0.5;
    slide.addShape(pres.shapes.RECTANGLE, { x, y: yy, w, h: hs, fill: { color: H.dk1 }, line: { color: H.dk1 }, objectName: oracle ? "Salida Oracle" : "Salida MongoDB" });
    slide.addShape(pres.shapes.LINE, { x, y: yy, w, h: 0, line: { color: acento, width: 2.5 } });
    texto(slide, o.pie || (oracle ? "Salida real en sqlplus, Oracle 21c XE" : "Salida real en mongosh, MongoDB 9.0.8"), { x: x + 0.15, y: yy + 0.1, w: w - 0.3, h: 0.22, fontSize: 9.5, color: H.accent5 });
    const resaltar = o.resaltar || [];
    const runs = salida.map((l, i) => ({ text: l.length ? l : " ", options: { color: resaltar.includes(i) ? H.accent6 : SALIDA_TXT, bold: resaltar.includes(i), breakLine: i < salida.length - 1 } }));
    slide.addText(runs, { isTextBox: true, x: x + 0.15, y: yy + 0.36, w: w - 0.3, h: hs - 0.44, fontFace: MONO, fontSize: ts, margin: 0, valign: "top", lineSpacing: ts * 1.22, paraSpaceAfter: 0 });
    yy += hs;
  }
  return yy;
}

function equivale(slide, x, y) {
  texto(slide, "≡", { x, y, w: 0.5, h: 0.6, fontSize: 34, color: H.accent3, align: "center", fontFace: THEME.headFontFace });
}

function cifra(slide, x, y, w, grande, etiqueta, color = H.dk1, tam = 38) {
  texto(slide, grande, { x, y, w, h: 0.7, fontSize: tam, color, fontFace: THEME.headFontFace });
  texto(slide, etiqueta, { x, y: y + 0.72, w, h: 0.7, fontSize: 13, color: H.accent3 });
}

function nueva(layout, seccion) {
  return pres.addSlide({ masterName: layout, sectionTitle: seccion });
}

// ------------------------------------------------------------------ diapositivas
async function main() {
  // 1. Portada -----------------------------------------------------------------
  pres.addSection({ title: "Portada" });
  let s = nueva("PORTADA", "Portada");
  texto(s, "BDY1103 Taller de Base de Datos, Evaluación Final Transversal", { x: 0.8, y: 1.2, w: 7, h: 0.4, fontSize: 15, color: H.accent5 });
  s.addText("Sakila: de registrar a controlar", { placeholder: "title" });
  texto(s, "PL/SQL en Oracle y un modelo de documentos en MongoDB para una cadena de arriendo de películas", { x: 0.8, y: 4.05, w: 6.4, h: 0.9, fontSize: 19, color: "C9D1DA" });
  const cod_ora = ["SELECT a.first_name, a.last_name", "FROM   film f", "JOIN   film_actor fa ON fa.film_id = f.film_id", "JOIN   actor a       ON a.actor_id = fa.actor_id", "WHERE  f.title = 'ACADEMY DINOSAUR';"];
  const cod_mon = ["db.film.findOne(", "  { title: 'ACADEMY DINOSAUR' },", "  { 'actors.firstName': 1,", "    'actors.lastName': 1 })"];
  consola(s, { x: 7.85, y: 1.35, w: 4.85, motor: "oracle", codigo: cod_ora, tamCodigo: 10, etiqueta: "Oracle SQL" });
  equivale(s, 10.03, 3.02);
  consola(s, { x: 7.85, y: 3.7, w: 4.85, motor: "mongo", codigo: cod_mon, tamCodigo: 10, etiqueta: "MongoDB (mongosh)" });
  texto(s, "Gabriel Sandoval, Simón Inostroza y Catalina Lobos", { x: 0.8, y: 6.05, w: 7, h: 0.35, fontSize: 16, bold: true, color: H.lt1 });
  texto(s, "Sección 003D, grupo G01. Docente: Igor Andrés Venegas Morales. 10 de diciembre de 2026", { x: 0.8, y: 6.45, w: 8, h: 0.3, fontSize: 12, color: H.accent5 });
  s.addNotes("Les presentamos el proyecto del semestre sobre Sakila. Lo hicimos en tres etapas: primero analizamos los datos con bloques anónimos, después llevamos las reglas a objetos PL/SQL dentro de Oracle y al final pasamos el negocio a un modelo de documentos en MongoDB. Vamos en el orden de la pauta, de la A a la H.");

  // 2. A. Contexto -----------------------------------------------------------
  pres.addSection({ title: "A y B. Contexto y objetivos" });
  s = nueva("CONTENIDO", "A y B. Contexto y objetivos");
  s.addText("Sakila registra todo, pero no controla nada", { placeholder: "title" });
  punto(s, "A", "Contexto del negocio");
  texto(s, "Un videoclub con dos tiendas, en Lethbridge (Canadá) y Woodridge (Australia). Entre mayo de 2005 y febrero de 2006 hizo 16.044 arriendos a 599 clientes, con 4.581 copias de 1.000 películas. Cobra 1 USD por día de atraso, sin tope.", { x: 0.6, y: 1.55, w: 5.0, h: 1.8, fontSize: 17 });
  texto(s, "La base guarda cada arriendo, pago y copia, pero no aplica ninguna regla. Además, 490 clientes arrendaron con otra copia vencida en casa, 5 pagos no dicen a qué arriendo corresponden y ninguna tabla guarda quién cambió los datos.", { x: 0.6, y: 3.6, w: 5.0, h: 2.2, fontSize: 15, color: H.accent3 });
  [["30%", "del ingreso son multas: 20.192 de 67.417 USD"], ["45,8%", "de las devoluciones llega tarde"],
   ["35.009", "dólares les faltan a 3.331 copias para pagar lo que costaron"], ["8 veces", "lo que vale la copia: eso suma ya la multa sin tope de la más atrasada"]].forEach(([g, e], i) => {
    cifra(s, 6.4 + (i % 2) * 3.25, 1.6 + Math.floor(i / 2) * 2.3, 3.0, g, e, H.dk1, 42);
  });
  s.addNotes("Sakila guarda todo, pero no controla nada. En plata se ve así: el 30% de lo que entra son multas, así que tocar la multa es tocar casi un tercio de la caja. Casi la mitad de las devoluciones llega tarde. A 3.331 copias todavía les faltan 35 mil dólares para pagar lo que costaron. Y la copia más atrasada debe 171 dólares por una película de 20,99: sin tope, al cliente le conviene quedársela.");

  // 3. B. Objetivos ------------------------------------------------------------
  s = nueva("CONTENIDO", "A y B. Contexto y objetivos");
  s.addText("Tres etapas y un resultado medible por cada objetivo", { placeholder: "title" });
  punto(s, "B", "Cómo la solución cumple los objetivos del negocio");
  const etapas = [["1. Análisis", "Oracle", "Bloques anónimos con RECORD, VARRAY, cursores y excepciones miden los problemas H1 a H10."],
    ["2. Control", "Oracle", "22 objetos: 6 funciones, 2 procedimientos, 2 packages con su cuerpo, 6 triggers, 2 tablas y 2 secuencias. Las tablas de Sakila no cambian."],
    ["3. Migración", "MongoDB", "7 colecciones corregidas desde el mapeo automático y comparadas con Oracle, más el CRUD."]];
  etapas.forEach(([t, m, d], i) => {
    const x = 0.6 + i * 4.1;
    texto(s, m, { x, y: 1.3, w: 3.8, h: 0.28, fontSize: 12, bold: true, color: m === "Oracle" ? H.accent1 : H.accent2 });
    texto(s, t, { x, y: 1.58, w: 3.8, h: 0.4, fontSize: 19, fontFace: THEME.headFontFace });
    texto(s, d, { x, y: 2.02, w: 3.8, h: 0.9, fontSize: 13, color: H.accent3 });
  });
  const filas = [["Objetivo del negocio", "Resultado", "Objetos"],
    ["Que no arriende quien está inactivo o atrasado", "583 de 599 clientes pueden arrendar; 16 quedan bloqueados con su motivo", "FN_PUEDE_ARRENDAR, TRG_VALIDA_ARRIENDO"],
    ["Premiar al cliente puntual, además de multar", "78 ORO, 347 PLATA y 174 BRONCE, con un límite de copias para cada uno", "PKG_RESPONSABILIDAD_CLIENTE"],
    ["Que la multa nunca pase el valor de la copia", "Se cobra sola al devolver, con tope en el costo de reposición", "FN_MULTA_CON_TOPE, TRG_TOPE_MULTA_DEVOLUCION"],
    ["Decidir con números", "3 días más de plazo: atrasos de 45,8% a 14,0%, pero 16.410 USD menos en multas", "PKG_COBRANZA_INVENTARIO"],
    ["Ver una ficha en una sola consulta", "El cliente con sus arriendos y pagos en un documento", "MongoDB: customer y film"]];
  s.addTable(filas.map((f, i) => f.map((c, j) => ({ text: c, options: i === 0
    ? { bold: true, color: H.dk1, fill: { color: H.accent4 } }
    : Object.assign({ color: H.dk1, fill: { color: H.lt1 } }, j === 2 && !c.startsWith("MongoDB") ? { fontFace: MONO, fontSize: 11.5 } : {}) }))), {
    x: 0.6, y: 3.15, w: 12.1, colW: [3.5, 4.9, 3.7], fontSize: 13, rowH: 0.55, valign: "middle", fontFace: THEME.bodyFontFace,
    border: { type: "solid", pt: 0.75, color: H.lt2 }, margin: [0.05, 0.12, 0.05, 0.12],
  });
  s.addNotes("Cada objetivo del negocio terminó con un resultado que se puede medir. Hoy 583 de 599 clientes pueden arrendar y los 16 bloqueados tienen un motivo claro. Y la gerencia tiene una decisión con números delante: con tres días más de plazo los atrasos bajan a 14%, pero se dejan de cobrar 16.410 dólares.");

  // 4. C. RECORD y VARRAY ------------------------------------------------------
  pres.addSection({ title: "C. Bloques PL/SQL" });
  s = nueva("CONTENIDO", "C. Bloques PL/SQL");
  s.addText("Un RECORD trae cada copia y un VARRAY la clasifica", { placeholder: "title" });
  punto(s, "C", "Cómo los bloques PL/SQL procesan los datos y generan información");
  const record = ["TYPE R_FUGA IS RECORD(", "    RENTAL_ID        RENTAL.RENTAL_ID%TYPE,", "    CUSTOMER_ID      RENTAL.CUSTOMER_ID%TYPE,",
    "    INVENTORY_ID     INVENTORY.INVENTORY_ID%TYPE,", "    TITULO           FILM.TITLE%TYPE,", "    REPLACEMENT_COST FILM.REPLACEMENT_COST%TYPE,",
    "    RENTAL_DATE      RENTAL.RENTAL_DATE%TYPE,", "    RENTAL_DURATION  FILM.RENTAL_DURATION%TYPE,", "    DIAS_ATRASO      NUMBER", ");"];
  let fin = consola(s, { x: 0.6, y: 1.35, w: 5.3, motor: "oracle", codigo: record, tamCodigo: 11, etiqueta: "El RECORD: una copia fuera de tienda" });
  texto(s, [
    { text: "Con un solo FETCH llegan los 8 datos de la copia.", options: { bullet: true, breakLine: true } },
    { text: "El VARRAY(5) es la política de cobranza: cambiar un umbral es cambiar un número.", options: { bullet: true, breakLine: true } },
    { text: "3 arreglos (copias, capital y multa) en vez de 15 variables sueltas.", options: { bullet: true } },
  ], { x: 0.6, y: fin + 0.3, w: 5.3, h: 2.0, fontSize: 15, paraSpaceAfter: 8 });
  const varray = ["TYPE T_UMBRAL IS VARRAY(5) OF NUMBER;", "V_UMBRAL T_UMBRAL := T_UMBRAL(0, 30, 90, 180, 999999);", "",
    "FOR I IN 1 .. V_UMBRAL.COUNT LOOP", "    IF V_FUGA.DIAS_ATRASO <= V_UMBRAL(I) THEN", "        V_CONTEO(I)  := V_CONTEO(I)  + 1;",
    "        V_CAPITAL(I) := V_CAPITAL(I) + V_FUGA.REPLACEMENT_COST;", "        V_MULTA(I)   := V_MULTA(I)   + V_MULTA_COPIA;", "        EXIT;", "    END IF;", "END LOOP;"];
  const bandas = leer("../../oracle/salidas/EFT_SCRIPT_salida.txt");
  const ib = bandas.findIndex((l) => l.startsWith("BANDA          COPIAS"));
  const alerta = bandas.filter((l) => l.includes("ALERTA: la multa")).map((l) => l.trim());
  consola(s, { x: 6.25, y: 1.35, w: 6.45, motor: "oracle", codigo: varray, tamCodigo: 10.5, etiqueta: "El VARRAY: las 5 bandas y cómo se recorren",
    salida: alerta.concat([""], bandas.slice(ib, ib + 6)), tamSalida: 9, pie: "Salida real del bloque 3 en sqlplus, Oracle 21c XE", resaltar: [0, 6] });
  s.addNotes("El bloque 3 recorre las copias que no han vuelto. Cada copia llega en un RECORD con sus ocho datos, en un solo FETCH. El VARRAY tiene cinco posiciones porque la política de cobranza tiene cinco bandas; no es un límite técnico. El FOR compara el atraso con cada umbral y corta en el primero que lo cubre. El resultado real: 182 copias en plazo y una perdida, cuya multa ya vale 8 veces la copia.");

  // 5. C. Cursores y excepciones ----------------------------------------------
  s = nueva("CONTENIDO", "C. Bloques PL/SQL");
  s.addText("Dos loops anidados y excepciones que avisan del negocio", { placeholder: "title" });
  punto(s, "C", "Cómo los bloques PL/SQL procesan los datos y generan información");
  const loops = ["OPEN C_TIENDAS;                    -- sin parámetros", "LOOP", "    FETCH C_TIENDAS INTO V_TIENDA;", "    EXIT WHEN C_TIENDAS%NOTFOUND;",
    "    OPEN C_FUGAS(V_TIENDA.STORE_ID);  -- con parámetro", "    LOOP", "        FETCH C_FUGAS INTO V_FUGA;", "        EXIT WHEN C_FUGAS%NOTFOUND;",
    "        -- clasificación y excepciones", "    END LOOP;", "    CLOSE C_FUGAS;", "END LOOP;", "CLOSE C_TIENDAS;"];
  const t2 = bandas.findIndex((l, k) => l.startsWith("=== TIENDA 2 | Woodridge") && bandas.slice(0, k).some((x) => x.includes("COPIAS FUERA DE TIENDA")));
  consola(s, { x: 0.6, y: 1.35, w: 6.2, motor: "oracle", codigo: loops, tamCodigo: 10.5, etiqueta: "Cursor externo por tienda, cursor interno por copia",
    salida: bandas.slice(t2, t2 + 9).map((l) => l.replace(/^\s+/, (m) => m.slice(0, 2))), tamSalida: 9, pie: "Salida real del bloque 3 para la tienda 2", resaltar: [3] });
  texto(s, "Predefinidas por Oracle", { x: 7.25, y: 1.4, w: 5.4, h: 0.35, fontSize: 17, fontFace: THEME.headFontFace, color: H.accent1 });
  texto(s, "Una falla técnica que el motor detecta solo.", { x: 7.25, y: 1.78, w: 5.4, h: 0.3, fontSize: 13, color: H.accent3, italic: true });
  texto(s, [
    { text: "NO_DATA_FOUND: una tienda sin gerente", options: { bullet: true, breakLine: true } },
    { text: "TOO_MANY_ROWS: más de un gerente", options: { bullet: true, breakLine: true } },
    { text: "ZERO_DIVIDE: una copia con costo 0", options: { bullet: true } },
  ], { x: 7.25, y: 2.15, w: 5.4, h: 1.3, fontSize: 15, paraSpaceAfter: 4 });
  texto(s, "Definidas por nosotros", { x: 7.25, y: 3.45, w: 5.4, h: 0.35, fontSize: 17, fontFace: THEME.headFontFace, color: H.dk1 });
  texto(s, "La consulta funciona, pero rompe una regla del negocio.", { x: 7.25, y: 3.83, w: 5.4, h: 0.3, fontSize: 13, color: H.accent3, italic: true });
  texto(s, [
    { text: "E_MULTA_SUPERA_VALOR saltó una vez: la multa ya es 8,1 veces la copia", options: { bullet: true, breakLine: true } },
    { text: "E_TIENDA_SIN_FUGAS: una buena noticia, no un error", options: { bullet: true, breakLine: true } },
    { text: "RAISE_APPLICATION_ERROR -20101 a -20304 en los objetos almacenados", options: { bullet: true } },
  ], { x: 7.25, y: 4.2, w: 5.4, h: 1.75, fontSize: 15, paraSpaceAfter: 4 });
  texto(s, "Si el problema es de una fila o de una tienda, se maneja en un bloque anidado y el recorrido sigue; si es inesperado, WHEN OTHERS cierra los cursores.", { x: 7.25, y: 6.05, w: 5.45, h: 0.8, fontSize: 13, color: H.accent3 });
  s.addNotes("Las preguntas tienen dos niveles, primero la tienda y después sus copias, y por eso hay dos cursores. El externo no lleva parámetros; el interno recibe la tienda y se abre una vez por cada una. Las excepciones de Oracle cubren fallas técnicas, como un SELECT INTO sin filas. Las nuestras cubren reglas que Oracle no conoce: E_MULTA_SUPERA_VALOR marcó la copia cuya multa ya vale 8 veces su costo, y de ahí sale la función de multa con tope.");

  // 6. D. Integración ------------------------------------------------------------
  pres.addSection({ title: "D. Integración de objetos" });
  s = nueva("CONTENIDO", "D. Integración de objetos");
  s.addText("Cada regla está escrita una sola vez y se aplica sola", { placeholder: "title" });
  punto(s, "D", "Cómo se integran funciones, procedimientos, packages y triggers");
  const estilo = { evento: [H.lt2, H.accent5, H.dk1], trigger: [H.dk1, H.dk1, H.lt1], funcion: [H.lt1, H.dk1, H.dk1], proc: [H.lt1, H.accent1, H.dk1], tabla: ["DDE2E6", "DDE2E6", H.dk1] };
  const flujos = [
    ["Un arriendo en el mesón", [["INSERT en RENTAL", "evento"], ["TRG_VALIDA_ARRIENDO", "trigger", "fila, BEFORE"], ["FN_PUEDE_ARRENDAR", "funcion", "SI, INACTIVO, ATRASO o LIMITE"], ["SP_MEDALLA_CLIENTE", "proc", "y FN_LIMITE_ARRIENDOS"]], "Si la respuesta no es SI, el trigger rechaza el arriendo con -20303 y el motivo."],
    ["Una devolución", [["UPDATE de RETURN_DATE", "evento"], ["TRG_TOPE_MULTA_DEVOLUCION", "trigger", "fila, AFTER"], ["FN_MULTA_CON_TOPE", "funcion", "nunca más que la copia"], ["INSERT del pago", "tabla", "con SEQ_PAYMENT_ID"]], "Ese pago dispara TRG_VALIDA_PAGO_RENTAL y TRG_AUDITA_PAYMENT: cuatro triggers con un solo UPDATE."],
    ["El cierre del mes", [["PR_PROCESO_MENSUAL", "proc", "PKG_RESPONSABILIDAD_CLIENTE"], ["SP_ACTUALIZA_MEDALLAS", "proc", "SAVEPOINT, sin COMMIT"], ["FN_MEDALLA", "funcion", "y FN_PORCENTAJE_EN_PLAZO"], ["CLIENTE_MEDALLA", "tabla", "MERGE de 599 clientes"]], "La gerencia usa PKG_COBRANZA_INVENTARIO: copias fuera, rentabilidad y simulación del plazo."],
  ];
  flujos.forEach(([nombre, cajas, pie], fi) => {
    const y = 1.45 + fi * 1.78;
    texto(s, nombre, { x: 0.6, y: y + 0.18, w: 1.6, h: 0.75, fontSize: 15, fontFace: THEME.headFontFace });
    cajas.forEach(([t, tipo, sub], ci) => {
      const x = 2.35 + ci * 2.6;
      const [fill, line, col] = estilo[tipo];
      s.addShape(pres.shapes.RECTANGLE, { x, y, w: 2.4, h: 1.05, fill: { color: fill }, line: { color: line, width: 1.25, dashType: tipo === "evento" ? "dash" : "solid" }, objectName: t });
      const subMono = sub && /^[A-Z_]+$/.test(sub);
      s.addText([{ text: t, options: { bold: true, fontSize: 10, breakLine: !!sub, fontFace: MONO } }].concat(sub ? [{ text: sub, options: Object.assign({ fontSize: 10.5, color: tipo === "trigger" ? "C9D1DA" : H.accent3 }, subMono ? { fontFace: MONO, fontSize: 9 } : {}) }] : []),
        { isTextBox: true, x: x + 0.07, y: y + 0.08, w: 2.26, h: 0.89, align: "center", valign: "middle", margin: 0, color: col, fontFace: THEME.bodyFontFace });
      if (ci < cajas.length - 1) s.addShape(pres.shapes.LINE, { x: x + 2.4, y: y + 0.52, w: 0.2, h: 0, line: { color: H.accent3, width: 1.5, endArrowType: "triangle" } });
    });
    texto(s, pie, { x: 2.35, y: y + 1.12, w: 10.35, h: 0.32, fontSize: 12, color: H.accent3 });
  });
  [["Evento", "evento"], ["Trigger", "trigger"], ["Función", "funcion"], ["Procedimiento", "proc"], ["Tabla", "tabla"]].forEach(([t, tipo], i) => {
    const [fill, line] = estilo[tipo];
    s.addShape(pres.shapes.RECTANGLE, { x: 2.35 + i * 1.75, y: 6.68, w: 0.28, h: 0.2, fill: { color: fill }, line: { color: line, dashType: tipo === "evento" ? "dash" : "solid" } });
    texto(s, t, { x: 2.71 + i * 1.75, y: 6.66, w: 1.4, h: 0.25, fontSize: 11, color: H.accent3 });
  });
  s.addNotes("Los objetos se llaman entre sí. En un arriendo, el trigger no repite la regla: le pregunta a FN_PUEDE_ARRENDAR, que usa la medalla y el límite del package. En una devolución, el trigger llama a la multa con tope e inserta el pago, y ese pago dispara la validación y la auditoría. Al cierre del mes, el package recalcula las medallas de los 599 clientes con un solo MERGE.");

  // 7. D. Packages ---------------------------------------------------------------
  s = nueva("CONTENIDO", "D. Integración de objetos");
  s.addText("Packages: lo público se pide, lo privado es la política", { placeholder: "title" });
  punto(s, "D", "Cómo se integran funciones, procedimientos, packages y triggers");
  const paquetes = [["PKG_RESPONSABILIDAD_CLIENTE", "Cómo se comporta cada cliente",
      "FN_MEDALLA, FN_LIMITE_ARRIENDOS, PR_REPORTE_TIENDA, PR_PROCESO_MENSUAL",
      "Umbrales ORO y PLATA, límites por medalla, FN_TASA_ESPERADA, FN_INDICE_AJUSTADO, PR_IMPRIMIR"],
    ["PKG_COBRANZA_INVENTARIO", "Lo que mira la gerencia financiera",
      "PR_REPORTE_FUGA, PR_REPORTE_FUGA_TIENDA, PR_REPORTE_RENTABILIDAD, PR_SIMULA_PLAZO, PR_PROCESO_MENSUAL",
      "VARRAY de bandas y umbrales, FN_CLASIFICA_BANDA, PR_VALIDA_TIENDA, PR_IMPRIMIR"]];
  let yp = 1.4;
  paquetes.forEach(([n, rol, pub, priv]) => {
    const y = yp;
    const lineasPub = Math.ceil(("Público  " + pub).length / 52);
    texto(s, n, { x: 0.6, y, w: 6.0, h: 0.35, fontSize: 15, bold: true, fontFace: MONO });
    texto(s, rol, { x: 0.6, y: y + 0.38, w: 6.0, h: 0.3, fontSize: 13, color: H.accent3, italic: true });
    texto(s, [{ text: "Público  ", options: { bold: true, color: H.accent1 } }, { text: pub }], { x: 0.6, y: y + 0.78, w: 6.0, h: lineasPub * 0.24, fontSize: 13 });
    const yPriv = y + 0.78 + lineasPub * 0.24 + 0.14;
    texto(s, [{ text: "Privado  ", options: { bold: true, color: H.accent3 } }, { text: priv }], { x: 0.6, y: yPriv, w: 6.0, h: 0.5, fontSize: 13 });
    yp = yPriv + 0.5 + 0.2;
  });
  texto(s, "Los triggers de fila (VALIDA_PAGO_RENTAL, VALIDA_ARRIENDO, TOPE_MULTA_DEVOLUCION) leen cada fila con :NEW. Los de sentencia (BLOQUEA_BORRADO_RENTAL, AUDITA_RENTAL, AUDITA_PAYMENT) corren una vez por orden.", { x: 0.6, y: Math.max(yp, 5.85), w: 6.0, h: 0.85, fontSize: 12, color: H.accent3 });
  const simula = sinVacias(leer("q_simula.out"));
  consola(s, { x: 7.0, y: 1.35, w: 5.7, motor: "oracle", codigo: ["BEGIN", "  PKG_COBRANZA_INVENTARIO.PR_SIMULA_PLAZO(3);", "END;"], tamCodigo: 11,
    etiqueta: "Lo que la gerencia puede pedir: simular 3 días más de plazo", salida: simula, tamSalida: 10, resaltar: [2, 5] });
  texto(s, "Atrasos de 45,8% a 14,0%, pero 16.410 USD menos en multas. El package da los números; la decisión es de la gerencia.", { x: 7.0, y: 4.9, w: 5.7, h: 0.9, fontSize: 15 });
  s.addNotes("Cada package agrupa un área del negocio. En la especificación está solo lo que otros pueden llamar; los umbrales y las bandas quedan privados, se cambian recompilando el body, y si alguien de afuera intenta usarlos Oracle responde PLS-00302. Aquí se ve para qué sirve: la gerencia pide la simulación y obtiene el dilema completo, menos atrasos a cambio de 16 mil dólares menos de multas.");

  // 8. D. Validación y reutilización -------------------------------------------
  s = nueva("CONTENIDO", "D. Integración de objetos");
  s.addText("Probado desde cero y listo para otras aplicaciones", { placeholder: "title" });
  punto(s, "D", "Cómo se integran funciones, procedimientos, packages y triggers");
  const estado = sinVacias(leer("q_estado.out"));
  consola(s, { x: 0.6, y: 1.35, w: 5.9, motor: "oracle", tamCodigo: 10.5, tamSalida: 10.5, etiqueta: "Después de instalar el script completo sobre un esquema limpio",
    codigo: ["SELECT STATUS, COUNT(*) AS OBJETOS", "FROM   USER_OBJECTS", "WHERE  OBJECT_NAME IN ( /* los 20 nombres del proyecto */ )", "GROUP  BY STATUS;", "", "SELECT COUNT(*) AS ERRORES FROM USER_ERRORS;"],
    salida: estado, resaltar: [2, 7] });
  const todos = sinVacias(leer("q_puede_todos.out"));
  consola(s, { x: 6.8, y: 1.35, w: 5.9, motor: "oracle", tamCodigo: 10.5, tamSalida: 10.5, etiqueta: "Una aplicación del mesón usaría la función dentro de un SELECT",
    codigo: ["SELECT FN_PUEDE_ARRENDAR(CUSTOMER_ID) AS RESPUESTA,", "       COUNT(*) AS CLIENTES", "FROM   CUSTOMER", "GROUP  BY FN_PUEDE_ARRENDAR(CUSTOMER_ID)", "ORDER  BY CLIENTES DESC;"],
    salida: todos });
  cifra(s, 0.6, 5.55, 3.0, "33 de 33", "cifras del informe dan OK", H.dk1, 32);
  cifra(s, 3.75, 5.55, 3.0, "31 s", "para instalar los 22 objetos", H.dk1, 32);
  texto(s, "Ningún objeto hace COMMIT, así que se suman a la transacción de quien los llame. El proceso mensual se puede programar con DBMS_SCHEDULER.", { x: 6.8, y: 5.6, w: 5.9, h: 1.0, fontSize: 14, color: H.accent3 });
  s.addNotes("Probamos todo sobre un esquema recién instalado: el script deja los 22 objetos válidos en 31 segundos, sin errores de compilación, y las 33 cifras del informe dan OK. Son 22 y no 20 porque cada package tiene especificación y cuerpo. A la derecha se ve cómo se reutiliza: la misma función que usa el trigger responde dentro de un SELECT, y eso es lo que llamaría una aplicación del mesón.");

  // 9. E. Película-actor ----------------------------------------------------------
  pres.addSection({ title: "E y F. Modelo no relacional" });
  s = nueva("CONTENIDO", "E y F. Modelo no relacional");
  s.addText("Película-actor: 2 JOIN en Oracle, una lectura en MongoDB", { placeholder: "title" });
  punto(s, "E", "Diferencias entre el modelo relacional y el no relacional");
  const pel_sql = leer("q_pelicula.sql").slice(3);
  const pel_ora = sinVacias(leer("q_pelicula.out"));
  const pel_mon = leer("q_pelicula_mongo.out");
  consola(s, { x: 0.6, y: 1.3, w: 5.75, motor: "oracle", codigo: pel_sql, salida: pel_ora, tamCodigo: 11, tamSalida: 9 });
  equivale(s, 6.42, 3.3);
  const fm = consola(s, { x: 6.95, y: 1.3, w: 5.75, motor: "mongo", tamCodigo: 11, tamSalida: 9,
    codigo: ["db.film.findOne(", "  { title: 'ACADEMY DINOSAUR' },", "  { _id: 0, title: 1,", "    'actors.firstName': 1, 'actors.lastName': 1 })"], salida: pel_mon });
  texto(s, "En Oracle el reparto está en la tabla puente FILM_ACTOR. En MongoDB va dentro de la película, con el id del actor y su nombre: las 5.462 relaciones se conservan y un índice multikey en actors.actorId busca las películas de un actor sin recorrer las 1.000.", { x: 6.95, y: fm + 0.2, w: 5.75, h: 1.3, fontSize: 13, color: H.accent3 });
  s.addNotes("La diferencia se nota en una relación muchos a muchos. En Oracle, para saber el reparto de una película hay que unir tres tablas. En MongoDB el reparto viaja dentro de la película: el id del actor, para cruzar con su colección, y el nombre, para mostrarlo sin otra consulta. Es el mismo resultado, 10 actores, en una sola lectura.");

  // 10. E. Comparación -------------------------------------------------------------
  s = nueva("CONTENIDO", "E y F. Modelo no relacional");
  s.addText("Mismo negocio, dos formas de guardarlo", { placeholder: "title" });
  punto(s, "E", "Diferencias entre el modelo relacional y el no relacional");
  const comp = [["", "Oracle (relacional)", "MongoDB (documentos)"],
    ["Estructura", "Tablas con esquema fijo y normalizadas", "Documentos con subdocumentos y arreglos; el esquema es flexible"],
    ["Integridad", "PK, FK, CHECK y triggers: la garantiza el motor", "La garantiza el código: índices únicos y filtros antes de borrar"],
    ["Leer la ficha de un cliente", "6 tablas unidas con JOIN", "Un findOne, con arriendos y pagos adentro"],
    ["Cambiar el esquema", "ALTER TABLE sobre tablas con datos", "Se agrega el campo en los documentos nuevos"],
    ["Transacciones", "ACID entre varias tablas", "Atómica por documento; entre documentos, solo si se pide"]];
  s.addTable(comp.map((f, i) => f.map((c, j) => ({ text: c, options: i === 0
    ? { bold: true, color: j === 1 ? H.accent1 : j === 2 ? H.accent2 : H.dk1, fill: { color: H.lt1 } }
    : { bold: j === 0, color: H.dk1, fill: { color: H.lt1 } } }))), {
    x: 0.6, y: 1.4, w: 12.1, colW: [2.9, 4.4, 4.8], fontSize: 14, rowH: 0.6, valign: "middle", fontFace: THEME.bodyFontFace,
    border: { type: "solid", pt: 0.75, color: H.lt2 }, margin: [0.05, 0.14, 0.05, 0.14],
  });
  texto(s, "Oracle se queda con lo que no puede fallar", { x: 0.6, y: 5.35, w: 5.9, h: 0.4, fontSize: 18, fontFace: THEME.headFontFace, color: H.accent1 });
  texto(s, "Multas, pagos, bloqueos y auditoría. Es la fuente de verdad, y cada cifra de MongoDB se comparó con ella.", { x: 0.6, y: 5.8, w: 5.9, h: 0.9, fontSize: 14 });
  texto(s, "MongoDB se queda con lo que se lee completo", { x: 6.8, y: 5.35, w: 5.9, h: 0.4, fontSize: 18, fontFace: THEME.headFontFace, color: H.accent2 });
  texto(s, "La ficha del cliente en el mesón y un catálogo que crece: un actor sin películas o un idioma nuevo ya tienen dónde ir.", { x: 6.8, y: 5.8, w: 5.9, h: 0.9, fontSize: 14 });
  s.addNotes("No cambiamos una base por la otra; cada una hace lo que mejor sabe. Oracle garantiza la integridad desde el motor, por eso las reglas con plata siguen ahí. MongoDB lee la entidad completa sin JOIN y acepta cambios de estructura sin migrar tablas. El precio es que la integridad entre colecciones la escribimos nosotros, con índices únicos y filtros antes de borrar.");

  // 11. F. Por qué documentos -------------------------------------------------------
  s = nueva("CONTENIDO", "E y F. Modelo no relacional");
  s.addText("Documentos: Sakila se lee por entidades completas", { placeholder: "title" });
  punto(s, "F", "Por qué elegimos un modelo de documentos");
  [["Clave-valor", "Solo busca por la clave, y Sakila consulta por categoría, actor y fechas.", false],
   ["Columnar", "Pensada para escrituras masivas, y Sakila tiene 16.044 arriendos.", false],
   ["Grafos", "Serviría para película-actor, pero el resto del negocio no es de relaciones.", false],
   ["Documentos", "Cliente con arriendos y pagos, película con reparto, tienda con copias: se leen juntos.", true]].forEach(([t, d, ok], i) => {
    const y = 1.45 + i * 1.3;
    texto(s, ok ? "✓" : "✕", { x: 0.6, y, w: 0.45, h: 0.5, fontSize: 24, color: ok ? H.accent2 : H.accent3, bold: true });
    texto(s, t, { x: 1.15, y, w: 4.6, h: 0.4, fontSize: 18, fontFace: THEME.headFontFace, color: ok ? H.accent2 : H.dk1 });
    texto(s, d, { x: 1.15, y: y + 0.42, w: 4.6, h: 0.75, fontSize: 13.5, color: H.accent3 });
  });
  s.addImage({ path: MODELO_MONGO, x: 6.1, y: 1.4, w: 6.6, h: 6.6 * 1720 / 3000, altText: "Modelo final de la base sakila en MongoDB: siete colecciones y cómo se relacionan" });
  texto(s, "Embebemos si la relación es 1:1 o 1:pocos y se lee junta, referenciamos si es muchos a muchos o un catálogo que existe solo, y usamos referencia extendida si hacen falta las dos cosas.", { x: 6.1, y: 5.3, w: 6.6, h: 1.0, fontSize: 13, color: H.accent3 });
  s.addNotes("Hay cuatro tipos de bases NoSQL. Clave-valor no sirve porque Sakila busca por muchos campos. Columnar está hecha para volúmenes que Sakila no tiene. Grafos serviría solo para película-actor. El negocio es jerárquico: un cliente tiene sus arriendos y cada arriendo su pago, una película su reparto, una tienda sus copias. Por eso documentos, con siete colecciones y una regla clara para cada relación.");

  // 12. G. CRUD 1 ----------------------------------------------------------------------
  pres.addSection({ title: "G. CRUD en MongoDB" });
  s = nueva("CONTENIDO", "G. CRUD en MongoDB");
  s.addText("Arriendo en el mesón (1 de 2): buscar y validar", { placeholder: "title" });
  punto(s, "G", "Cómo implementamos las operaciones CRUD: un flujo de negocio completo");
  const pasos = ["0 Fecha de corte", "1 Buscar al cliente", "2 ¿Puede arrendar?", "3 Categoría favorita", "4 Copias libres"];
  pasos.forEach((p, i) => {
    const x = 0.6 + i * 2.45;
    texto(s, "Read", { x, y: 1.3, w: 2.2, h: 0.25, fontSize: 11, bold: true, color: H.accent2 });
    texto(s, p, { x, y: 1.55, w: 2.3, h: 0.35, fontSize: 15, fontFace: THEME.headFontFace, color: i === 2 ? H.dk1 : H.accent3 });
  });
  const puede = sinVacias(leer("q_puede.out"));
  const fo12 = consola(s, { x: 0.6, y: 2.2, w: 5.75, motor: "oracle", tamCodigo: 10.5, tamSalida: 10.5,
    codigo: leer("q_puede.sql").slice(2), salida: puede, resaltar: [3], etiqueta: "Oracle SQL: la función FN_PUEDE_ARRENDAR" });
  equivale(s, 6.42, 3.6);
  const m1 = tramoMongo("puede_1"), m554 = tramoMongo("puede_554");
  const fm12 = consola(s, { x: 6.95, y: 2.2, w: 5.75, motor: "mongo", tamCodigo: 10, tamSalida: 9.5, etiqueta: "MongoDB (mongosh): la misma regla como agregación (extracto)",
    codigo: ["db.customer.aggregate([", "  { $match: { customerId: id } },", "  { $project: { ...", "      pendientes: { $filter: {", "        input: '$rentals', as: 'r',", "        cond: { $eq: ['$$r.returnDate', null] } } } } },",
      "  { $lookup: { from: 'store', ... } },   // la copia", "  { $lookup: { from: 'film', ... } },    // su plazo", "  { $set: { diasAtraso: { $dateDiff: ... } } }, ...", "])"],
    salida: [m1.find((l) => l.includes("nombre")).trim() + " " + m1.find((l) => l.includes("respuesta")).trim()].concat(m554.filter((l) => /nombre|peorAtraso|copiaVencida|respuesta/.test(l)).map((l) => l.trim())),
    pie: "Salida real en mongosh (campos principales de cada cliente)", resaltar: [4] });
  texto(s, "Después recomienda según lo que ya vio (Classics) y busca copias libres en la tienda 1: ARIZONA BANG, copia 167.", { x: 0.6, y: Math.max(fo12, fm12) + 0.3, w: 12.1, h: 0.5, fontSize: 14, color: H.accent3 });
  s.addNotes("Para el CRUD mostramos lo que hace el encargado del mesón cuando llega un cliente. Primero lee: busca a MARY SMITH y revisa si puede arrendar. A la izquierda está la función de Oracle y a la derecha la misma regla escrita como agregación en MongoDB. Los dos dan lo mismo: MARY SMITH puede, y el cliente 554 queda bloqueado por la copia de ACADEMY DINOSAUR con 171 días de atraso.");

  // 13. G. CRUD 2 ----------------------------------------------------------------------
  s = nueva("CONTENIDO", "G. CRUD en MongoDB");
  s.addText("Arriendo en el mesón (2 de 2): crear, devolver y borrar", { placeholder: "title" });
  punto(s, "G", "Cómo implementamos las operaciones CRUD: un flujo de negocio completo");
  let f1 = consola(s, { x: 0.6, y: 1.3, w: 4.0, motor: "mongo", tamCodigo: 10, tamSalida: 9, etiqueta: "Create: el arriendo entra con su pago",
    codigo: ["db.customer.updateOne(", "  { customerId: 1 },", "  { $push: { rentals: {", "      rentalId: 16050,", "      inventoryId: 167,", "      payment: { amount: 2.99 } } } })"],
    salida: tramoMongo("create") });
  consola(s, { x: 0.6, y: f1 + 0.3, w: 4.0, motor: "mongo", tamCodigo: 10, tamSalida: 8, etiqueta: "Delete: un cliente con historial no se borra",
    codigo: ["db.customer.deleteOne({ customerId: 1,", "  rentals: { $size: 0 } })"], salida: tramoMongo("delete"), resaltar: [0] });
  const fu = consola(s, { x: 4.9, y: 1.3, w: 3.85, motor: "mongo", tamCodigo: 10, tamSalida: 9, etiqueta: "Update: devuelve 2 días tarde",
    codigo: ["db.customer.updateOne(", "  { customerId: 1 },", "  { $set: {", "    'rentals.$[r].returnDate':", "        fechaDevolucion,", "    'rentals.$[r].payment.amount':", "        montoFinal } },    // 4.99", "  { arrayFilters:", "      [{ 'r.rentalId': 16050 }] })"],
    salida: tramoMongo("update").concat(tramoMongo("update_lectura")), resaltar: [7] });
  equivale(s, 8.75, 3.0);
  consola(s, { x: 9.25, y: 1.3, w: 3.45, motor: "oracle", tamCodigo: 9, tamSalida: 9, etiqueta: "Oracle: la misma multa con tope",
    codigo: leer("q_multa2.sql"),
    salida: sinVacias(leer("q_multa2.out")), resaltar: [2] });
  texto(s, "En Oracle son dos INSERT; aquí, una sola escritura atómica. La multa es de 2 USD, lejos del tope de 28,99, y el pago final queda en 4,99. Al final, $pull anula el arriendo de prueba y MARY SMITH vuelve a sus 32 arriendos.", { x: 4.9, y: fu + 0.3, w: 7.8, h: 1.2, fontSize: 14, color: H.accent3 });
  s.addNotes("Después escribe. Create: el arriendo entra al cliente con $push, con el pago adentro, en una sola escritura. Update: en la devolución, arrayFilters cambia solo ese arriendo y aplica la misma multa con tope que en Oracle; a la derecha, la función de Oracle da el mismo resultado, 2 dólares. Delete: el filtro impide borrar a un cliente con historial, que es lo que en Oracle cuidan la FK y el trigger. Al terminar, la base queda como estaba.");

  // 14. H. Conclusiones ---------------------------------------------------------------
  pres.addSection({ title: "H. Conclusiones" });
  s = nueva("CONTENIDO", "H. Conclusiones");
  s.addText("Lo que aprendimos y lo que los datos no cuadran", { placeholder: "title" });
  punto(s, "H", "Conclusiones, argumentación y recomendaciones");
  [["La regla vive donde nadie la puede saltar", "Los triggers y las FK de Oracle la cumplen venga de donde venga la operación."],
   ["Cada base hace lo que mejor sabe", "Oracle para la plata y los bloqueos; MongoDB para leer fichas completas y un catálogo que crece."],
   ["Los documentos se diseñan, no se copian", "El mapeo automático metió el modelo relacional dentro de documentos; lo rehicimos relación por relación."],
   ["Cada objeto responde a una cifra", "33 cifras comprobadas en Oracle y 147 verificaciones en MongoDB."]].forEach(([t, d], i) => {
    const y = 1.45 + i * 1.3;
    texto(s, String(i + 1), { x: 0.6, y, w: 0.45, h: 0.5, fontSize: 26, fontFace: THEME.headFontFace, color: H.accent3 });
    texto(s, t, { x: 1.15, y, w: 5.5, h: 0.4, fontSize: 17, fontFace: THEME.headFontFace });
    texto(s, d, { x: 1.15, y: y + 0.42, w: 5.5, h: 0.75, fontSize: 13.5, color: H.accent3 });
  });
  s.addShape(pres.shapes.RECTANGLE, { x: 7.1, y: 1.4, w: 5.6, h: 5.3, fill: { color: H.dk1 }, line: { color: H.dk1 }, objectName: "Consistencia de los datos" });
  texto(s, "2 tiendas, clientes en 108 países", { x: 7.45, y: 1.7, w: 5.0, h: 0.5, fontSize: 22, fontFace: THEME.headFontFace, color: H.lt1 });
  texto(s, "Los 599 clientes viven en 108 países y 597 ciudades. Solo 5 viven en Canadá o Australia, donde están las tiendas.", { x: 7.45, y: 2.4, w: 4.95, h: 1.0, fontSize: 15, color: "D5DEE3" });
  texto(s, "Para un videoclub de barrio no tiene sentido: nadie viaja desde Japón a devolver una película en 3 días. Para un servicio de arriendo a distancia, sí.", { x: 7.45, y: 3.5, w: 4.95, h: 1.2, fontSize: 15, color: "D5DEE3" });
  texto(s, "Antes de mover plazos y multas hay que confirmar cuál es el negocio real. Si es a distancia, el plazo debería contar el envío, y eso explicaría parte del 45,8% de atrasos.", { x: 7.45, y: 4.85, w: 4.95, h: 1.5, fontSize: 15, color: H.lt1, bold: true });
  s.addNotes("Nos quedamos con cuatro ideas. La regla tiene que estar donde nadie se la pueda saltar. Cada motor se usa donde rinde. Un modelo de documentos se piensa según cómo se leen los datos. Y cada objeto se justifica con una cifra. Además, mirando los datos con ojos de negocio, apareció algo raro: dos tiendas físicas con clientes en 108 países. Como videoclub de barrio no cuadra; como servicio a distancia sí, y eso cambiaría cómo fijar plazos y multas.");

  // 15. H. Recomendaciones --------------------------------------------------------------
  s = nueva("CIERRE", "H. Conclusiones");
  s.addText("Lo que haríamos a continuación", { placeholder: "title" });
  punto(s, "H", "Conclusiones, argumentación y recomendaciones", true);
  [["Programar el cierre del mes", "PR_PROCESO_MENSUAL con DBMS_SCHEDULER, y que el job haga el COMMIT.", "Oracle"],
   ["Trigger compuesto", "Para arriendos de varias filas sin el error de tabla mutante ORA-04091.", "Oracle"],
   ["Auditoría de fila", "Guardar los valores de antes y de después con :OLD y :NEW.", "Oracle"],
   ["Validadores $jsonSchema", "Que MongoDB rechace documentos con tipos o campos obligatorios equivocados.", "MongoDB"],
   ["Transacciones y sincronización", "El arriendo en una transacción y una carga periódica desde Oracle con sus verificaciones.", "MongoDB"],
   ["Confirmar el negocio real", "Saber si Sakila es local o a distancia antes de cambiar plazos y multas.", "Negocio"]].forEach(([t, d, m], i) => {
    const x = 0.6 + (i % 3) * 4.1, y = 1.55 + Math.floor(i / 3) * 2.2;
    texto(s, m, { x, y, w: 3.8, h: 0.28, fontSize: 12, bold: true, color: m === "Oracle" ? H.accent6 : m === "MongoDB" ? "4FBF8F" : H.accent5 });
    texto(s, t, { x, y: y + 0.32, w: 3.8, h: 0.45, fontSize: 18, fontFace: THEME.headFontFace, color: H.lt1 });
    texto(s, d, { x, y: y + 0.82, w: 3.7, h: 1.0, fontSize: 14, color: "B8C4CB" });
  });
  texto(s, "Gracias. ¿Preguntas?", { x: 0.6, y: 6.15, w: 8, h: 0.6, fontSize: 26, fontFace: THEME.headFontFace, color: H.lt1 });
  s.addNotes("Cerramos con seis mejoras concretas: programar el cierre del mes, un trigger compuesto para arriendos de varias filas, una auditoría de fila, validadores de esquema en MongoDB, transacciones y sincronización entre las dos bases, y confirmar con el negocio si Sakila es local o a distancia antes de tocar plazos y multas. Quedamos atentos a sus preguntas.");

  await pres.writeFile({ fileName: SALIDA });
  await escribirTema(SALIDA, THEME);
  console.log("presentación lista:", SALIDA);
}

main().catch((e) => { console.error(e); process.exit(1); });
