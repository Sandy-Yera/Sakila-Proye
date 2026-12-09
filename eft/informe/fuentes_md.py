"""Convierte los informes P1, EP2 y EP3 (.docx) a Markdown para reutilizar su
texto en el informe del EFT.

Antes de pasar por pandoc marcamos el texto en Consolas: fuera de las tablas,
como código en línea (estilo VerbatimChar); dentro de las tablas, cambiamos los
espacios iniciales por espacios duros para que pandoc no borre la sangría del
código. Después convertimos las tablas de una sola columna (los recuadros de
código) en bloques de código.

Uso: python3 fuentes_md.py <carpeta con P1.docx, EP2.docx, EP3.docx> <salida>
"""
import re
import subprocess
import sys
import zipfile
from pathlib import Path

NBSP = " "


def marcar_consolas(xml: str) -> str:
    partes = re.split(r"(<w:tbl>.*?</w:tbl>)", xml, flags=re.S)
    salida = []
    for parte in partes:
        en_tabla = parte.startswith("<w:tbl>")

        def run(m):
            r = m.group(0)
            if "Consolas" not in r:
                return r
            if en_tabla:
                return re.sub(r"(<w:t[^>]*>)( +)",
                              lambda t: t.group(1) + NBSP * len(t.group(2)), r)
            if "<w:rStyle" in r:
                return r
            return r.replace("<w:rPr>", '<w:rPr><w:rStyle w:val="VerbatimChar"/>', 1)

        salida.append(re.sub(r"<w:r>.*?</w:r>|<w:r .*?</w:r>", run, parte, flags=re.S))
    return "".join(salida)


def tablas_de_codigo(md: str) -> str:
    """Convierte las tablas grid de una columna en bloques ``` de código."""
    lineas = md.split("\n")
    out, i = [], 0
    while i < len(lineas):
        l = lineas[i]
        if re.fullmatch(r"\+-+\+", l):
            j = i + 1
            cuerpo = []
            while j < len(lineas) and (lineas[j].startswith("|") or re.fullmatch(r"\+[-=]+\+", lineas[j])):
                if lineas[j].startswith("|"):
                    cuerpo.append(lineas[j][2:-1].rstrip() if lineas[j].endswith("|") else lineas[j][2:])
                j += 1
            if cuerpo:
                codigo = []
                for c in cuerpo:
                    c = c[:-1] if c.endswith("\\") else c
                    c = re.sub(r"\\([\\`*_{}\[\]()#+\-.!$'\"<>|~^@=&%])", r"\1", c)
                    codigo.append(c.replace(NBSP, " ").rstrip())
                while codigo and not codigo[-1].strip():
                    codigo.pop()
                out.append("```")
                out.extend(codigo)
                out.append("```")
                i = j
                continue
        out.append(l)
        i += 1
    return "\n".join(out)


def main():
    origen, destino = Path(sys.argv[1]), Path(sys.argv[2])
    destino.mkdir(parents=True, exist_ok=True)
    for nombre in ("P1", "EP2", "EP3"):
        src = origen / f"{nombre}.docx"
        tmp = destino / f"{nombre}_marcado.docx"
        with zipfile.ZipFile(src) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
            for item in zi.infolist():
                data = zi.read(item.filename)
                if item.filename == "word/document.xml":
                    data = marcar_consolas(data.decode("utf-8")).encode("utf-8")
                zo.writestr(item, data)
        md = destino / f"{nombre}.md"
        subprocess.run(["pandoc", str(tmp), "-t", "markdown-simple_tables-multiline_tables-smart",
                        "--wrap=none", f"--extract-media={destino / ('media_' + nombre)}", "-o", str(md)],
                       check=True)
        texto = tablas_de_codigo(md.read_text(encoding="utf-8"))
        md.write_text(texto, encoding="utf-8")
        tmp.unlink()
        print(nombre, len(texto.splitlines()), "líneas")


if __name__ == "__main__":
    main()
