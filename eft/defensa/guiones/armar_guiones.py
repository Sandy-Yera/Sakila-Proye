"""Arma un PDF de guion por integrante, con la miniatura de cada diapositiva.

Uso: python3 armar_guiones.py <presentación en PDF> <carpeta de salida>
La presentación en PDF se obtiene convirtiendo el .pptx (por ejemplo con LibreOffice).
"""
import base64
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from pypdf import PdfReader, PdfWriter

sys.path.insert(0, str(Path(__file__).parent))
from guiones import DIAPOSITIVAS, ORDEN, PERSONAS, RELEVO, TITULOS  # noqa: E402

PALABRAS_POR_MINUTO = 140

CSS = """
@page { size: A4; margin: 16mm 17mm 18mm 17mm; }
* { box-sizing: border-box; }
body { font-family: 'Inter', sans-serif; color: #1D2733; font-size: 12.4pt; line-height: 1.62; margin: 0; }
h1 { font-family: 'Inter Display', 'Inter', sans-serif; font-weight: 600; font-size: 27pt; line-height: 1.1; margin: 0 0 2mm; }
.sup { color: #6B7684; font-size: 10.5pt; margin: 0 0 1mm; }
.resumen { display: flex; gap: 8mm; margin: 5mm 0 4mm; align-items: flex-start; }
.resumen .dato { font-size: 10.5pt; color: #6B7684; }
.resumen .dato b { display: block; color: #1D2733; font-size: 15pt; font-weight: 600; }
table.orden { border-collapse: collapse; font-size: 10.5pt; margin: 2mm 0 4mm; }
table.orden td { padding: 1.2mm 4mm 1.2mm 0; color: #6B7684; }
table.orden tr.tu td { color: #1D2733; font-weight: 600; }
.leyenda { font-size: 10.5pt; color: #6B7684; margin: 0 0 6mm; line-height: 2; }
.leyenda span { margin-right: 5mm; }
.kw { color: #1D5C8E; background: #E2EDF7; font-weight: 600; padding: 0 0.5mm; border-radius: 1mm; }
.num { color: #A8431B; background: #FBE6DA; font-weight: 600; padding: 0 0.5mm; border-radius: 1mm; }
.acot { color: #6B7684; font-style: italic; font-size: 11pt; }
.entrada { border-left: 0; background: #EEF0F2; padding: 3mm 4mm; margin: 6mm 0 4mm; font-size: 11pt; color: #3A4552; border-radius: 1.5mm; }
.entrada b { color: #1D2733; }
.diapo { margin: 7mm 0 0; }
.cab { display: flex; gap: 5mm; align-items: center; break-inside: avoid; break-after: avoid; margin-bottom: 3mm;
       padding-bottom: 3mm; border-bottom: 1px solid #D3D8DE; }
.cab img { width: 62mm; border: 1px solid #D3D8DE; border-radius: 1mm; display: block; }
.cab .n { font-family: 'Inter Display', 'Inter', sans-serif; font-weight: 600; font-size: 13pt; color: #1D2733; }
.cab .n .letra { display: inline-block; background: #1D2733; color: #fff; font-size: 10pt; padding: 0.4mm 2mm; border-radius: 1mm; margin-left: 2mm; vertical-align: 1px; }
.cab .t { font-size: 11pt; color: #3A4552; margin-top: 1mm; line-height: 1.35; }
.cab .min { font-size: 9.5pt; color: #6B7684; margin-top: 1.5mm; }
p { margin: 0 0 3mm; orphans: 3; widows: 3; }
.salida { background: #1D2733; color: #fff; padding: 3mm 4mm; border-radius: 1.5mm; margin: 4mm 0 2mm; font-size: 11.5pt; break-inside: avoid; }
.salida .et { color: #9AA3AE; font-size: 9.5pt; display: block; margin-bottom: 1mm; }
.salida .kw, .salida .num { background: transparent; }
.salida .kw { color: #9CC8EE; } .salida .num { color: #F2A27E; }
.tramo { break-before: page; }
.final { break-inside: avoid; }
"""


def marcar(texto: str) -> str:
    t = html.escape(texto, quote=False)
    t = re.sub(r"\[\[(.+?)\]\]", r'<span class="kw">\1</span>', t)
    t = re.sub(r"\{\{(.+?)\}\}", lambda m: '<span class="num">' + m.group(1).replace(" ", "&nbsp;") + "</span>", t)
    t = re.sub(r"\(\((.+?)\)\)", r'<span class="acot">(\1)</span>', t)
    return t


def palabras(textos) -> int:
    limpio = " ".join(re.sub(r"\(\(.+?\)\)", "", t) for t in textos)
    return len(re.sub(r"\[\[|\]\]|\{\{|\}\}", "", limpio).split())


def minutos(n_palabras: int) -> str:
    seg = round(n_palabras / PALABRAS_POR_MINUTO * 60 / 10) * 10
    if seg < 60:
        return f"{seg} s"
    return f"{seg // 60} min" + (f" {seg % 60} s" if seg % 60 else "")


def miniaturas(pdf: Path, carpeta: Path) -> dict:
    imgs = {}
    for n in TITULOS:
        base = carpeta / f"d{n:02d}"
        subprocess.run(["pdftoppm", "-png", "-r", "80", "-f", str(n), "-l", str(n), "-singlefile", str(pdf), str(base)], check=True)
        imgs[n] = "data:image/png;base64," + base64.b64encode(base.with_suffix(".png").read_bytes()).decode()
    return imgs


