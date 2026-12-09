"""Arma el informe del EFT: junta las secciones, numera tablas y figuras, genera
el .docx con pandoc y la plantilla, agrega portada, índice y pie, y calcula los
números de página del índice con una primera conversión a PDF.

Uso: EFT_FUENTES=<salida de fuentes_md.py> python3 construir.py
(EFT_TRABAJO cambia la carpeta de trabajo y EFT_SOFFICE el conversor a PDF)
Salida: entregables/EFT/003D-SAKILA-EFT-G01-INFORME.docx
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import secciones_1 as s1  # noqa: E402
import secciones_2 as s2  # noqa: E402
import secciones_3 as s3  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
SALIDA = RAIZ / "entregables/EFT/003D-SAKILA-EFT-G01-INFORME.docx"
TRABAJO = Path(os.environ.get("EFT_TRABAJO", Path(tempfile.gettempdir()) / "eft_informe"))
REFERENCIA = TRABAJO / "referencia.docx"
# LibreOffice pasa el borrador a PDF para contar las páginas del índice.
# EFT_SOFFICE puede apuntar a un envoltorio en Python si soffice no corre directo.
SOFFICE = [sys.executable, os.environ["EFT_SOFFICE"]] if os.environ.get("EFT_SOFFICE") else ["soffice"]

AUTORES = "Gabriel Sandoval, Simón Inostroza, Catalina Lobos"
CAPTION = re.compile(r"^\*(Figura|Tabla) ([0-9]+|[A-Z]\.[0-9]+|#)\. ")
REFERENCIA_NUM = re.compile(r"\b(Figura|Tabla|figura|tabla)(s?) ([0-9]+|[A-Z]\.[0-9]+)\b")


def juntar():
    trozos = []
    for f in (s1.portada, s1.punto_a, s1.punto_b, s1.punto_c, s1.punto_d, s1.punto_e, s1.punto_f,
              s2.punto_g, s2.punto_h, s2.punto_i, s2.punto_j, s2.punto_k,
              s3.punto_l, s3.punto_m, s3.punto_n, s3.punto_o, s3.punto_p, s3.anexos):
        trozos.extend(f())
    return trozos


def numerar(trozos):
    """Numera las tablas y figuras en orden y corrige las referencias del texto
    que venían de cada informe anterior."""
    cont = {"Figura": 0, "Tabla": 0}
    mapa = {}
    salida = []
    for fuente, texto in trozos:
        lineas = texto.split("\n")
        for i, l in enumerate(lineas):
            m = CAPTION.match(l)
            if m:
                tipo, viejo = m.group(1), m.group(2)
                cont[tipo] += 1
                if viejo != "#":
                    mapa[(fuente, tipo, viejo)] = cont[tipo]
                lineas[i] = f"*{tipo} {cont[tipo]}. " + l[m.end():]
        salida.append((fuente, lineas))
    avisos = []
    final = []
    for fuente, lineas in salida:
        en_codigo = False
        for i, l in enumerate(lineas):
            if l.startswith("```"):
                en_codigo = not en_codigo
            if en_codigo or CAPTION.match(l):
                continue

            def cambiar(m):
                tipo = m.group(1).capitalize()
                clave = (fuente, tipo, m.group(3))
                if clave in mapa:
                    return f"{m.group(1)}{m.group(2)} {mapa[clave]}"
                avisos.append(f"{fuente}: referencia sin destino «{m.group(0)}» en: {l[:90]}")
                return m.group(0)

            lineas[i] = REFERENCIA_NUM.sub(cambiar, l)
        final.append("\n".join(lineas))
    return "\n\n".join(final), avisos, cont


def anchos_pipe(md: str) -> str:
    """En las tablas con barras, pandoc reparte el ancho según los guiones de la
    fila separadora. Los ajustamos al largo del contenido de cada columna."""
    lineas = md.split("\n")
    i = 0
    while i < len(lineas) - 1:
        if lineas[i].startswith("|") and re.fullmatch(r"\|(\s*:?-+:?\s*\|)+", lineas[i + 1].strip()):
            j = i + 2
            while j < len(lineas) and lineas[j].startswith("|"):
                j += 1
            filas = [lineas[i]] + lineas[i + 2:j]
            celdas = [[c.strip().replace("**", "") for c in f.strip().strip("|").split("|")] for f in filas]
            ncol = len(celdas[0])
            largos = [max(len(r[k]) if k < len(r) else 0 for r in celdas) for k in range(ncol)]
            palabra = [max((len(w) for r in celdas if k < len(r) for w in r[k].split()), default=0) for k in range(ncol)]
            # Cada columna recibe al menos lo que necesita su palabra más larga
            pesos = [int(max(min(l, 60), p * 1.8, 8)) for l, p in zip(largos, palabra)]
            lineas[i + 1] = "|" + "|".join("-" * p for p in pesos) + "|"
            i = j
        else:
            i += 1
    return "\n".join(lineas)


def titulos(md: str):
    """Títulos de nivel 1 y 2 para el índice."""
    res, en_codigo = [], False
    for l in md.split("\n"):
        if l.startswith("```"):
            en_codigo = not en_codigo
        if en_codigo:
            continue
        m = re.match(r"^(#{1,2}) (.+)$", l)
        if m:
            res.append((len(m.group(1)), m.group(2).strip()))
    return res


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def run(texto, fuente="Bahnschrift", tam=22, color="1E2A32", negrita=False, cursiva=False):
    b = "<w:b/><w:bCs/>" if negrita else ""
    i = "<w:i/>" if cursiva else ""
    return (f'<w:r><w:rPr><w:rFonts w:ascii="{fuente}" w:hAnsi="{fuente}" w:eastAsia="{fuente}" w:cs="{fuente}"/>'
            f'{b}{i}<w:color w:val="{color}"/><w:sz w:val="{tam}"/><w:szCs w:val="{tam}"/></w:rPr>'
            f'<w:t xml:space="preserve">{esc(texto)}</w:t></w:r>')


def parrafo(contenido, antes=0, despues=0, extra=""):
    # extra (bordes) va antes de spacing: el esquema fija el orden dentro de w:pPr
    return f'<w:p><w:pPr>{extra}<w:spacing w:before="{antes}" w:after="{despues}"/></w:pPr>{contenido}</w:p>'


def portada_xml():
    linea = '<w:pBdr><w:bottom w:val="single" w:sz="18" w:space="10" w:color="1F6F78"/></w:pBdr>'
    celdas = [("Integrantes", ["Gabriel Sandoval", "Simón Inostroza", "Catalina Lobos"]),
              ("Docente", ["Igor Andrés Venegas Morales"]),
              ("Sección y grupo", ["BDY1103-003D", "Grupo G01"]),
              ("Fecha", ["10 de diciembre de 2026"])]
    ancho = 2340
    tabla = ('<w:tbl><w:tblPr><w:tblW w:w="9360" w:type="dxa"/><w:tblBorders><w:top w:val="single" w:sz="4" w:color="C9D3D8"/>'
             '</w:tblBorders><w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid>' + f'<w:gridCol w:w="{ancho}"/>' * 4 + '</w:tblGrid><w:tr>')
    for titulo, lineas in celdas:
        cont = parrafo(run(titulo, tam=17, color="5B6770", negrita=True), antes=160, despues=60)
        cont += "".join(parrafo(run(l, fuente="Constantia", tam=19), despues=20) for l in lineas)
        tabla += f'<w:tc><w:tcPr><w:tcW w:w="{ancho}" w:type="dxa"/></w:tcPr>{cont}</w:tc>'
    tabla += "</w:tr></w:tbl>"
    return (parrafo(run("BDY1103 Taller de Base de Datos", tam=22, color="5B6770"), antes=1800, despues=0)
            + parrafo(run("Sección 003D · Escuela de Informática y Telecomunicaciones", tam=20, color="5B6770"), despues=900)
            + parrafo(run("Sakila: control con PL/SQL", tam=60, negrita=True), despues=0)
            + parrafo(run("y migración a MongoDB", tam=60, negrita=True), despues=240, extra=linea)
            + parrafo(run("Evaluación Final Transversal", tam=32, color="1F6F78"), antes=200, despues=60)
            + parrafo(run("Informe del proyecto semestral: contexto, solución PL/SQL, modelo NoSQL y operaciones CRUD",
                          fuente="Constantia", tam=22, color="5B6770", cursiva=True), despues=3000)
            + tabla)


def indice_xml(entradas, paginas):
    """Índice como campo TOC de Word con los números ya calculados."""
    xml = ('<w:p><w:pPr><w:pStyle w:val="TOCHeading"/><w:pageBreakBefore/></w:pPr>'
           + run("Índice", tam=36, negrita=True) + "</w:p>")
    for k, (nivel, texto) in enumerate(entradas):
        pag = str(paginas.get(k, ""))
        ind = 0 if nivel == 1 else 360
        antes = 120 if nivel == 1 else 0
        inicio = ""
        if k == 0:
            inicio = ('<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r>'
                      '<w:r><w:fldChar w:fldCharType="separate"/></w:r>')
        fin = '<w:r><w:fldChar w:fldCharType="end"/></w:r>' if k == len(entradas) - 1 else ""
        estilo = dict(fuente="Bahnschrift", tam=20, negrita=True) if nivel == 1 else dict(fuente="Constantia", tam=19)
        xml += (f'<w:p><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9350"/></w:tabs>'
                f'<w:spacing w:before="{antes}" w:after="30"/><w:ind w:left="{ind}"/></w:pPr>{inicio}'
                + run(texto, **estilo) + '<w:r><w:tab/></w:r>' + run(pag, **estilo) + fin + "</w:p>")
    return xml


def anchos_tabla(m):
    """Reparte el ancho de cada tabla según su contenido: cada columna recibe al
    menos lo que ocupa su palabra más larga y el resto se reparte según el largo
    del texto. Así ninguna palabra queda cortada letra por letra."""
    tabla = m.group(0)
    if "<w:tblLayout w:type=\"fixed\"/>" in tabla or "gridSpan" in tabla or tabla.count("<w:tbl>") > 1:
        return tabla
    filas = re.findall(r"<w:tr[ >].*?</w:tr>", tabla, flags=re.S)
    celdas = [[" ".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", c)) for c in re.findall(r"<w:tc>.*?</w:tc>", f, flags=re.S)]
              for f in filas]
    ncol = len(re.findall(r"<w:gridCol ", tabla))
    if not celdas or ncol == 0 or any(len(f) != ncol for f in celdas):
        return tabla
    total, por_caracter = 9360, 120
    minimo = [max((len(w) for f in celdas for w in f[k].split()), default=3) + 2 for k in range(ncol)]
    deseado = [max(min(max(len(f[k]) for f in celdas), 60), minimo[k]) for k in range(ncol)]
    base = [x * por_caracter for x in minimo]
    if sum(base) > total:
        anchos = [int(b * total / sum(base)) for b in base]
    else:
        extra = [(d - mi) * por_caracter for d, mi in zip(deseado, minimo)]
        libre = total - sum(base)
        reparto = [int(libre * e / sum(extra)) if sum(extra) else int(libre / ncol) for e in extra]
        anchos = [b + r for b, r in zip(base, reparto)]
    anchos[-1] += total - sum(anchos)
    tabla = re.sub(r"<w:tblW [^>]*/>", f'<w:tblW w:w="{total}" w:type="dxa"/>', tabla, count=1)
    tabla = re.sub(r"<w:tblGrid>.*?</w:tblGrid>",
                   "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{a}"/>' for a in anchos) + "</w:tblGrid>", tabla, flags=re.S)

    def fila(fm):
        k = iter(anchos)

        def celda(cm):
            c = cm.group(0)
            a = next(k)
            if "<w:tcW" in c:
                return re.sub(r"<w:tcW [^>]*/>", f'<w:tcW w:w="{a}" w:type="dxa"/>', c, count=1)
            if re.search(r"<w:tcPr\s*/>", c):
                return re.sub(r"<w:tcPr\s*/>", f'<w:tcPr><w:tcW w:w="{a}" w:type="dxa"/></w:tcPr>', c, count=1)
            if "<w:cnfStyle" in c:
                return re.sub(r"(<w:cnfStyle[^>]*/>)", rf'\1<w:tcW w:w="{a}" w:type="dxa"/>', c, count=1)
            if "<w:tcPr>" in c:
                return c.replace("<w:tcPr>", f'<w:tcPr><w:tcW w:w="{a}" w:type="dxa"/>', 1)
            return c.replace("<w:tc>", f'<w:tc><w:tcPr><w:tcW w:w="{a}" w:type="dxa"/></w:tcPr>', 1)

        return re.sub(r"<w:tc>.*?</w:tc>", celda, fm.group(0), flags=re.S)

    tabla = re.sub(r"<w:tr[ >].*?</w:tr>", fila, tabla, flags=re.S)
    if "<w:tblLayout" not in tabla:
        # El orden de los hijos de tblPr lo fija el esquema: tblLayout va antes de tblCellMar y tblLook
        pr = re.search(r"<w:tblPr>.*?</w:tblPr>", tabla, flags=re.S).group(0)
        for ancla in ("<w:tblCellMar", "<w:tblLook", "</w:tblPr>"):
            if ancla in pr:
                nuevo = pr.replace(ancla, '<w:tblLayout w:type="fixed"/>' + ancla, 1)
                break
        tabla = tabla.replace(pr, nuevo, 1)
    return tabla


ORDEN_AJUSTES = """writeProtection view zoom removePersonalInformation removeDateAndTime doNotDisplayPageBoundaries
displayBackgroundShape printPostScriptOverText printFractionalCharacterWidth printFormsData embedTrueTypeFonts
embedSystemFonts saveSubsetFonts saveFormsData mirrorMargins alignBordersAndEdges bordersDoNotSurroundHeader
bordersDoNotSurroundFooter gutterAtTop hideSpellingErrors hideGrammaticalErrors activeWritingStyle proofState
formsDesign attachedTemplate linkStyles stylePaneFormatFilter stylePaneSortMethod documentType mailMerge
revisionView trackRevisions doNotTrackMoves doNotTrackFormatting documentProtection autoFormatOverride
styleLockTheme styleLockQFSet defaultTabStop autoHyphenation consecutiveHyphenLimit hyphenationZone
doNotHyphenateCaps showEnvelope summaryLength clickAndTypeStyle defaultTableStyle evenAndOddHeaders
bookFoldRevPrinting bookFoldPrinting bookFoldPrintingSheets drawingGridHorizontalSpacing drawingGridVerticalSpacing
displayHorizontalDrawingGridEvery displayVerticalDrawingGridEvery doNotUseMarginsForDrawingGridOrigin
drawingGridHorizontalOrigin drawingGridVerticalOrigin doNotShadeFormData noPunctuationKerning
characterSpacingControl printTwoOnOne strictFirstAndLastChars noLineBreaksAfter noLineBreaksBefore
savePreviewPicture doNotValidateAgainstSchema saveInvalidXml ignoreMixedContent alwaysShowPlaceholderText
doNotDemarcateInvalidXml saveXmlDataOnly useXSLTWhenSaving saveThroughXslt showXMLTags alwaysMergeEmptyNamespace
updateFields hdrShapeDefaults footnotePr endnotePr compat docVars rsids mathPr attachedSchema themeFontLang
clrSchemeMapping doNotIncludeSubdocsInStats doNotAutoCompressPictures forceUpgrade captions readModeInkLockDown
smartTagType schemaLibrary shapeDefaults doNotEmbedSmartTags decimalSymbol listSeparator""".split()


def ordenar_ajustes(ruta: Path):
    """Agrega updateFields (Word actualiza el índice al abrir) y deja los hijos de
    w:settings en el orden que fija el esquema."""
    from lxml import etree
    W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    arbol = etree.parse(str(ruta))
    raiz = arbol.getroot()
    if raiz.find(f"{{{W}}}updateFields") is None:
        uf = etree.SubElement(raiz, f"{{{W}}}updateFields")
        uf.set(f"{{{W}}}val", "true")
    hijos = list(raiz)
    pos = {n: i for i, n in enumerate(ORDEN_AJUSTES)}
    hijos.sort(key=lambda e: pos.get(etree.QName(e).localname, len(pos)))
    for e in hijos:
        raiz.remove(e)
    for e in hijos:
        raiz.append(e)
    arbol.write(str(ruta), xml_declaration=True, encoding="UTF-8", standalone=True)


def postprocesar(docx: Path, entradas, paginas):
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(docx) as z:
        z.extractall(tmp)
    doc = (tmp / "word/document.xml").read_text(encoding="utf-8")

    def reemplazar_parrafo(marca, xml):
        nonlocal doc
        m = re.search(r"<w:p>(?:(?!<w:p>).)*?" + re.escape(marca) + r".*?</w:p>", doc, flags=re.S)
        assert m, marca
        doc = doc[:m.start()] + xml + doc[m.end():]

    reemplazar_parrafo("[[PORTADA]]", portada_xml())
    reemplazar_parrafo("[[INDICE]]", indice_xml(entradas, paginas))

    # Imágenes centradas y pegadas a su pie; pies de figura y tabla con su estilo
    def ajustar_p(m):
        p = m.group(0)
        texto = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))
        if "<w:drawing>" in p and not texto.strip():
            estilo = re.search(r'<w:pStyle [^>]*/>', p)
            ppr = "<w:pPr>" + (estilo.group(0) if estilo else "") + '<w:keepNext/><w:jc w:val="center"/></w:pPr>'
            if re.search(r"<w:pPr>.*?</w:pPr>", p, flags=re.S):
                p = re.sub(r"<w:pPr>.*?</w:pPr>", ppr, p, count=1, flags=re.S)
            else:
                p = p.replace("<w:p>", "<w:p>" + ppr, 1)
        elif re.match(r"Figura \d+\. ", texto):
            p = re.sub(r'<w:pStyle w:val="[^"]+"/>', '<w:pStyle w:val="ImageCaption"/>', p, count=1)
        elif re.match(r"Tabla \d+\. ", texto):
            p = re.sub(r'<w:pStyle w:val="[^"]+"/>', '<w:pStyle w:val="TableCaption"/>', p, count=1)
        return p

    doc = re.sub(r"<w:p>(?:(?!<w:p>).)*?</w:p>", ajustar_p, doc, flags=re.S)
    doc = re.sub(r"<w:tbl>.*?</w:tbl>", anchos_tabla, doc, flags=re.S)

    # Pandoc escribe w:jc después de w:tblLook; el esquema lo pide justo después de w:tblW
    def ordenar_tblpr(m):
        pr = m.group(0)
        jc = re.search(r"<w:jc [^>]*/>", pr)
        if not jc:
            return pr
        pr = pr.replace(jc.group(0), "", 1)
        return re.sub(r"(<w:tblW [^>]*/>)", lambda t: t.group(1) + jc.group(0), pr, count=1)

    doc = re.sub(r"<w:tblPr>.*?</w:tblPr>", ordenar_tblpr, doc, flags=re.S)

    # Texto alternativo de cada imagen: el pie de figura que la sigue. Pandoc deja
    # ahí la ruta del archivo, que no debe quedar en el documento.
    parrafos = re.findall(r"<w:p>(?:(?!<w:p>).)*?</w:p>|<w:p [^>]*>(?:(?!<w:p[ >]).)*?</w:p>", doc, flags=re.S)
    for k, p in enumerate(parrafos):
        if "<w:drawing>" not in p:
            continue
        pie = ""
        if k + 1 < len(parrafos):
            siguiente = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", parrafos[k + 1]))
            if re.match(r"Figura \d+\. ", siguiente):
                pie = re.sub(r"^Figura \d+\. ", "", siguiente).strip()
        nuevo = re.sub(r'descr="[^"]*"', f'descr="{esc(pie)}"', p)
        nuevo = re.sub(r'(<pic:cNvPr [^>]*name=")[^"]*(")', r"\g<1>Figura\g<2>", nuevo)
        doc = doc.replace(p, nuevo, 1)
    assert "/tmp/" not in doc and "/home/" not in doc, "quedó una ruta interna en el documento"

    sect = ('<w:sectPr><w:headerReference w:type="default" r:id="rId9"/><w:footerReference w:type="default" r:id="rId10"/>'
            '<w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" '
            'w:header="708" w:footer="708" w:gutter="0"/><w:pgNumType w:start="1"/><w:cols w:space="720"/><w:titlePg/></w:sectPr>')
    rels = (tmp / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
    id_cab = re.search(r'Id="(rId\d+)" Target="header1.xml"', rels).group(1)
    id_pie = re.search(r'Id="(rId\d+)" Target="footer1.xml"', rels).group(1)
    sect = sect.replace('r:id="rId9"', f'r:id="{id_cab}"').replace('r:id="rId10"', f'r:id="{id_pie}"')
    doc = re.sub(r"<w:sectPr\s*/>|<w:sectPr.*?</w:sectPr>", "", doc, flags=re.S)
    doc = doc.replace("</w:body>", sect + "</w:body>")
    from orden_ooxml import ordenar_bytes
    (tmp / "word/document.xml").write_bytes(ordenar_bytes(doc.encode("utf-8")))

    ordenar_ajustes(tmp / "word/settings.xml")

    # Los nsid de las listas deben tener 8 dígitos hexadecimales
    numeracion = tmp / "word/numbering.xml"
    if numeracion.exists():
        num = numeracion.read_text(encoding="utf-8")
        num = re.sub(r'(<w:nsid w:val=")([0-9A-Fa-f]{1,7})(")', lambda m: m.group(1) + m.group(2).zfill(8) + m.group(3), num)
        numeracion.write_text(num, encoding="utf-8")

    # Propiedades del documento: título y autores del grupo, sin rastros de herramientas
    nucleo = (tmp / "docProps/core.xml").read_text(encoding="utf-8")
    nucleo = re.sub(r"<dc:title>.*?</dc:title>|<dc:title/>", "<dc:title>Sakila: control con PL/SQL y migración a MongoDB</dc:title>", nucleo)
    nucleo = re.sub(r"<dc:creator>.*?</dc:creator>|<dc:creator/>", f"<dc:creator>{AUTORES}</dc:creator>", nucleo)
    if "lastModifiedBy" not in nucleo:
        nucleo = nucleo.replace("</cp:coreProperties>", f"<cp:lastModifiedBy>{AUTORES}</cp:lastModifiedBy></cp:coreProperties>")
    nucleo = re.sub(r"<cp:keywords>.*?</cp:keywords>|<cp:keywords/>", "", nucleo)
    (tmp / "docProps/core.xml").write_text(nucleo, encoding="utf-8")
    app = (tmp / "docProps/app.xml").read_text(encoding="utf-8")
    app = re.sub(r"<TotalTime>\d+</TotalTime>", "<TotalTime>0</TotalTime>", app)
    (tmp / "docProps/app.xml").write_text(app, encoding="utf-8")

    # Pandoc declara cada imagen con un Override; agregamos también el Default por extensión
    tipos = (tmp / "[Content_Types].xml").read_text(encoding="utf-8")
    for ext, mime in (("png", "image/png"), ("jpg", "image/jpeg"), ("jpeg", "image/jpeg")):
        if f'Extension="{ext}"' not in tipos:
            tipos = tipos.replace("<Default ", f'<Default Extension="{ext}" ContentType="{mime}"/><Default ', 1)
    (tmp / "[Content_Types].xml").write_text(tipos, encoding="utf-8")

    docx.unlink()
    with zipfile.ZipFile(docx, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(tmp.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(tmp).as_posix())
    shutil.rmtree(tmp)


def paginas_desde_pdf(pdf: Path, entradas):
    """Página de cada título, buscándolos en orden en el texto del PDF."""
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout).group(1))
    textos = []
    for p in range(1, n + 1):
        t = subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), str(pdf), "-"], capture_output=True, text=True).stdout
        textos.append(re.sub(r"\s+", " ", t))
    norm = lambda s: re.sub(r"\s+", " ", s).strip()
    paginas, desde = {}, 2
    # El índice ocupa las primeras páginas: empezamos a buscar después de él
    for p in range(1, n + 1):
        if "A. Contexto del negocio" in textos[p - 1] and "Índice" not in textos[p - 1]:
            desde = p
            break
    for k, (nivel, texto) in enumerate(entradas):
        clave = norm(texto)[:40]
        for p in range(desde, n + 1):
            if clave in textos[p - 1]:
                paginas[k] = p
                desde = p
                break
    return paginas, n


def generar(md_texto: str, entradas, paginas, destino: Path):
    md = TRABAJO / "informe.md"
    md.write_text(md_texto, encoding="utf-8")
    subprocess.run(["pandoc", str(md), "-f", "markdown-implicit_figures", "-o", str(destino),
                    f"--reference-doc={REFERENCIA}", "--no-highlight"], check=True)
    postprocesar(destino, entradas, paginas)


def main():
    TRABAJO.mkdir(parents=True, exist_ok=True)
    md_texto, avisos, cont = numerar(juntar())
    md_texto = anchos_pipe(md_texto)
    for a in avisos:
        print("AVISO", a)
    entradas = [(n, t) for n, t in titulos(md_texto)]
    print(f"{cont['Figura']} figuras, {cont['Tabla']} tablas, {len(entradas)} entradas de índice")

    borrador = TRABAJO / "borrador.docx"
    generar(md_texto, entradas, {k: 0 for k in range(len(entradas))}, borrador)
    subprocess.run(SOFFICE + ["--headless", "--convert-to", "pdf", "--outdir", str(TRABAJO), str(borrador)],
                   check=True, capture_output=True)
    paginas, total = paginas_desde_pdf(TRABAJO / "borrador.pdf", entradas)
    faltan = [entradas[k][1] for k in range(len(entradas)) if k not in paginas]
    print(f"{total} páginas; títulos sin página: {faltan}")

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    generar(md_texto, entradas, paginas, SALIDA)
    print("informe listo:", SALIDA)


if __name__ == "__main__":
    main()
