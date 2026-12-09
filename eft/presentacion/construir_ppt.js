// Arma la presentación del EFT en el orden A a H que pide la pauta.
// Uso: NODE_PATH=<node_modules con pptxgenjs, react-icons, sharp> node construir_ppt.js <salida.pptx>
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require("/root/.claude/skills/synced/a9d280d0-0586-4e25-abb4-d3db5d9aa919_80d45461-5a53-4f88-87e9-df3c143dece5/pptx/scripts/apply_theme.js");

const SALIDA = process.argv[2] || "presentacion.pptx";
const RAIZ = path.resolve(__dirname, "..", "..");
const IMG = path.join(RAIZ, "eft/capturas/img_ppt");
const MODELO_MONGO = "/tmp/claude-0/s/348288290228/scratchpad/md/media_EP3/media/image1.png";

const THEME = {
  name: "Sakila EFT",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1E2A32", lt1: "FFFFFF", dk2: "17202A", lt2: "F3F5F6",
    accent1: "1F6F78", accent2: "C74634", accent3: "00684A", accent4: "E3A33B",
    accent5: "5B6770", accent6: "DCE7E9", hlink: "1F6F78", folHlink: "5B6770",
  },
};
const HEX = THEME.colors;
const MONO = "Consolas";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 pulgadas
pres.title = "Sakila: de registrar a controlar";
pres.author = "Grupo G01: Gabriel Sandoval, Simón Inostroza y Catalina Lobos";
pres.company = "Duoc UC · BDY1103";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ---------------------------------------------------------------- layouts
pres.defineSlideMaster({
  title: "PORTADA",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "etiqueta", type: "body", x: 0.8, y: 0.9, w: 11.5, h: 0.4, fontSize: 13, bold: true, color: C.accent4, charSpacing: 1 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.9, w: 7.6, h: 2.0, fontSize: 48, bold: true, color: C.background1, valign: "top", align: "left" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.0, w: 7.4, h: 0.9, fontSize: 20, color: "9FD3D8", valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENIDO",
  background: { color: C.background2 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "etiqueta", type: "body", x: 0.6, y: 0.3, w: 12.1, h: 0.35, fontSize: 12, bold: true, color: C.accent1, charSpacing: 1, margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.62, w: 12.1, h: 0.8, fontSize: 30, bold: true, color: C.text1, valign: "top", align: "left", margin: 0 }, text: "" } },
    { text: { text: "Sakila · Evaluación Final Transversal · BDY1103-003D · Grupo G01", options: { x: 0.6, y: 7.05, w: 8, h: 0.3, fontSize: 9, color: C.accent5, margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.05, w: 0.5, h: 0.3, fontSize: 9, color: C.accent5, align: "right" },
});
pres.defineSlideMaster({
  title: "CIERRE",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "etiqueta", type: "body", x: 0.6, y: 0.3, w: 12.1, h: 0.35, fontSize: 12, bold: true, color: C.accent4, charSpacing: 1, margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.62, w: 12.1, h: 0.8, fontSize: 30, bold: true, color: C.background1, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.2, y: 7.05, w: 0.5, h: 0.3, fontSize: 9, color: "9AA6AE", align: "right" },
});

// ---------------------------------------------------------------- utilidades
async function icono(Comp, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size }));
  const png = await sharp(Buffer.from(svg)).resize(size, size).png().toBuffer();
  return "image/png;base64," + png.toString("base64");
}

function texto(slide, t, o) {
  slide.addText(t, Object.assign({ isTextBox: true, margin: 0, valign: "top", fontSize: 14, color: C.text1 }, o));
}

function tarjeta(slide, x, y, w, h, nombre, fill = C.background1) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: "DDE3E6", width: 0.75 }, objectName: nombre,
  });
}

function dato(slide, x, y, w, grande, etiqueta, color = C.accent1, tam = 40) {
  texto(slide, grande, { x, y, w, h: 0.75, fontSize: tam, bold: true, color });
  texto(slide, etiqueta, { x, y: y + (tam <= 30 ? 0.55 : 0.78), w, h: 0.6, fontSize: 13, color: C.accent5 });
}

function codigo(slide, x, y, w, h, motor, lineas, tam = 11) {
  const oracle = motor === "oracle";
  texto(slide, oracle ? "Oracle SQL / PL/SQL" : "MongoDB (mongosh)", {
    x, y: y - 0.32, w, h: 0.28, fontSize: 11, bold: true, color: oracle ? C.accent2 : C.accent3,
  });
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.06,
    fill: { color: oracle ? C.background1 : C.text2 }, line: { color: oracle ? "D5DDE2" : HEX.dk2, width: 0.75 },
    objectName: oracle ? "Código Oracle" : "Código MongoDB",
  });
  slide.addText(lineas.join("\n"), {
    isTextBox: true, x: x + 0.15, y: y + 0.12, w: w - 0.3, h: h - 0.24, fontFace: MONO, fontSize: tam,
    color: oracle ? C.text1 : "E2E8F0", valign: "top", margin: 0, paraSpaceAfter: 0,
  });
}

function pastilla(slide, x, y, w, t, color) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.32, rectRadius: 0.16, fill: { color }, line: { color } });
  texto(slide, t, { x, y: y + 0.035, w, h: 0.28, fontSize: 11, bold: true, color: C.background1, align: "center" });
}

function nuevo(layout, seccion) {
  return pres.addSlide({ masterName: layout, sectionTitle: seccion });
}

