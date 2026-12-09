"""Ordena los hijos de w:pPr, w:rPr y w:sectPr según el esquema de WordprocessingML.
Pandoc y nuestras inserciones a veces los dejan en otro orden; Word lo tolera,
pero el validador no."""
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

PPR = """pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs
suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd
snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment
textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange""".split()

RPR = """rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid
vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em
lang eastAsianLayout specVanish oMath""".split()

SECTPR = """headerReference footerReference footnotePr endnotePr type pgSz pgMar paperSrc pgBorders lnNumType
pgNumType cols formProt vAlign noEndnote titlePg textDirection bidi rtlGutter docGrid printerSettings
sectPrChange""".split()


def _ordenar(elemento, orden):
    pos = {n: i for i, n in enumerate(orden)}
    hijos = list(elemento)
    clave = lambda e: pos.get(etree.QName(e).localname, len(pos)) if isinstance(e.tag, str) else len(pos)
    if [clave(h) for h in hijos] == sorted(clave(h) for h in hijos):
        return
    hijos.sort(key=clave)
    for h in hijos:
        elemento.remove(h)
    for h in hijos:
        elemento.append(h)


def ordenar_bytes(xml: bytes) -> bytes:
    raiz = etree.fromstring(xml)
    for nombre, orden in (("pPr", PPR), ("rPr", RPR), ("sectPr", SECTPR)):
        for e in raiz.iter(f"{{{W}}}{nombre}"):
            _ordenar(e, orden)
    return etree.tostring(raiz, xml_declaration=True, encoding="UTF-8", standalone=True)
