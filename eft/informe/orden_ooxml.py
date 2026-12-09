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


# Orden de los hijos de w:settings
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


def arreglar_docx(partes: dict) -> dict:
    """Ajustes de esquema que necesita la salida de pandoc: nsid de 8 dígitos,
    w:jc justo después de w:tblW, hijos de pPr/rPr/sectPr y de w:settings en orden."""
    import re
    num = partes.get("word/numbering.xml")
    if num:
        partes["word/numbering.xml"] = re.sub(rb'(<w:nsid w:val=")([0-9A-Fa-f]{1,7})(")',
                                              lambda m: m.group(1) + m.group(2).zfill(8) + m.group(3), num)
    doc = partes["word/document.xml"].decode("utf-8")

    def ordenar_tblpr(m):
        pr = m.group(0)
        jc = re.search(r"<w:jc [^>]*/>", pr)
        if not jc:
            return pr
        pr = pr.replace(jc.group(0), "", 1)
        return re.sub(r"(<w:tblW [^>]*/>)", lambda t: t.group(1) + jc.group(0), pr, count=1)

    doc = re.sub(r"<w:tblPr>.*?</w:tblPr>", ordenar_tblpr, doc, flags=re.S)
    partes["word/document.xml"] = ordenar_bytes(doc.encode("utf-8"))
    ajustes = etree.fromstring(partes["word/settings.xml"])
    _ordenar(ajustes, ORDEN_AJUSTES)
    partes["word/settings.xml"] = etree.tostring(ajustes, xml_declaration=True, encoding="UTF-8", standalone=True)
    return partes
