"""Texto del cuerpo de una tesis en PDF, limpio y por párrafos (02_corpus_tesis_espanol.md)."""

import re
import unicodedata
from collections import Counter
from pathlib import Path

import pymupdf

MIN_PALABRAS_PARRAFO = 25
MIN_LETRAS = 0.75
_INICIO = re.compile(r"^(cap[ií]tulo\s+(1|i|uno|primero)\b|(1\.?\s*)?introducci[oó]n\b)", re.I)
_FIN = re.compile(
    r"^((\d+|[ivx]+)\.?\s*)?(referencias(\s+bibliogr[aá]ficas)?|bibliograf[ií]a|anexos?|"
    r"ap[eé]ndices?|fuentes\s+consultadas|lista\s+de\s+referencias)\s*:?$",
    re.I,
)
_LEYENDA = re.compile(
    r"^(figura|tabla|cuadro|gr[aá]fico|imagen|ilustraci[oó]n|fuente|"
    r"elaboraci[oó]n|nota)\b\s*[\d.:n°º-]",
    re.I,
)
_CITA_PARENTESIS = re.compile(r"\([^()]{0,160}\b(19|20)\d\d[a-z]?\b[^()]{0,80}\)")
_CITA_CORCHETE = re.compile(r"\[\s*\d{1,3}(\s*[,;–-]\s*\d{1,3})*\s*\]")
_CITA_CORCHETE_ANIO = re.compile(r"\[[^\[\]]{0,120}\b(19|20)\d\d[a-z]?\b[^\[\]]{0,40}\]")
_APARTADO = re.compile(r"^(\d{1,2}(\.\d{1,2})+\.?|[IVX]{1,4}\.|CAP[IÍ]TULO\b)\s*\S")


def lineas(ruta: Path) -> list[list[tuple[str, float, int]]]:
    """Por página: (línea, tamaño de letra, número de bloque)."""
    paginas = []
    with pymupdf.open(ruta) as pdf:
        for pagina in pdf:
            filas = []
            for b, bloque in enumerate(pagina.get_text("dict", sort=True)["blocks"]):
                for linea in bloque.get("lines", []):
                    tramos = [s for s in linea["spans"] if s["text"].strip()]
                    if not tramos:
                        continue
                    tamano = max(s["size"] for s in tramos)
                    # Las llamadas a nota son tramos menores que el resto de la línea
                    texto = "".join(
                        s["text"]
                        for s in linea["spans"]
                        if not (s["size"] < tamano * 0.75 and s["text"].strip().isdigit())
                    )
                    texto = unicodedata.normalize("NFKC", texto).strip()
                    if texto:
                        filas.append((texto, tamano, b))
            paginas.append(filas)
    return paginas


def _repetidas(paginas) -> set[str]:
    """Encabezados y pies: líneas del borde que se repiten en muchas páginas."""
    cuenta = Counter()
    for filas in paginas:
        for texto, _, _ in filas[:3] + filas[-3:]:
            cuenta[re.sub(r"\d+", "#", texto.lower())] += 1
    return {t for t, n in cuenta.items() if n >= max(4, 0.25 * len(paginas))}


def es_encabezado(linea: str) -> bool:
    """Título de apartado: numerado o en mayúsculas, corto y sin punto final."""
    if len(linea) >= 90 or linea.endswith((".", ",", ";")):
        return False
    letras = [c for c in linea if c.isalpha()]
    mayusculas = len(letras) >= 4 and sum(c.isupper() for c in letras) / len(letras) > 0.85
    return bool(_APARTADO.match(linea)) or mayusculas


def _parrafos(paginas) -> list[str]:
    repetidas = _repetidas(paginas)
    tamanos = Counter()
    for filas in paginas:
        for texto, tamano, _ in filas:
            tamanos[round(tamano)] += len(texto)
    if not tamanos:
        return []
    cuerpo = tamanos.most_common(1)[0][0]
    salida, actual = [], ""
    for filas in paginas:
        for texto, tamano, _ in filas:
            if re.sub(r"\d+", "#", texto.lower()) in repetidas or texto.isdigit():
                continue
            titulo = _FIN.match(texto) or _INICIO.match(texto)
            if titulo and len(texto) < 60:
                if actual:
                    salida.append(actual)
                salida.append(f"\x00{texto}")  # marca de título
                actual = ""
                continue
            if tamano < cuerpo - 1.2 or _LEYENDA.match(texto):  # notas, tablas, leyendas
                continue
            if es_encabezado(texto):  # corta el párrafo y se descarta
                if actual:
                    salida.append(actual)
                actual = ""
                continue
            if actual.endswith("-") and texto[:1].islower():
                actual = actual[:-1] + texto
            else:
                actual = f"{actual} {texto}".strip()
            # Un párrafo acaba en una línea que termina en punto y es más corta que las demás
            if re.search(r"[.:?!][\"”»)]?$", texto) and len(texto) < 70:
                salida.append(actual)
                actual = ""
            elif len(actual) > 3000 and re.search(r"[.?!][\"”»)]?$", texto):
                salida.append(actual)
                actual = ""
    if actual:
        salida.append(actual)
    return salida


