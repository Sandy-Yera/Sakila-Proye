"""Herramientas para armar el informe del EFT: leer secciones de los informes
anteriores (convertidos a Markdown por fuentes_md.py) y sacar código y
pruebas de los scripts entregados, para que el informe muestre exactamente el
código que se entrega.
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SQL = (RAIZ / "entregables/EFT/003D-SAKILA-EFT-G01-SCRIPT.sql").read_text(encoding="utf-8")
TXT = (RAIZ / "entregables/EFT/003D-SAKILA-EFT-G01-SCRIPT.txt").read_text(encoding="utf-8")
P1 = (RAIZ / "eft/oracle/P1_BLOQUES_ANONIMOS.sql").read_text(encoding="utf-8")
FLUJO = (RAIZ / "eft/mongo/FLUJO_MESON.js").read_text(encoding="utf-8")

ETIQUETA = re.compile(r"^\*\*[^*]+\*\*$")
CODIGO_SQL = re.compile(
    r"^(`|SELECT |SELECT$|BEGIN|DECLARE|--|SET |EXEC|CREATE |INSERT |UPDATE |DELETE |WITH |/\\\*|"
    r"FROM |WHERE |FOR |DBMS_|V_|END|ROLLBACK|CALL )")


class Md:
    """Un informe anterior en Markdown, separado por encabezados."""

    def __init__(self, ruta: Path, nombre: str):
        self.nombre = nombre
        self.lineas = ruta.read_text(encoding="utf-8").split("\n")
        self.titulos = []  # (índice de línea, nivel, texto limpio)
        en_codigo = False
        for i, l in enumerate(self.lineas):
            if l.startswith("```"):
                en_codigo = not en_codigo
            if en_codigo:
                continue
            m = re.match(r"^(#{1,4}) (.*)$", l)
            if m:
                texto = re.sub(r"\*\*", "", m.group(2)).strip()
                self.titulos.append((i, len(m.group(1)), texto))

    def seccion(self, inicio: str, incluir_sub=True) -> str:
        """Cuerpo de la primera sección cuyo título empieza con `inicio`."""
        for k, (i, nivel, texto) in enumerate(self.titulos):
            if texto.startswith(inicio):
                fin = len(self.lineas)
                for j, n2, _ in self.titulos[k + 1:]:
                    if n2 <= nivel or not incluir_sub:
                        fin = j
                        break
                return limpiar("\n".join(self.lineas[i + 1:fin]))
        raise KeyError(f"{self.nombre}: no encuentro la sección «{inicio}»")


def sub(md: "Md", padre: str, hijo: str) -> str:
    """Sección `hijo` dentro de la sección `padre` (para títulos repetidos)."""
    lineas = md.lineas
    k = next(n for n, (i, nv, t) in enumerate(md.titulos) if t.startswith(padre))
    i0, nivel, _ = md.titulos[k]
    fin = next((j for j, n2, _ in md.titulos[k + 1:] if n2 <= nivel), len(lineas))
    for i, n2, t in md.titulos[k + 1:]:
        if i >= fin:
            break
        if t.startswith(hijo):
            f2 = next((j for j, n3, _ in md.titulos if j > i and n3 <= n2), len(lineas))
            return limpiar("\n".join(lineas[i + 1:min(f2, fin)]))
    raise KeyError(f"{md.nombre}: no encuentro «{hijo}» dentro de «{padre}»")


def etiqueta(texto: str, nombre: str) -> str:
    """Bloque entre la línea **nombre** y la siguiente etiqueta en negrita."""
    lineas = texto.split("\n")
    for i, l in enumerate(lineas):
        if l.strip() == f"**{nombre}**":
            j = i + 1
            while j < len(lineas) and not ETIQUETA.match(lineas[j].strip()):
                j += 1
            return limpiar("\n".join(lineas[i + 1:j]))
    raise KeyError(f"no encuentro la etiqueta «{nombre}»")


def prosa(texto: str) -> str:
    """Párrafos de texto hasta el primero que parece código."""
    salida = []
    for p in [p for p in texto.split("\n\n") if p.strip()]:
        if CODIGO_SQL.match(p.strip()) or p.strip().startswith("```"):
            break
        salida.append(p.strip())
    return "\n\n".join(salida)


def limpiar(texto: str) -> str:
    texto = re.sub(r"^\d+$", "", texto, flags=re.M)          # números grandes de capítulo
    texto = re.sub(r"\n{3,}", "\n\n", texto).strip()
    texto = re.sub(r"^Sección a cargo de [^\n]+\n*", "", texto, flags=re.M)
    return texto


def codigo(texto: str, lenguaje="sql") -> str:
    return f"```{lenguaje}\n{texto.rstrip()}\n```"


def objeto(nombre: str, tipo: str) -> str:
    """Código de un objeto del script consolidado, con su cabecera de comentario.
    tipo: FUNCTION, PROCEDURE, TRIGGER, PACKAGE o PACKAGE BODY."""
    lineas = SQL.split("\n")
    patron = re.compile(rf"^create or replace {tipo} {nombre}\b", re.I)
    i = next(n for n, l in enumerate(lineas) if patron.match(l.strip()))
    # Si justo antes hay un comentario /* ... */, lo incluimos
    k = i - 1
    while k >= 0 and not lineas[k].strip():
        k -= 1
    inicio = i
    if k >= 0 and lineas[k].strip() == "*/":
        while k >= 0 and not lineas[k].lstrip().startswith("/*"):
            k -= 1
        inicio = k
    fin = next(n for n in range(i + 1, len(lineas)) if lineas[n].strip() == "/")
    return "\n".join(lineas[inicio:fin + 1]).strip("\n")


def demo(nombre: str) -> str:
    """Bloque de demostración del script: desde PROMPT Demostración: <nombre>
    hasta el siguiente PROMPT."""
    lineas = SQL.split("\n")
    i = next(n for n, l in enumerate(lineas) if l.startswith(f"PROMPT Demostración: {nombre}"))
    j = next(n for n in range(i + 1, len(lineas)) if lineas[n].startswith("PROMPT "))
    return "\n".join(lineas[i + 1:j]).strip("\n")


def entre(texto: str, desde: str, hasta: str = None, incluir_hasta=True) -> str:
    """Fragmento desde la primera línea que contiene `desde` hasta la primera
    línea posterior que contiene `hasta` (o hasta el final)."""
    lineas = texto.split("\n")
    i = next(n for n, l in enumerate(lineas) if desde in l)
    if hasta is None:
        return "\n".join(lineas[i:]).rstrip()
    j = next(n for n in range(i + 1, len(lineas)) if hasta in lineas[n])
    return "\n".join(lineas[i:j + (1 if incluir_hasta else 0)]).rstrip()


def sin_sangria(texto: str) -> str:
    """Quita la sangría común de un fragmento."""
    lineas = texto.split("\n")
    sang = min((len(l) - len(l.lstrip()) for l in lineas if l.strip()), default=0)
    return "\n".join(l[sang:] for l in lineas)
