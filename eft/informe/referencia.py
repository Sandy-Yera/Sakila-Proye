"""Arma referencia.docx, la plantilla de estilos que pandoc usa para el informe.
Parte de la plantilla por defecto de pandoc y copia el aspecto de los informes
de la EP2 y la EP3: Constantia en el texto, Bahnschrift en los títulos, el
color de acento 1F6F78, el encabezado del curso y el pie «Página X de Y».

Uso: python3 referencia.py <EP2.docx> <salida/referencia.docx>
"""
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

TEXTO = "1E2A32"
ACENTO = "1F6F78"
GRIS = "5B6770"
CODIGO_FONDO = "EEF2F5"


def fuente(nombre):
    return f'<w:rFonts w:ascii="{nombre}" w:hAnsi="{nombre}" w:eastAsia="{nombre}" w:cs="{nombre}"/>'


def estilo_parrafo(sid, nombre, ppr="", rpr="", basado="Normal", siguiente=None, extra=""):
    sig = f'<w:next w:val="{siguiente}"/>' if siguiente else ""
    return (f'<w:style w:type="paragraph" w:customStyle="1" w:styleId="{sid}"><w:name w:val="{nombre}"/>'
            f'<w:basedOn w:val="{basado}"/>{sig}{extra}<w:qFormat/><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>')