def quien(n: int) -> str:
    for nombre, datos in PERSONAS.items():
        if any(n in tramo for tramo in datos["tramos"]):
            return nombre
    return ""


def html_persona(clave: str, imgs: dict) -> str:
    p = PERSONAS[clave]
    todas = [n for tramo in p["tramos"] for n in tramo]
    total = sum(palabras(DIAPOSITIVAS[n]) + (palabras([RELEVO[n]]) if n in RELEVO else 0) for n in todas)
    partes = " y ".join(f"{t[0]} a {t[-1]}" if len(t) > 1 else str(t[0]) for t in p["tramos"])
    filas = "".join(f'<tr class="{"tu" if q == clave else ""}"><td>{d}</td><td>{q}</td></tr>' for q, d in ORDEN)
    out = [f"<html><head><meta charset='utf-8'><title>Guion de {p['nombre']}</title><style>{CSS}</style></head><body>",
           "<p class='sup'>Guion de la defensa. EFT de BDY1103 Taller de Base de Datos, caso Sakila</p>",
           f"<h1>{p['nombre']}</h1>",
           f"<div class='resumen'><div class='dato'><b>Diapositivas {partes}</b>lo que presentas</div>"
           f"<div class='dato'><b>{minutos(total)}</b>a ritmo de conversación</div></div>",
           f"<table class='orden'>{filas}</table>",
           "<div class='leyenda'><span class='kw'>palabra clave</span> <span class='num'>cifra</span> "
           "<span class='acot'>(lo que haces o señalas)</span></div>"]
    for i, tramo in enumerate(p["tramos"]):
        if i > 0:
            out.append("<div class='tramo'></div>")
        previa = tramo[0] - 1
        if previa in RELEVO:
            out.append(f"<div class='entrada'><b>Entras después de {quien(previa)}.</b> Su última frase es: "
                       f"«{html.escape(RELEVO[previa])}»</div>")
        for n in tramo:
            letra, titulo = TITULOS[n]
            n_pal = palabras(DIAPOSITIVAS[n]) + (palabras([RELEVO[n]]) if n in RELEVO else 0)
            etiqueta = f"<span class='letra'>Punto {letra}</span>" if letra else "<span class='letra'>Portada</span>"
            out.append(f"<section class='diapo'><div class='cab'><img src='{imgs[n]}' alt='Diapositiva {n}'>"
                       f"<div><div class='n'>Diapositiva {n}{etiqueta}</div><div class='t'>{html.escape(titulo)}</div>"
                       f"<div class='min'>Cerca de {minutos(n_pal)}</div></div></div>")
            parrafos = [f"<p>{marcar(t)}</p>" for t in DIAPOSITIVAS[n]]
            if n in RELEVO:
                # el último párrafo y la frase de relevo van juntos en la misma página
                caja = f"<div class='salida'><span class='et'>Para pasar la palabra</span>{marcar(RELEVO[n])}</div>"
                parrafos[-1] = f"<div class='final'>{parrafos[-1]}{caja}</div>"
            out += parrafos
            out.append("</section>")
    out.append("</body></html>")
    return "\n".join(out)


IMPRIMIR = r"""
const { chromium } = require('playwright');
(async () => {
  const trabajos = JSON.parse(process.argv[1]);
  const b = await chromium.launch();
  const page = await b.newPage();
  for (const [entrada, salida, pie] of trabajos) {
    await page.goto('file://' + entrada, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.pdf({ path: salida, format: 'A4', printBackground: true, preferCSSPageSize: true,
      displayHeaderFooter: true, headerTemplate: '<span></span>',
      footerTemplate: `<div style="font-family:Inter,sans-serif;font-size:8pt;color:#6B7684;width:100%;padding:0 17mm;display:flex;justify-content:space-between"><span>${pie}</span><span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span></div>` });
  }
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


def limpiar(pdf: Path, titulo: str, autor: str):
    r = PdfReader(str(pdf))
    w = PdfWriter(clone_from=r)
    if "/Metadata" in w._root_object:
        del w._root_object["/Metadata"]
    w.add_metadata({"/Title": titulo, "/Author": autor, "/Subject": "Guion de la defensa del EFT"})
    info = w._info.get_object()
    for k in ("/Producer", "/Creator"):
        if k in info:
            del info[k]
    with open(pdf, "wb") as f:
        w.write(f)


def main():
    pdf_deck, salida = Path(sys.argv[1]), Path(sys.argv[2])
    salida.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        imgs = miniaturas(pdf_deck, tmp)
        trabajos = []
        for clave, p in PERSONAS.items():
            h = tmp / f"{clave}.html"
            h.write_text(html_persona(clave, imgs), encoding="utf-8")
            trabajos.append([str(h), str(salida / p["archivo"]), f"Guion de {p['nombre']}"])
        subprocess.run(["node", "-e", IMPRIMIR, json.dumps(trabajos)], check=True)
    for clave, p in PERSONAS.items():
        limpiar(salida / p["archivo"], f"Guion de {p['nombre']}", p["nombre"])
        print("listo:", salida / p["archivo"])


if __name__ == "__main__":
    main()