def limpiar_parrafo(p: str) -> str | None:
    """Párrafo con citas sustituidas; None si no parece prosa."""
    p = _CITA_PARENTESIS.sub("(CITA)", p)
    p = _CITA_CORCHETE.sub("[CITA]", p)
    p = _CITA_CORCHETE_ANIO.sub("[CITA]", p)
    p = re.sub(r"https?://\S+|www\.\S+", "ENLACE", p)
    p = " ".join(p.split())
    visibles = p.replace(" ", "")
    if len(p.split()) < MIN_PALABRAS_PARRAFO or "...." in p or "�" in p:
        return None
    if len(re.findall(r"(?<![\d.,])\d{1,2}\.\d{1,2}(\.\d{1,2})?\.?\s+[A-ZÁÉÍÓÚ]", p)) >= 3:
        return None  # restos de índice
    # Fórmulas: varios signos matemáticos o símbolos sueltos
    if p.count("=") >= 2 or sum(unicodedata.category(c) in ("Sm", "So", "Co") for c in p) >= 4:
        return None
    if sum(c.isalpha() for c in visibles) / len(visibles) < MIN_LETRAS:
        return None
    if not re.search(r"[.?!:;][\"”»)]?$", p):
        return None
    return p


def cuerpo(bloques: list[str]) -> list[str]:
    """Recorta entre el primer capítulo o introducción y las referencias o anexos."""
    n = len(bloques)
    inicios = [
        i for i, b in enumerate(bloques[: n // 2]) if b.startswith("\x00") and _INICIO.match(b[1:])
    ]
    # El índice también nombra los capítulos: vale el primer título seguido de prosa
    inicio = next(
        (
            i
            for i in inicios
            if any(not b.startswith("\x00") and limpiar_parrafo(b) for b in bloques[i + 1 : i + 4])
        ),
        None,
    )
    if inicio is None:  # sin título reconocible: se omite el primer 10 % (portada e índices)
        inicio = n // 10
    fin = next(
        (
            i
            for i in range(inicio + (n - inicio) // 3, n)
            if bloques[i].startswith("\x00") and _FIN.match(bloques[i][1:])
        ),
        n,
    )
    return [b for b in bloques[inicio:fin] if not b.startswith("\x00")]


_VINETAS = "•●▪■□◦‣∙❖➢✓✔►▶◆◇○⮚"
_SIN_VINETAS = str.maketrans(dict.fromkeys(_VINETAS, " "))
_MARCA_INICIAL = re.compile(
    r"^(?:(?:[-–—−*>·.,;:=%]|[ox](?= [A-ZÁÉÍÓÚÑ¿¡])|(?:\d{1,2}|[a-zA-Z])[.)](?= ))\s*)+"
)


def _letra_ajena(c: str) -> str:
    if not c.isalpha():
        return ""
    nombre = unicodedata.name(c, "")
    return "" if nombre.startswith("LATIN") else "griega" if "GREEK" in nombre else "otra"


def filtrar_parrafo(p: str) -> str | None:
    """Segundo filtro (02_corpus_tesis_espanol.md, enmienda 1): viñetas, glifos privados y fórmulas
    mal codificadas."""
    # Co: glifos privados (viñetas de Symbol y Wingdings); Cc y Cf: controles
    p = "".join(" " if unicodedata.category(c) in ("Co", "Cc", "Cf") else c for c in p)
    p = " ".join(p.translate(_SIN_VINETAS).split())
    p = _MARCA_INICIAL.sub("", p)
    letras = sum(c.isalpha() for c in p)
    ajenas = Counter(map(_letra_ajena, p))
    if not letras or ajenas["otra"] > 0.01 * letras or ajenas["griega"] > 0.03 * letras:
        return None
    return p if len(p.split()) >= MIN_PALABRAS_PARRAFO else None


def parrafos_limpios(ruta: Path) -> list[str]:
    candidatos = (limpiar_parrafo(p) for p in cuerpo(_parrafos(lineas(ruta))))
    return [p for p in candidatos if p]