ESTILOS = [
    estilo_parrafo("Normal", "Normal", '<w:spacing w:after="120" w:line="264" w:lineRule="auto"/>',
                   fuente("Constantia") + f'<w:color w:val="{TEXTO}"/><w:sz w:val="21"/><w:szCs w:val="21"/><w:lang w:val="es-CL"/>',
                   basado=None),
    estilo_parrafo("BodyText", "Body Text", '<w:spacing w:before="0" w:after="140"/><w:jc w:val="both"/>'),
    estilo_parrafo("FirstParagraph", "First Paragraph", "", "", basado="BodyText", siguiente="BodyText"),
    estilo_parrafo("Compact", "Compact", '<w:spacing w:before="20" w:after="20"/>', "", basado="BodyText"),
    estilo_parrafo("Heading1", "heading 1",
                   f'<w:keepNext/><w:keepLines/><w:pageBreakBefore/>'
                   f'<w:pBdr><w:bottom w:val="single" w:sz="12" w:space="6" w:color="{ACENTO}"/></w:pBdr>'
                   f'<w:spacing w:before="0" w:after="240"/><w:outlineLvl w:val="0"/>',
                   fuente("Bahnschrift") + f'<w:b/><w:bCs/><w:color w:val="{TEXTO}"/><w:sz w:val="36"/><w:szCs w:val="36"/>',
                   siguiente="BodyText"),
    estilo_parrafo("Heading2", "heading 2",
                   '<w:keepNext/><w:keepLines/><w:spacing w:before="320" w:after="120"/><w:outlineLvl w:val="1"/>',
                   fuente("Bahnschrift") + f'<w:b/><w:bCs/><w:color w:val="{TEXTO}"/><w:sz w:val="27"/><w:szCs w:val="27"/>',
                   siguiente="BodyText"),
    estilo_parrafo("Heading3", "heading 3",
                   '<w:keepNext/><w:keepLines/><w:spacing w:before="240" w:after="80"/><w:outlineLvl w:val="2"/>',
                   fuente("Bahnschrift") + f'<w:b/><w:bCs/><w:color w:val="{ACENTO}"/><w:sz w:val="23"/><w:szCs w:val="23"/>',
                   siguiente="BodyText"),
    estilo_parrafo("Heading4", "heading 4",
                   '<w:keepNext/><w:spacing w:before="160" w:after="60"/><w:outlineLvl w:val="3"/>',
                   fuente("Bahnschrift") + f'<w:b/><w:bCs/><w:color w:val="{GRIS}"/><w:sz w:val="21"/><w:szCs w:val="21"/>',
                   siguiente="BodyText"),
    estilo_parrafo("SourceCode", "Source Code",
                   f'<w:shd w:val="clear" w:color="auto" w:fill="{CODIGO_FONDO}"/><w:wordWrap w:val="1"/>'
                   '<w:spacing w:before="60" w:after="160" w:line="228" w:lineRule="auto"/><w:ind w:left="113" w:right="113"/>',
                   fuente("Consolas") + '<w:sz w:val="16"/><w:szCs w:val="16"/>', siguiente="BodyText"),
    estilo_parrafo("ImageCaption", "Image Caption", '<w:spacing w:before="40" w:after="220"/><w:jc w:val="center"/>',
                   f'<w:i/><w:color w:val="{GRIS}"/><w:sz w:val="18"/><w:szCs w:val="18"/>', basado="BodyText"),
    estilo_parrafo("TableCaption", "Table Caption", '<w:keepNext/><w:spacing w:before="160" w:after="80"/>',
                   f'<w:i/><w:color w:val="{GRIS}"/><w:sz w:val="18"/><w:szCs w:val="18"/>', basado="BodyText"),
    estilo_parrafo("CaptionedFigure", "Captioned Figure", '<w:keepNext/><w:jc w:val="center"/>', "", basado="BodyText"),
    estilo_parrafo("Figure", "Figure", '<w:keepNext/><w:jc w:val="center"/>', "", basado="BodyText"),
    estilo_parrafo("Title", "Title", '<w:spacing w:after="120"/>',
                   fuente("Bahnschrift") + f'<w:b/><w:color w:val="{TEXTO}"/><w:sz w:val="56"/><w:szCs w:val="56"/>'),
    estilo_parrafo("Subtitle", "Subtitle", '<w:spacing w:after="80"/>',
                   fuente("Bahnschrift") + f'<w:color w:val="{ACENTO}"/><w:sz w:val="30"/><w:szCs w:val="30"/>'),
    estilo_parrafo("TOCHeading", "TOC Heading", '<w:spacing w:after="240"/><w:outlineLvl w:val="9"/>',
                   fuente("Bahnschrift") + f'<w:b/><w:color w:val="{TEXTO}"/><w:sz w:val="36"/><w:szCs w:val="36"/>',
                   basado="Heading1"),
    estilo_parrafo("BlockText", "Block Text",
                   f'<w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="{ACENTO}"/></w:pBdr>'
                   f'<w:shd w:val="clear" w:color="auto" w:fill="F1F7F7"/><w:spacing w:before="100" w:after="160"/><w:ind w:left="200" w:right="200"/>',
                   "", basado="BodyText"),
    ('<w:style w:type="character" w:customStyle="1" w:styleId="VerbatimChar"><w:name w:val="Verbatim Char"/>'
     f'<w:rPr>{fuente("Consolas")}<w:color w:val="263B44"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr></w:style>'),
    ('<w:style w:type="character" w:customStyle="1" w:styleId="Hyperlink"><w:name w:val="Hyperlink"/>'
     f'<w:rPr><w:color w:val="{ACENTO}"/><w:u w:val="single"/></w:rPr></w:style>'),
    ('<w:style w:type="table" w:default="1" w:styleId="Table"><w:name w:val="Table"/><w:basedOn w:val="TableNormal"/>'
     '<w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/></w:pPr>'
     '<w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr>'
     '<w:tblPr><w:tblInd w:w="0" w:type="dxa"/>'
     f'<w:tblBorders><w:top w:val="single" w:sz="6" w:color="{ACENTO}"/><w:bottom w:val="single" w:sz="6" w:color="{ACENTO}"/>'
     '<w:insideH w:val="single" w:sz="4" w:color="D5DDE2"/></w:tblBorders>'
     '<w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="90" w:type="dxa"/><w:bottom w:w="40" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar></w:tblPr>'
     '<w:tblStylePr w:type="firstRow"><w:pPr><w:keepNext/></w:pPr><w:rPr><w:b/></w:rPr>'
     '<w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="DCEBEC"/></w:tcPr></w:tblStylePr></w:style>'),
]