// ---------------------------------------------------------------- diapositivas
async function main() {
  const ico = {
    buscar: await icono(fa.FaSearch, HEX.accent1),
    usuario: await icono(fa.FaUserCheck, HEX.accent1),
    estrella: await icono(fa.FaStar, HEX.accent1),
    caja: await icono(fa.FaBoxOpen, HEX.accent1),
    calendario: await icono(fa.FaCalendarAlt, HEX.accent1),
    crear: await icono(fa.FaPlusCircle, HEX.accent3),
    editar: await icono(fa.FaPen, HEX.accent3),
    borrar: await icono(fa.FaTrashAlt, HEX.accent3),
    base: await icono(fa.FaDatabase, HEX.lt1),
    hoja: await icono(fa.FaLeaf, HEX.lt1),
    mundo: await icono(fa.FaGlobeAmericas, HEX.accent4),
  };

  // 1. Portada ------------------------------------------------------------
  pres.addSection({ title: "Portada" });
  let s = nuevo("PORTADA", "Portada");
  s.addText("BDY1103 · TALLER DE BASE DE DATOS · EVALUACIÓN FINAL TRANSVERSAL", { placeholder: "etiqueta" });
  s.addText("Sakila: de registrar a controlar", { placeholder: "title" });
  s.addText("Solución PL/SQL en Oracle y modelo de documentos en MongoDB para una cadena de arriendo de películas", { placeholder: "body" });
  const etapas = [["1", "Análisis", "Bloques anónimos", HEX.accent2], ["2", "Control", "22 objetos PL/SQL", HEX.accent2], ["3", "Migración", "7 colecciones", HEX.accent3]];
  etapas.forEach(([n, t, d, col], i) => {
    const y = 1.95 + i * 1.25;
    s.addShape(pres.shapes.OVAL, { x: 9.2, y, w: 0.8, h: 0.8, fill: { color: col }, line: { color: col }, objectName: `Etapa ${n}` });
    texto(s, n, { x: 9.2, y: y + 0.17, w: 0.8, h: 0.5, fontSize: 22, bold: true, color: C.background1, align: "center" });
    texto(s, t, { x: 10.2, y: y + 0.05, w: 2.6, h: 0.4, fontSize: 20, bold: true, color: C.background1 });
    texto(s, d, { x: 10.2, y: y + 0.45, w: 2.6, h: 0.35, fontSize: 14, color: "B8C4CB" });
  });
  s.addImage({ data: ico.base, x: 9.42, y: 5.75, w: 0.36, h: 0.36 });
  texto(s, "Oracle 21c XE  ·  MongoDB 9.0.8", { x: 10.2, y: 5.78, w: 2.8, h: 0.35, fontSize: 13, color: "B8C4CB" });
  texto(s, "Gabriel Sandoval · Simón Inostroza · Catalina Lobos", { x: 0.8, y: 6.15, w: 8, h: 0.35, fontSize: 15, bold: true, color: C.background1 });
  texto(s, "Sección 003D · Grupo G01 · Docente: Igor Andrés Venegas Morales · 10 de diciembre de 2026", { x: 0.8, y: 6.55, w: 8.5, h: 0.3, fontSize: 12, color: "9AA6AE" });
  s.addNotes("Presentamos el proyecto semestral completo sobre Sakila, en tres etapas: análisis de los datos con bloques anónimos, control con objetos PL/SQL dentro de Oracle y migración a un modelo de documentos en MongoDB. La presentación sigue el orden de la pauta, de la A a la H.");

  // 2. A. Contexto ----------------------------------------------------------
  pres.addSection({ title: "A y B. Contexto y objetivos" });
  s = nuevo("CONTENIDO", "A y B. Contexto y objetivos");
  s.addText("A. CONTEXTO DEL NEGOCIO", { placeholder: "etiqueta" });
  s.addText("Sakila registra todo, pero no controla nada", { placeholder: "title" });
  tarjeta(s, 0.6, 1.7, 4.6, 4.95, "El negocio");
  texto(s, "El negocio", { x: 0.9, y: 1.95, w: 4, h: 0.4, fontSize: 18, bold: true });
  texto(s, "Videoclub con dos tiendas: Lethbridge (Canadá) y Woodridge (Australia). Datos de mayo de 2005 a febrero de 2006. Cobra 1 USD por cada día de atraso, sin tope.", { x: 0.9, y: 2.45, w: 4.05, h: 1.4, fontSize: 14 });
  dato(s, 0.9, 3.95, 2.0, "16.044", "arriendos", C.text1, 30);
  dato(s, 2.95, 3.95, 2.0, "599", "clientes", C.text1, 30);
  dato(s, 0.9, 5.25, 2.0, "4.581", "copias", C.text1, 30);
  dato(s, 2.95, 5.25, 2.0, "1.000", "películas", C.text1, 30);
  const cifras = [
    ["30%", "del ingreso son multas: 20.192 de 67.417 USD (H4)", C.accent2],
    ["45,8%", "de las devoluciones llega tarde (H3)", C.accent2],
    ["35.009 USD", "en 3.331 copias que aún no recuperan su costo (H7)", C.accent1],
    ["8 veces", "vale la multa sin tope de la copia más atrasada: 171 USD por una copia de 20,99 (H9)", C.accent1],
  ];
  cifras.forEach(([g, e, col], i) => {
    const x = 5.55 + (i % 2) * 3.6, y = 1.7 + Math.floor(i / 2) * 2.15;
    tarjeta(s, x, y, 3.4, 1.95, "Cifra " + (i + 1));
    texto(s, g, { x: x + 0.25, y: y + 0.2, w: 3.0, h: 0.7, fontSize: 34, bold: true, color: col });
    texto(s, e, { x: x + 0.25, y: y + 0.95, w: 3.0, h: 0.9, fontSize: 13, color: C.accent5 });
  });
  texto(s, "Además: 490 clientes arrendaron con otra copia vencida en casa, 5 pagos no dicen a qué arriendo corresponden y ninguna tabla guarda quién cambió los datos.", { x: 5.55, y: 6.05, w: 7.0, h: 0.6, fontSize: 13, italic: true, color: C.text1 });
  s.addNotes("Sakila es un videoclub con dos tiendas. La base guarda todo, pero no aplica ninguna regla. Cuatro cifras lo muestran en dinero: el 30% del ingreso son multas, así que cambiar la multa tiene costo; casi la mitad de las devoluciones llega tarde; hay 35 mil dólares en copias que todavía no se pagan solas; y sin tope, la multa de la copia más atrasada vale 8 veces la copia, así que al cliente le conviene quedársela.");

  // 3. B. Objetivos -------------------------------------------------------
  s = nuevo("CONTENIDO", "A y B. Contexto y objetivos");
  s.addText("B. CÓMO LA SOLUCIÓN CUMPLE LOS OBJETIVOS DEL NEGOCIO", { placeholder: "etiqueta" });
  s.addText("Tres etapas, un mismo negocio, cada regla con un resultado medible", { placeholder: "title" });
  const pasos = [
    ["1. Análisis", "Oracle", "Bloques anónimos con RECORD, VARRAY, cursores y excepciones miden los problemas H1 a H10.", HEX.accent2],
    ["2. Control", "Oracle", "22 objetos: funciones, procedimientos, 2 packages y 6 triggers, sin tocar las tablas de Sakila.", HEX.accent2],
    ["3. Migración", "MongoDB", "Modelo de 7 colecciones corregido desde el mapeo automático, verificado contra Oracle, con CRUD.", HEX.accent3],
  ];
  pasos.forEach(([t, motor, d, col], i) => {
    const x = 0.6 + i * 4.1;
    tarjeta(s, x, 1.65, 3.9, 1.75, t);
    texto(s, t, { x: x + 0.25, y: 1.82, w: 2.3, h: 0.4, fontSize: 18, bold: true });
    pastilla(s, x + 2.55, 1.85, 1.15, motor, col);
    texto(s, d, { x: x + 0.25, y: 2.3, w: 3.45, h: 1.0, fontSize: 13, color: C.accent5 });
    if (i < 2) s.addShape(pres.shapes.LINE, { x: x + 3.92, y: 2.52, w: 0.16, h: 0, line: { color: "8FA3AD", width: 1.5, endArrowType: "triangle" } });
  });
  const filas = [
    ["Objetivo del negocio", "Resultado", "Cómo"],
    ["Nadie arrienda si está inactivo o atrasado", "583 de 599 clientes pueden arrendar; 16 quedan bloqueados con su motivo", "FN_PUEDE_ARRENDAR y TRG_VALIDA_ARRIENDO"],
    ["Premiar al cliente puntual, no solo multar", "78 ORO, 347 PLATA y 174 BRONCE, con límite de copias por medalla", "PKG_RESPONSABILIDAD_CLIENTE"],
    ["Que la multa nunca supere el valor de la copia", "Se cobra sola al devolver, con tope en el costo de reposición", "FN_MULTA_CON_TOPE y TRG_TOPE_MULTA_DEVOLUCION"],
    ["Decidir con cifras", "3 días más de plazo: atrasos de 45,8% a 14,0%, pero se dejan de cobrar 16.410 USD", "PKG_COBRANZA_INVENTARIO"],
    ["Leer una ficha en una sola consulta", "El cliente con sus arriendos y pagos en un documento: un findOne", "MongoDB: customer y film"],
  ];
  s.addTable(filas.map((f, i) => f.map((c) => ({ text: c, options: i === 0
    ? { bold: true, color: C.background1, fill: { color: C.accent1 } }
    : { color: C.text1, fill: { color: i % 2 ? C.background1 : "F7F9FA" } } }))), {
    x: 0.6, y: 3.7, w: 12.1, colW: [3.6, 5.2, 3.3], fontSize: 12.5, rowH: 0.5, valign: "middle",
    border: { type: "solid", pt: 0.5, color: "DDE3E6" }, margin: [0.04, 0.1, 0.04, 0.1],
  });
  s.addNotes("El proyecto avanza en tres etapas sobre la misma empresa. Cada objetivo del negocio quedó con un resultado medible: hoy 583 de 599 clientes pueden arrendar y los 16 bloqueados tienen un motivo claro. La gerencia, además, tiene una decisión con números: dar 3 días más de plazo baja los atrasos a 14%, pero cuesta 16.410 dólares de multas.");

  // 4. C. RECORD y VARRAY ---------------------------------------------------
  pres.addSection({ title: "C. Bloques PL/SQL" });
  s = nuevo("CONTENIDO", "C. Bloques PL/SQL");
  s.addText("C. CÓMO LOS BLOQUES PL/SQL PROCESAN LOS DATOS Y GENERAN INFORMACIÓN", { placeholder: "etiqueta" });
  s.addText("Un RECORD trae cada copia y un VARRAY la clasifica por riesgo", { placeholder: "title" });
  codigo(s, 0.6, 2.0, 6.3, 3.75, "oracle", [
    "TYPE R_FUGA IS RECORD(            -- una copia fuera",
    "    RENTAL_ID        RENTAL.RENTAL_ID%TYPE,",
    "    TITULO           FILM.TITLE%TYPE,",
    "    REPLACEMENT_COST FILM.REPLACEMENT_COST%TYPE,",
    "    DIAS_ATRASO      NUMBER  -- ... 8 campos",
    ");",
    "TYPE T_UMBRAL IS VARRAY(5) OF NUMBER;",
    "V_UMBRAL T_UMBRAL := T_UMBRAL(0, 30, 90, 180, 999999);",
    "V_BANDA  T_BANDA  := T_BANDA('VIGENTE','RECUPERABLE',",
    "                     'DUDOSA','PERDIDA','INCOBRABLE');",
    "",
    "FOR I IN 1 .. V_UMBRAL.COUNT LOOP",
    "    IF V_FUGA.DIAS_ATRASO <= V_UMBRAL(I) THEN",
    "        V_CONTEO(I)  := V_CONTEO(I) + 1;",
    "        V_CAPITAL(I) := V_CAPITAL(I) + V_FUGA.REPLACEMENT_COST;",
    "        EXIT;     -- bandas excluyentes",
    "    END IF;",
    "END LOOP;",
  ], 11);
  s.addImage({ path: path.join(IMG, "PPT_BANDAS.png"), x: 7.2, y: 1.7, w: 5.5, h: 5.5 * 446 / 1310 });
  const bullets = [
    { text: "183 copias fuera: 182 en plazo y 1 PERDIDA, con 171 días de atraso.", options: { bullet: true, breakLine: true } },
    { text: "El VARRAY(5) es la política de cobranza: 5 bandas. Cambiar un umbral es cambiar un literal, no la lógica.", options: { bullet: true, breakLine: true } },
    { text: "3 arreglos en vez de 15 variables sueltas; el RECORD viaja completo como parámetro.", options: { bullet: true, breakLine: true } },
    { text: "En la etapa 2 las bandas pasaron a PKG_COBRANZA_INVENTARIO como VARRAY privado.", options: { bullet: true } },
  ];
  texto(s, bullets, { x: 7.2, y: 3.75, w: 5.5, h: 2.9, fontSize: 14, paraSpaceAfter: 8 });
  s.addNotes("El bloque 3 recorre las copias que no han vuelto. Cada copia llega en un RECORD con sus ocho datos. Un VARRAY de cinco posiciones guarda la política de cobranza: cinco bandas de atraso. El tamaño 5 no es técnico, lo fija el negocio. Un FOR compara el atraso con cada umbral y se detiene en el primero que lo cubre. Resultado real: 182 copias en plazo y una perdida.");

  // 5. C. Cursores y excepciones -------------------------------------------
  s = nuevo("CONTENIDO", "C. Bloques PL/SQL");
  s.addText("C. CÓMO LOS BLOQUES PL/SQL PROCESAN LOS DATOS Y GENERAN INFORMACIÓN", { placeholder: "etiqueta" });
  s.addText("Dos loops anidados y excepciones que avisan del negocio", { placeholder: "title" });
  tarjeta(s, 0.6, 1.7, 5.6, 3.1, "Loop externo", "E8F1F2");
  texto(s, "LOOP EXTERNO · cursor sin parámetros", { x: 0.85, y: 1.85, w: 5.1, h: 0.3, fontSize: 12, bold: true, color: C.accent1 });
  texto(s, "C_TIENDAS: recorre las 2 sucursales con su ciudad y país", { x: 0.85, y: 2.15, w: 5.1, h: 0.35, fontSize: 14, bold: true });
  tarjeta(s, 1.0, 2.65, 4.95, 1.9, "Loop interno");
  texto(s, "LOOP INTERNO · cursor con parámetro", { x: 1.2, y: 2.8, w: 4.6, h: 0.3, fontSize: 12, bold: true, color: C.accent1 });
  texto(s, "C_FUGAS(P_STORE_ID): las copias fuera de esa tienda, ya unidas con INVENTORY y FILM. Se abre una vez por tienda: si abre una tercera, el código no cambia.", { x: 1.2, y: 3.1, w: 4.6, h: 1.35, fontSize: 13, color: C.accent5 });
  s.addImage({ path: path.join(IMG, "PPT_RESPONSABILIDAD.png"), x: 0.6, y: 5.0, w: 3.7, h: 3.7 * 374 / 950 });
  texto(s, "Bloque 2, mismo patrón: 45,8% tarde, casi igual en ambas tiendas (46,3% y 45,4%). El problema es la política, no una sucursal.", { x: 4.45, y: 5.05, w: 1.85, h: 1.6, fontSize: 12, color: C.accent5 });
  tarjeta(s, 6.6, 1.7, 2.95, 3.6, "Predefinidas");
  texto(s, "Predefinidas por Oracle", { x: 6.8, y: 1.85, w: 2.6, h: 0.35, fontSize: 15, bold: true, color: C.accent2 });
  texto(s, "Falla técnica: el motor la detecta solo", { x: 6.8, y: 2.2, w: 2.6, h: 0.5, fontSize: 11, italic: true, color: C.accent5 });
  texto(s, [
    { text: "NO_DATA_FOUND: tienda sin gerente", options: { bullet: true, breakLine: true } },
    { text: "TOO_MANY_ROWS: más de un gerente", options: { bullet: true, breakLine: true } },
    { text: "ZERO_DIVIDE: copia con costo 0", options: { bullet: true } },
  ], { x: 6.8, y: 2.75, w: 2.65, h: 2.4, fontSize: 13, paraSpaceAfter: 6 });
  tarjeta(s, 9.75, 1.7, 2.95, 3.6, "Propias");
  texto(s, "Definidas por nosotros", { x: 9.95, y: 1.85, w: 2.6, h: 0.35, fontSize: 15, bold: true, color: C.accent1 });
  texto(s, "La consulta funciona; el resultado viola una regla", { x: 9.95, y: 2.2, w: 2.6, h: 0.5, fontSize: 11, italic: true, color: C.accent5 });
  texto(s, [
    { text: "E_MULTA_SUPERA_VALOR: se disparó 1 vez, multa 8,1 veces la copia", options: { bullet: true, breakLine: true } },
    { text: "E_TIENDA_SIN_FUGAS: buena noticia, no error", options: { bullet: true, breakLine: true } },
    { text: "RAISE_APPLICATION_ERROR -20101 a -20304 en los objetos", options: { bullet: true } },
  ], { x: 9.95, y: 2.75, w: 2.65, h: 2.5, fontSize: 13, paraSpaceAfter: 6 });
  tarjeta(s, 6.6, 5.5, 6.1, 1.15, "Dónde se capturan", "FFF6E5");
  texto(s, "Si afecta a una fila o tienda: bloque BEGIN ... EXCEPTION anidado y el recorrido sigue. Si es inesperado: WHEN OTHERS cierra los cursores. Los objetos usan SAVEPOINT y RAISE, nunca COMMIT.", { x: 6.8, y: 5.62, w: 5.75, h: 0.95, fontSize: 12.5 });
  s.addNotes("Los bloques tienen dos niveles: el cursor sin parámetros recorre las tiendas y, por cada una, el cursor con parámetro recorre sus copias. Las excepciones predefinidas cubren fallas técnicas, como un SELECT INTO sin filas. Las propias cubren reglas que Oracle no conoce: E_MULTA_SUPERA_VALOR detectó la copia cuya multa ya vale 8 veces su costo, y ese hallazgo justifica la función de multa con tope.");

  // 6. D. Integración --------------------------------------------------------
  pres.addSection({ title: "D. Integración de objetos" });
  s = nuevo("CONTENIDO", "D. Integración de objetos");
  s.addText("D. CÓMO SE INTEGRAN FUNCIONES, PROCEDIMIENTOS, PACKAGES Y TRIGGERS", { placeholder: "etiqueta" });
  s.addText("Cada regla está escrita una sola vez y se aplica sola", { placeholder: "title" });
  const tipos = { evento: ["F3F5F6", "8FA3AD"], trigger: ["FBEAD8", HEX.accent4], funcion: ["DCEDEF", HEX.accent1], proc: ["E3E9F3", "4A6FA5"], tabla: ["EEEEEE", "8A8A8A"] };
  const flujos = [
    ["Un arriendo en el mesón", [["INSERT en RENTAL", "evento"], ["TRG_VALIDA_ARRIENDO\nfila · BEFORE", "trigger"], ["FN_PUEDE_ARRENDAR\nSI · INACTIVO · ATRASO · LIMITE", "funcion"], ["SP_MEDALLA_CLIENTE\nFN_LIMITE_ARRIENDOS", "proc"]], "Si no es SI: error -20303 con el motivo"],
    ["Una devolución", [["UPDATE de RETURN_DATE", "evento"], ["TRG_TOPE_MULTA_DEVOLUCION\nfila · AFTER", "trigger"], ["FN_MULTA_CON_TOPE\nnunca más que la copia", "funcion"], ["INSERT del pago\nSEQ_PAYMENT_ID", "tabla"]], "Ese pago dispara TRG_VALIDA_PAGO_RENTAL y TRG_AUDITA_PAYMENT"],
    ["El cierre del mes", [["PR_PROCESO_MENSUAL\nPKG_RESPONSABILIDAD_CLIENTE", "proc"], ["SP_ACTUALIZA_MEDALLAS\nSAVEPOINT, sin COMMIT", "proc"], ["FN_MEDALLA\nFN_PORCENTAJE_EN_PLAZO", "funcion"], ["CLIENTE_MEDALLA\nMERGE de 599 clientes", "tabla"]], "La gerencia: PKG_COBRANZA_INVENTARIO con fuga, rentabilidad y simulación"],
  ];
  flujos.forEach(([nombre, cajas, pie], fi) => {
    const y = 1.75 + fi * 1.72;
    texto(s, nombre, { x: 0.6, y: y + 0.3, w: 1.7, h: 0.7, fontSize: 14, bold: true, color: C.text1 });
    cajas.forEach(([t, tipo], ci) => {
      const x = 2.35 + ci * 2.62;
      const [fill, line] = tipos[tipo];
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 2.42, h: 1.05, rectRadius: 0.08, fill: { color: fill }, line: { color: line, width: 1.25 }, objectName: t.split("\n")[0] });
      const [a, b] = t.split("\n");
      s.addText([{ text: a, options: { bold: true, fontSize: 10.5, breakLine: true } }, { text: b || "", options: { fontSize: 10, color: C.accent5 } }],
        { isTextBox: true, x: x + 0.06, y: y + 0.08, w: 2.3, h: 0.9, align: "center", valign: "middle", margin: 0, color: C.text1 });
      if (ci < cajas.length - 1) s.addShape(pres.shapes.LINE, { x: x + 2.42, y: y + 0.52, w: 0.2, h: 0, line: { color: "8FA3AD", width: 1.5, endArrowType: "triangle" } });
    });
    texto(s, pie, { x: 2.35, y: y + 1.12, w: 10.3, h: 0.3, fontSize: 11, italic: true, color: C.accent5 });
  });
  const ley = [["Evento", "evento"], ["Trigger", "trigger"], ["Función", "funcion"], ["Procedimiento", "proc"], ["Tabla", "tabla"]];
  ley.forEach(([t, tipo], i) => {
    const [fill, line] = tipos[tipo];
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 2.35 + i * 1.6, y: 6.75, w: 0.25, h: 0.2, rectRadius: 0.04, fill: { color: fill }, line: { color: line } });
    texto(s, t, { x: 2.68 + i * 1.6, y: 6.73, w: 1.3, h: 0.25, fontSize: 10, color: C.accent5 });
  });
  s.addNotes("Así se conectan los objetos. En un arriendo, el trigger no repite la regla: le pregunta a FN_PUEDE_ARRENDAR, que usa la medalla y el límite del package. En una devolución, el trigger llama a la función de multa con tope e inserta el pago, y ese pago dispara la validación y la auditoría: un solo UPDATE pone en marcha cuatro triggers. Al cierre del mes, el package recalcula las medallas de los 599 clientes con un MERGE.");

  // 7. D. Packages y triggers ----------------------------------------------
  s = nuevo("CONTENIDO", "D. Integración de objetos");
  s.addText("D. CÓMO SE INTEGRAN FUNCIONES, PROCEDIMIENTOS, PACKAGES Y TRIGGERS", { placeholder: "etiqueta" });
  s.addText("Packages: lo público es la puerta, lo privado es la política", { placeholder: "title" });
  const paquetes = [
    ["PKG_RESPONSABILIDAD_CLIENTE", "Cómo se comporta cada cliente",
      "FN_MEDALLA · FN_LIMITE_ARRIENDOS · PR_REPORTE_TIENDA · PR_PROCESO_MENSUAL",
      "Umbrales ORO y PLATA · límites por medalla · FN_TASA_ESPERADA · FN_INDICE_AJUSTADO",
      "2 min 41 s → 2 s", "el proceso de 599 clientes, con RESULT_CACHE"],
    ["PKG_COBRANZA_INVENTARIO", "Lo que mira la gerencia financiera",
      "PR_REPORTE_FUGA · PR_REPORTE_FUGA_TIENDA · PR_REPORTE_RENTABILIDAD · PR_SIMULA_PLAZO · PR_PROCESO_MENSUAL",
      "VARRAY de bandas y umbrales · FN_CLASIFICA_BANDA · PR_IMPRIMIR",
      "−16.410 USD", "por bajar los atrasos de 45,8% a 14,0% con 3 días más"],
  ];
  paquetes.forEach(([n, rol, pub, priv, g, e], i) => {
    const x = 0.6 + i * 6.15;
    tarjeta(s, x, 1.65, 5.95, 3.55, n);
    texto(s, n, { x: x + 0.25, y: 1.8, w: 5.5, h: 0.4, fontSize: 17, bold: true });
    texto(s, rol, { x: x + 0.25, y: 2.18, w: 5.5, h: 0.3, fontSize: 12, italic: true, color: C.accent5 });
    pastilla(s, x + 0.25, 2.6, 1.0, "Público", HEX.accent1);
    texto(s, pub, { x: x + 1.4, y: 2.6, w: 4.35, h: 0.75, fontSize: 12 });
    pastilla(s, x + 0.25, 3.45, 1.0, "Privado", HEX.accent5);
    texto(s, priv, { x: x + 1.4, y: 3.45, w: 4.35, h: 0.75, fontSize: 12 });
    texto(s, g, { x: x + 0.25, y: 4.3, w: 2.6, h: 0.6, fontSize: 24, bold: true, color: i ? C.accent2 : C.accent1 });
    texto(s, e, { x: x + 2.9, y: 4.36, w: 2.85, h: 0.7, fontSize: 12, color: C.accent5 });
  });
  tarjeta(s, 0.6, 5.4, 5.95, 1.3, "Triggers de fila");
  texto(s, "3 triggers de fila (FOR EACH ROW)", { x: 0.85, y: 5.5, w: 5.5, h: 0.3, fontSize: 14, bold: true, color: C.accent4 });
  texto(s, "VALIDA_PAGO_RENTAL, VALIDA_ARRIENDO y TOPE_MULTA_DEVOLUCION: necesitan los datos de cada fila con :NEW.", { x: 0.85, y: 5.85, w: 5.5, h: 0.8, fontSize: 12.5 });
  tarjeta(s, 6.75, 5.4, 5.95, 1.3, "Triggers de sentencia");
  texto(s, "3 triggers de sentencia", { x: 7.0, y: 5.5, w: 5.5, h: 0.3, fontSize: 14, bold: true, color: C.accent4 });
  texto(s, "BLOQUEA_BORRADO_RENTAL y AUDITA_RENTAL / AUDITA_PAYMENT: una vez por orden, aunque cambie miles de filas o ninguna.", { x: 7.0, y: 5.85, w: 5.5, h: 0.8, fontSize: 12.5 });
  s.addNotes("Cada package reúne una responsabilidad del negocio. La especificación muestra solo lo que otros necesitan llamar; los umbrales y las bandas quedan privados, se cambian recompilando el body y nadie de afuera puede usarlos: Oracle responde PLS-00302. PKG_COBRANZA_INVENTARIO entrega a la gerencia el dilema completo: alargar el plazo baja los atrasos, pero cuesta 16.410 dólares. Los triggers de fila validan cada arriendo o pago; los de sentencia bloquean borrados y auditan una vez por orden.");

  // 8. D. Validación y reutilización ----------------------------------------
  s = nuevo("CONTENIDO", "D. Integración de objetos");
  s.addText("D. CÓMO SE INTEGRAN FUNCIONES, PROCEDIMIENTOS, PACKAGES Y TRIGGERS", { placeholder: "etiqueta" });
  s.addText("Probado de punta a punta y listo para otras aplicaciones", { placeholder: "title" });
  [["22 / 22", "objetos en estado VALID", C.accent1], ["0", "filas en USER_ERRORS", C.accent1], ["33 / 33", "cifras H1 a H10 verificadas en Oracle", C.accent3], ["31 s", "instalación completa sobre un esquema limpio", C.accent4]].forEach(([g, e, col], i) => {
    const x = 0.6 + i * 3.08;
    tarjeta(s, x, 1.7, 2.88, 1.85, "Prueba " + (i + 1));
    texto(s, g, { x: x + 0.25, y: 1.85, w: 2.5, h: 0.8, fontSize: 40, bold: true, color: col });
    texto(s, e, { x: x + 0.25, y: 2.7, w: 2.45, h: 0.7, fontSize: 13, color: C.accent5 });
  });
  texto(s, "Una aplicación web, un reporte gerencial o un job los usa igual que SQL Developer:", { x: 0.6, y: 3.95, w: 7.0, h: 0.35, fontSize: 14, bold: true });
  codigo(s, 0.6, 4.6, 7.0, 2.05, "oracle", [
    "SELECT C.CUSTOMER_ID,",
    "       PKG_RESPONSABILIDAD_CLIENTE.FN_MEDALLA(C.CUSTOMER_ID) MEDALLA,",
    "       FN_PUEDE_ARRENDAR(C.CUSTOMER_ID)                      PUEDE",
    "FROM   CUSTOMER C WHERE C.STORE_ID = 1;",
    "",
    "CALL PKG_COBRANZA_INVENTARIO.PR_REPORTE_RENTABILIDAD(1);",
  ], 11);
  tarjeta(s, 7.9, 3.95, 4.8, 2.7, "Reutilización");
  texto(s, [
    { text: "Funciones dentro de un SELECT: la regla no se copia, se llama.", options: { bullet: true, breakLine: true } },
    { text: "Parámetros en vez de valores fijos: sirve para cualquier tienda o cliente.", options: { bullet: true, breakLine: true } },
    { text: "Ningún objeto hace COMMIT: se suman a la transacción de quien llama.", options: { bullet: true, breakLine: true } },
    { text: "PR_PROCESO_MENSUAL programado con DBMS_SCHEDULER.", options: { bullet: true } },
  ], { x: 8.15, y: 4.15, w: 4.35, h: 2.4, fontSize: 13, paraSpaceAfter: 6 });
  s.addNotes("Probamos todo sobre un esquema recién instalado: el script consolidado instala los 22 objetos en 31 segundos, sin errores de compilación, y compara 33 cifras con las del informe, todas OK. Los objetos están hechos para reutilizarse: una aplicación de mesón llama a FN_PUEDE_ARRENDAR en un SELECT, y como no hacen COMMIT, se combinan dentro de la transacción de quien los use.");

  // 9. E. Relacional vs documentos ----------------------------------------
  pres.addSection({ title: "E y F. Modelo no relacional" });
  s = nuevo("CONTENIDO", "E y F. Modelo no relacional");
  s.addText("E. DIFERENCIAS ENTRE EL MODELO RELACIONAL Y EL NO RELACIONAL", { placeholder: "etiqueta" });
  s.addText("Película-actor: 2 JOIN en Oracle, una sola lectura en MongoDB", { placeholder: "title" });
  ["FILM", "FILM_ACTOR", "ACTOR"].forEach((t, i) => {
    const x = 0.6 + i * 2.05;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.75, w: 1.75, h: 0.55, rectRadius: 0.06, fill: { color: "FBE9E6" }, line: { color: HEX.accent2, width: 1 }, objectName: t });
    texto(s, t, { x, y: 1.88, w: 1.75, h: 0.3, fontSize: 12, bold: true, align: "center", color: C.accent2 });
    if (i < 2) s.addShape(pres.shapes.LINE, { x: x + 1.75, y: 2.02, w: 0.3, h: 0, line: { color: HEX.accent2, width: 1.25 } });
  });
  codigo(s, 0.6, 2.85, 5.85, 2.3, "oracle", [
    "SELECT a.first_name, a.last_name",
    "FROM   film f",
    "JOIN   film_actor fa ON fa.film_id  = f.film_id",
    "JOIN   actor a       ON a.actor_id  = fa.actor_id",
    "WHERE  f.title = 'ACADEMY DINOSAUR';",
  ], 12);
  texto(s, "≡", { x: 6.45, y: 3.35, w: 0.45, h: 0.8, fontSize: 40, bold: true, color: C.accent5, align: "center" });
  codigo(s, 6.9, 1.85, 5.8, 3.3, "mongo", [
    "{ filmId: 1, title: 'ACADEMY DINOSAUR',",
    "  category: { categoryId: 6, name: 'Documentary' },",
    "  actors: [",
    "    { actorId: 188, firstName: 'ROCK', lastName: 'DUKAKIS' },",
    "    { actorId: 198, firstName: 'MARY', lastName: 'KEITEL' }, ...",
    "  ] }",
    "",
    "db.film.findOne({ title: 'ACADEMY DINOSAUR' },",
    "  { 'actors.firstName': 1, 'actors.lastName': 1 })",
  ], 10);
  [["5.462", "relaciones película-actor conservadas, igual que Oracle"], ["0 JOIN", "el reparto se lee con la película, sin $lookup"], ["multikey", "índice en actors.actorId: las películas de un actor sin recorrer las 1.000"]].forEach(([g, e], i) => {
    const x = 0.6 + i * 4.1;
    texto(s, g, { x, y: 5.5, w: 3.9, h: 0.6, fontSize: 28, bold: true, color: C.accent3 });
    texto(s, e, { x, y: 6.1, w: 3.8, h: 0.6, fontSize: 13, color: C.accent5 });
  });
  s.addNotes("La diferencia se ve mejor en una relación muchos a muchos. En Oracle, película y actor se unen por la tabla puente FILM_ACTOR, y leer el reparto exige dos JOIN. En MongoDB el reparto vive dentro de la película como referencia extendida: el id del actor para cruzar con su colección y el nombre para mostrarlo sin $lookup. Conservamos las 5.462 relaciones y un índice multikey permite buscar las películas de un actor.");

  // 10. E. Comparación -------------------------------------------------------
  s = nuevo("CONTENIDO", "E y F. Modelo no relacional");
  s.addText("E. DIFERENCIAS ENTRE EL MODELO RELACIONAL Y EL NO RELACIONAL", { placeholder: "etiqueta" });
  s.addText("Mismo negocio, dos formas de guardarlo, cada una donde rinde", { placeholder: "title" });
  const comp = [
    ["", "Oracle (relacional)", "MongoDB (documentos)"],
    ["Estructura", "Tablas con esquema fijo, normalizadas", "Documentos con subdocumentos y arreglos; esquema flexible"],
    ["Integridad", "PK, FK, CHECK y triggers: el motor la garantiza", "La garantiza el código: índices únicos y filtros antes de borrar"],
    ["Leer la ficha de un cliente", "6 tablas con JOIN", "Un findOne: arriendos y pagos embebidos"],
    ["Cambiar el esquema", "ALTER TABLE sobre tablas con datos", "Se agrega el campo en los documentos nuevos"],
    ["Transacciones", "ACID entre varias tablas", "Atómica por documento; entre documentos, solo si se pide"],
  ];
  s.addTable(comp.map((f, i) => f.map((c, j) => ({ text: c, options: i === 0
    ? { bold: true, color: C.background1, fill: { color: j === 1 ? C.accent2 : j === 2 ? C.accent3 : C.text2 } }
    : { bold: j === 0, color: C.text1, fill: { color: i % 2 ? C.background1 : "F7F9FA" } } }))), {
    x: 0.6, y: 1.65, w: 12.1, colW: [2.9, 4.4, 4.8], fontSize: 13, rowH: 0.55, valign: "middle",
    border: { type: "solid", pt: 0.5, color: "DDE3E6" }, margin: [0.04, 0.12, 0.04, 0.12],
  });
  tarjeta(s, 0.6, 5.35, 5.95, 1.35, "Oracle en la solución", "FBEFED");
  texto(s, "Oracle se queda con lo que no puede fallar", { x: 0.85, y: 5.47, w: 5.5, h: 0.35, fontSize: 14, bold: true, color: C.accent2 });
  texto(s, "Multas, pagos, bloqueos y auditoría: es la fuente de verdad, y cada cifra de MongoDB se verificó contra ella.", { x: 0.85, y: 5.85, w: 5.5, h: 0.8, fontSize: 12.5 });
  tarjeta(s, 6.75, 5.35, 5.95, 1.35, "MongoDB en la solución", "E6F2EE");
  texto(s, "MongoDB se queda con lo que se lee completo", { x: 7.0, y: 5.47, w: 5.5, h: 0.35, fontSize: 14, bold: true, color: C.accent3 });
  texto(s, "La ficha del cliente en el mesón y el catálogo que crece: un actor sin películas o un idioma nuevo ya tienen dónde ir.", { x: 7.0, y: 5.85, w: 5.5, h: 0.8, fontSize: 12.5 });
  s.addNotes("No reemplazamos una base por otra: cada una hace lo que mejor hace. Oracle garantiza la integridad con el motor, por eso las reglas de dinero siguen ahí. MongoDB lee una entidad completa sin JOIN y acepta cambios de estructura sin migrar tablas. El costo es que la integridad entre colecciones la escribimos nosotros, con índices únicos y filtros antes de borrar.");

  // 11. F. Por qué documentos -----------------------------------------------
  s = nuevo("CONTENIDO", "E y F. Modelo no relacional");
  s.addText("F. POR QUÉ ELEGIMOS UN MODELO DE DOCUMENTOS", { placeholder: "etiqueta" });
  s.addText("Documentos, porque Sakila se lee por entidades completas", { placeholder: "title" });
  const tiposNoSQL = [
    ["Clave-valor", "Solo busca por la clave. Sakila consulta por categoría, actor y fechas.", false],
    ["Columnar", "Hecho para escrituras masivas. Sakila tiene 16.044 arriendos.", false],
    ["Grafos", "Serviría para película-actor, pero el resto del negocio no es de relaciones.", false],
    ["Documentos", "Cliente con arriendos y pagos, película con reparto, tienda con copias: se leen juntos.", true],
  ];
  tiposNoSQL.forEach(([t, d, ok], i) => {
    const y = 1.7 + i * 1.25;
    tarjeta(s, 0.6, y, 5.2, 1.1, t, ok ? "E6F2EE" : C.background1);
    texto(s, ok ? "✓" : "✕", { x: 0.8, y: y + 0.22, w: 0.5, h: 0.6, fontSize: 26, bold: true, color: ok ? C.accent3 : C.accent2, align: "center" });
    texto(s, t, { x: 1.45, y: y + 0.12, w: 4.2, h: 0.35, fontSize: 15, bold: true, color: ok ? C.accent3 : C.text1 });
    texto(s, d, { x: 1.45, y: y + 0.47, w: 4.2, h: 0.6, fontSize: 12, color: C.accent5 });
  });
  s.addImage({ path: MODELO_MONGO, x: 6.1, y: 1.75, w: 6.6, h: 6.6 * 1720 / 3000 });
  texto(s, "Embeber si es 1:1 o 1:pocos y se lee junto · referenciar si es muchos a muchos o un catálogo que existe solo · referencia extendida si se necesitan las dos cosas", { x: 6.1, y: 5.65, w: 6.6, h: 0.9, fontSize: 12, italic: true, color: C.accent5 });
  s.addNotes("Hay cuatro tipos de bases NoSQL. Clave-valor no sirve porque Sakila consulta por muchos campos. Columnar está pensada para volúmenes que Sakila no tiene. Grafos serviría solo para película-actor. El negocio es jerárquico: un cliente tiene sus arriendos y cada arriendo su pago; una película su reparto; una tienda sus copias. Por eso documentos. El modelo final tiene 7 colecciones, y la regla para cada relación fue embeber, referenciar o usar referencia extendida.");

  // 12. G. CRUD: leer --------------------------------------------------------
  pres.addSection({ title: "G. CRUD en MongoDB" });
  s = nuevo("CONTENIDO", "G. CRUD en MongoDB");
  s.addText("G. CÓMO SE IMPLEMENTARON LAS OPERACIONES CRUD: UN FLUJO DE NEGOCIO COMPLETO", { placeholder: "etiqueta" });
  s.addText("Un arriendo en el mesón (1 de 2): buscar, validar y recomendar", { placeholder: "title" });
  const lectura = [
    [ico.calendario, "0 · Read", "Fecha de corte: el último arriendo", "= FN_FECHA_CORTE"],
    [ico.buscar, "1 · Read", "Busca a MARY SMITH por apellido (find con proyección)", "= SELECT en CUSTOMER"],
    [ico.usuario, "2 · Read", "¿Puede arrendar? $filter + $lookup + $dateDiff", "= FN_PUEDE_ARRENDAR"],
    [ico.estrella, "3 · Read", "Su categoría favorita según lo que vio: Classics", "= JOIN de 4 tablas"],
    [ico.caja, "4 · Read", "Copias libres en la tienda 1 que no ha visto: ARIZONA BANG", "= INVENTORY sin arriendo abierto"],
  ];
  lectura.forEach(([img, paso, d, eq], i) => {
    const y = 1.7 + i * 1.0;
    s.addShape(pres.shapes.OVAL, { x: 0.6, y: y + 0.08, w: 0.7, h: 0.7, fill: { color: "DCEDEF" }, line: { color: "DCEDEF" } });
    s.addImage({ data: img, x: 0.78, y: y + 0.26, w: 0.34, h: 0.34 });
    texto(s, paso, { x: 1.5, y: y + 0.02, w: 1.3, h: 0.3, fontSize: 12, bold: true, color: C.accent1 });
    texto(s, d, { x: 1.5, y: y + 0.32, w: 5.3, h: 0.35, fontSize: 14 });
    texto(s, eq, { x: 1.5, y: y + 0.63, w: 5.3, h: 0.3, fontSize: 11.5, italic: true, color: C.accent2 });
  });
  s.addImage({ path: path.join(IMG, "PPT_PUEDE_ARRENDAR.png"), x: 7.3, y: 1.7, w: 3.95, h: 3.95 * 804 / 808 });
  tarjeta(s, 7.3, 5.8, 5.4, 0.9, "Mismo resultado que Oracle", "FFF6E5");
  texto(s, "Mismo resultado que Oracle: el cliente 554 queda bloqueado por la copia de ACADEMY DINOSAUR con 171 días de atraso.", { x: 7.5, y: 5.9, w: 5.05, h: 0.75, fontSize: 12.5 });
  s.addNotes("Para el CRUD mostramos un flujo de negocio completo: lo que hace el encargado del mesón cuando llega un cliente. Primero lee: busca a MARY SMITH, valida si puede arrendar con la misma regla de FN_PUEDE_ARRENDAR escrita como agregación, y como contraste el cliente 554 da ATRASO, igual que en Oracle. Después recomienda películas de su categoría favorita con copias libres en la tienda.");

  // 13. G. CRUD: crear, actualizar, borrar ---------------------------------
  s = nuevo("CONTENIDO", "G. CRUD en MongoDB");
  s.addText("G. CÓMO SE IMPLEMENTARON LAS OPERACIONES CRUD: UN FLUJO DE NEGOCIO COMPLETO", { placeholder: "etiqueta" });
  s.addText("Un arriendo en el mesón (2 de 2): crear, actualizar y borrar", { placeholder: "title" });
  const ops = [
    [ico.crear, "Create", "El arriendo entra al cliente con $push y su pago va dentro: en Oracle son 2 INSERT, aquí 1 escritura atómica.",
      ["db.customer.updateOne(", "  { customerId: 1 },", "  { $push: { rentals: {", "      rentalId: 16050,", "      inventoryId: 167,", "      payment: { amount: 2.99 }", "  } } })"]],
    [ico.editar, "Update", "Devuelve 2 días tarde: arrayFilters cambia solo ese arriendo. Multa 2 USD (tope 28,99), pago final 4,99.",
      ["db.customer.updateOne(", "  { customerId: 1 },", "  { $set: {", "    'rentals.$[r].returnDate': dev,", "    'rentals.$[r].payment.amount': 4.99", "  } },", "  { arrayFilters:", "      [{ 'r.rentalId': 16050 }] })"]],
    [ico.borrar, "Delete", "Un cliente con historial no se borra (deletedCount: 0), como con la FK y TRG_BLOQUEA_BORRADO_RENTAL. $pull anula el arriendo de prueba.",
      ["db.customer.deleteOne({", "  customerId: 1,", "  rentals: { $size: 0 } })", "// deletedCount: 0", "db.customer.updateOne(", "  { customerId: 1 },", "  { $pull: { rentals:", "      { rentalId: 16050 } } })"]],
  ];
  ops.forEach(([img, t, d, cod], i) => {
    const x = 0.6 + i * 4.1;
    s.addShape(pres.shapes.OVAL, { x, y: 1.7, w: 0.6, h: 0.6, fill: { color: "E6F2EE" }, line: { color: "E6F2EE" } });
    s.addImage({ data: img, x: x + 0.15, y: 1.85, w: 0.3, h: 0.3 });
    texto(s, t, { x: x + 0.75, y: 1.78, w: 3.0, h: 0.45, fontSize: 20, bold: true, color: C.accent3 });
    texto(s, d, { x, y: 2.45, w: 3.9, h: 1.2, fontSize: 13, color: C.text1 });
    codigo(s, x, 4.0, 3.9, 2.25, "mongo", cod, 10.5);
  });
  texto(s, "Al final, MARY SMITH vuelve a sus 32 arriendos: la base queda como estaba y el flujo se puede repetir. El código completo y su salida real están en el script .txt y en el punto O.5 del informe.", { x: 0.6, y: 6.42, w: 12.1, h: 0.5, fontSize: 12.5, italic: true, color: C.accent5 });
  s.addNotes("Después escribe. Create: el arriendo se agrega con $push y el pago va dentro del arriendo, una sola escritura atómica. Update: en la devolución, arrayFilters cambia solo ese arriendo y aplica la misma regla de multa con tope que en Oracle. Delete: el filtro impide borrar a un cliente con historial, que es la protección que en Oracle dan la FK y el trigger; al final $pull anula el arriendo de prueba y la base queda como estaba.");

  // 14. H. Conclusiones ------------------------------------------------------
  pres.addSection({ title: "H. Conclusiones" });
  s = nuevo("CONTENIDO", "H. Conclusiones");
  s.addText("H. CONCLUSIONES, ARGUMENTACIÓN Y RECOMENDACIONES", { placeholder: "etiqueta" });
  s.addText("Lo que aprendimos, y lo que los datos de Sakila no cuadran", { placeholder: "title" });
  const concl = [
    ["La regla vive donde no se puede saltar", "Los triggers y las FK de Oracle cumplen la regla venga de donde venga la operación."],
    ["Cada base hace lo que mejor hace", "Oracle para el dinero y los bloqueos; MongoDB para leer fichas completas y un catálogo que crece."],
    ["Un modelo de documentos se diseña, no se copia", "El mapeo automático metió el modelo relacional dentro de documentos; lo rehicimos relación por relación."],
    ["Una cifra vale más que una lista de objetos", "Cada objeto responde a un hallazgo medido y verificado: 33 cifras en Oracle, 147 en MongoDB."],
  ];
  concl.forEach(([t, d], i) => {
    const y = 1.7 + i * 1.25;
    texto(s, String(i + 1), { x: 0.6, y: y + 0.05, w: 0.5, h: 0.6, fontSize: 30, bold: true, color: C.accent1 });
    texto(s, t, { x: 1.2, y, w: 5.6, h: 0.4, fontSize: 16, bold: true });
    texto(s, d, { x: 1.2, y: y + 0.42, w: 5.6, h: 0.7, fontSize: 13, color: C.accent5 });
  });
  tarjeta(s, 7.2, 1.7, 5.5, 4.95, "Consistencia de los datos", C.text2);
  s.addImage({ data: ico.mundo, x: 7.5, y: 1.95, w: 0.5, h: 0.5 });
  texto(s, "2 tiendas, 108 países", { x: 8.15, y: 1.98, w: 4.3, h: 0.5, fontSize: 22, bold: true, color: C.background1 });
  texto(s, "Los 599 clientes viven en 108 países y 597 ciudades. Solo 5 viven en Canadá o Australia, donde están las tiendas.", { x: 7.5, y: 2.7, w: 4.95, h: 1.0, fontSize: 14, color: "D5DEE3" });
  texto(s, "Como videoclub de barrio no cuadra: nadie viaja desde Japón a devolver una película en 3 días. Como servicio de arriendo a distancia, sí.", { x: 7.5, y: 3.75, w: 4.95, h: 1.1, fontSize: 14, color: "D5DEE3" });
  texto(s, "Antes de ajustar plazos y multas hay que confirmar cuál es el negocio real: si es a distancia, el plazo debería contar el envío, y eso explicaría parte del 45,8% de atrasos.", { x: 7.5, y: 4.95, w: 4.95, h: 1.5, fontSize: 14, bold: true, color: C.accent4 });
  s.addNotes("Cuatro conclusiones. La regla tiene que vivir donde nadie la pueda saltar. Cada motor se usa donde rinde. Un modelo de documentos se diseña según cómo se leen los datos. Y cada objeto se justifica con una cifra verificada. Además, revisando los datos aparece algo que el modelo no muestra: dos tiendas físicas con clientes en 108 países. Como videoclub local no tiene sentido; como servicio a distancia sí, y eso cambia cómo deberían fijarse los plazos y las multas.");

  // 15. H. Recomendaciones (cierre) ------------------------------------------
  s = nuevo("CIERRE", "H. Conclusiones");
  s.addText("H. RECOMENDACIONES DE MEJORA", { placeholder: "etiqueta" });
  s.addText("Lo que haríamos a continuación", { placeholder: "title" });
  const recs = [
    ["Programar el cierre del mes", "PR_PROCESO_MENSUAL con DBMS_SCHEDULER, y que el job haga el COMMIT."],
    ["Trigger compuesto", "Para registrar arriendos de varias filas sin el error de tabla mutante ORA-04091."],
    ["Auditoría de fila", "Guardar los valores anteriores y nuevos con :OLD y :NEW, no solo quién hizo la orden."],
    ["Validadores $jsonSchema", "Que MongoDB rechace documentos con tipos o campos obligatorios incorrectos."],
    ["Transacciones y sincronización", "El arriendo en una transacción de MongoDB y una carga periódica desde Oracle con sus verificaciones."],
    ["Confirmar el negocio real", "Validar si Sakila es local o a distancia antes de cambiar plazos y multas."],
  ];
  recs.forEach(([t, d], i) => {
    const x = 0.6 + (i % 3) * 4.1, y = 1.75 + Math.floor(i / 3) * 2.15;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 3.9, h: 1.95, rectRadius: 0.08, fill: { color: "222E3A" }, line: { color: "33414D", width: 0.75 }, objectName: t });
    texto(s, t, { x: x + 0.25, y: y + 0.22, w: 3.4, h: 0.45, fontSize: 17, bold: true, color: C.background1 });
    texto(s, d, { x: x + 0.25, y: y + 0.75, w: 3.4, h: 1.1, fontSize: 13, color: "B8C4CB" });
  });
  texto(s, "Gracias. ¿Preguntas?", { x: 0.6, y: 6.3, w: 8, h: 0.6, fontSize: 26, bold: true, color: C.accent4 });
  s.addNotes("Cerramos con seis mejoras concretas: programar el cierre mensual, un trigger compuesto para arriendos masivos, auditoría de fila, validadores de esquema en MongoDB, transacciones y sincronización entre ambas bases, y confirmar con el negocio si Sakila es local o a distancia antes de tocar plazos y multas. Quedamos atentos a sus preguntas.");

  await pres.writeFile({ fileName: SALIDA });
  await applyTheme(SALIDA, THEME);
  console.log("presentación lista:", SALIDA);
}

main().catch((e) => { console.error(e); process.exit(1); });