def main():
    ep2, salida = Path(sys.argv[1]), Path(sys.argv[2])
    tmp = Path(tempfile.mkdtemp())
    base = tmp / "base.docx"
    subprocess.run(["pandoc", "-o", str(base), "--print-default-data-file", "reference.docx"], check=True)
    carpeta = tmp / "ref"
    with zipfile.ZipFile(base) as z:
        z.extractall(carpeta)

    # Estilos: reemplazamos los que definimos y dejamos el resto de pandoc
    estilos = (carpeta / "word/styles.xml").read_text(encoding="utf-8")
    for e in ESTILOS:
        sid = re.search(r'w:styleId="([^"]+)"', e).group(1)
        estilos = re.sub(rf'<w:style [^>]*w:styleId="{sid}"[^>]*>.*?</w:style>', "", estilos, flags=re.S)
    estilos = estilos.replace("</w:styles>", "".join(ESTILOS) + "</w:styles>")
    estilos = re.sub(r"<w:docDefaults>.*?</w:docDefaults>",
                     "<w:docDefaults><w:rPrDefault><w:rPr>" + fuente("Constantia") +
                     f'<w:color w:val="{TEXTO}"/><w:sz w:val="21"/><w:szCs w:val="21"/><w:lang w:val="es-CL" w:eastAsia="en-US" w:bidi="ar-SA"/>'
                     "</w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after=\"120\"/></w:pPr></w:pPrDefault></w:docDefaults>",
                     estilos, flags=re.S)
    # La plantilla de pandoc trae un ">" suelto dentro de un w:rPr; lo quitamos y
    # dejamos cada w:pPr y w:rPr en el orden del esquema
    estilos = estilos.replace('/>>', '/>')
    from orden_ooxml import ordenar_bytes
    (carpeta / "word/styles.xml").write_bytes(ordenar_bytes(estilos.encode("utf-8")))

    # Encabezado y pie de la EP2, con el nombre de esta evaluación
    with zipfile.ZipFile(ep2) as z:
        cab = z.read("word/header1.xml").decode("utf-8-sig")
        pie = z.read("word/footer1.xml").decode("utf-8-sig")
    cab = cab.replace("Evaluación Parcial N° 2", "Evaluación Final Transversal")
    (carpeta / "word/header1.xml").write_text(cab, encoding="utf-8")
    (carpeta / "word/footer1.xml").write_text(pie, encoding="utf-8")

    rels = (carpeta / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
    rels = rels.replace("</Relationships>",
                        '<Relationship Id="rIdCab1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>'
                        '<Relationship Id="rIdPie1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>'
                        "</Relationships>")
    (carpeta / "word/_rels/document.xml.rels").write_text(rels, encoding="utf-8")

    tipos = (carpeta / "[Content_Types].xml").read_text(encoding="utf-8")
    tipos = tipos.replace("</Types>",
                          '<Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>'
                          '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
                          "</Types>")
    (carpeta / "[Content_Types].xml").write_text(tipos, encoding="utf-8")

    doc = (carpeta / "word/document.xml").read_text(encoding="utf-8")
    sect = ('<w:sectPr><w:headerReference w:type="default" r:id="rIdCab1"/><w:footerReference w:type="default" r:id="rIdPie1"/>'
            '<w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" '
            'w:header="708" w:footer="708" w:gutter="0"/><w:pgNumType w:start="1"/><w:titlePg/><w:cols w:space="720"/></w:sectPr>')
    doc = re.sub(r"<w:sectPr.*?</w:sectPr>", sect, doc, flags=re.S)
    if "xmlns:r=" not in doc[:2000]:
        doc = doc.replace("<w:document ", '<w:document xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ', 1)
    (carpeta / "word/document.xml").write_text(doc, encoding="utf-8")

    salida.parent.mkdir(parents=True, exist_ok=True)
    if salida.exists():
        salida.unlink()
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(carpeta.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(carpeta).as_posix())
    shutil.rmtree(tmp)
    print("referencia lista:", salida)


if __name__ == "__main__":
    main()
