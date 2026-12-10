"""PAN-PC-10 como conjunto de desarrollo: documentos sin autor ni título presentes en PAN-PC-11.

La selección se fija en `referencias/pan10_seleccion.txt`. Para regenerarla a partir de los XML:
    uv run python -m pan_estilo.pan10_datos
"""

import re
import xml.etree.ElementTree as ET
from pathlib import Path

from .config import DIR_RAW, RAIZ
from .pan11_datos import RUTA_CORPUS as RUTA_PAN11
from .pan11_datos import DocumentoPlagio, leer_documento

RUTA_CORPUS = DIR_RAW / "pan-pc-10" / "corpus"
SELECCION = RAIZ / "referencias" / "pan10_seleccion.txt"
VOLUMENES = ("v1", "v2")  # cada volumen del RAR se extrae en su carpeta


def normalizar(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def metadatos(ruta_xml: Path) -> tuple[str, str, bool]:
    """(autor, título, pertenece a la parte externa). La parte externa lleva `cluster`."""
    for f in ET.parse(ruta_xml).getroot().findall("feature"):
        if f.get("name") == "about":
            return (
                normalizar(f.get("authors", "")),
                normalizar(f.get("title", "")),
                f.get("cluster") is not None,
            )
    return "", "", False


def seleccionar() -> list[str]:
    """Rutas relativas (.txt) de los documentos de desarrollo, ordenadas."""
    pan11 = [
        metadatos(r)
        for r in RUTA_PAN11.glob("**/suspicious-document*.xml")
        if "intrinsic-detection-corpus" in r.parts
    ]
    if not pan11:
        raise FileNotFoundError("La selección necesita los XML intrínsecos de PAN-PC-11")
    autores, titulos = {a for a, _, _ in pan11}, {t for _, t, _ in pan11}
    salida = []
    for volumen in VOLUMENES:
        base = RUTA_CORPUS / volumen
        for r in base.glob("**/suspicious-document*.xml"):
            autor, titulo, externo = metadatos(r)
            if not externo and autor not in autores and titulo not in titulos:
                salida.append(str(r.relative_to(base).with_suffix(".txt")))
    return sorted(salida)


def _buscar(relativa: str) -> Path:
    # El texto y su XML pueden haber quedado en volúmenes distintos
    for volumen in VOLUMENES:
        ruta = RUTA_CORPUS / volumen / relativa
        if ruta.exists():
            return ruta
    raise FileNotFoundError(f"Falta {relativa} en {RUTA_CORPUS} (ver README)")


def cargar_corpus(max_docs: int = 0) -> list[DocumentoPlagio]:
    rutas = SELECCION.read_text(encoding="utf-8").split()
    rutas.sort(key=lambda r: Path(r).name)
    if max_docs:
        rutas = rutas[:: max(len(rutas) // max_docs, 1)][:max_docs]
    salida = []
    for relativa in rutas:
        texto = _buscar(relativa)
        d = leer_documento(_buscar(str(Path(relativa).with_suffix(".xml"))))
        salida.append(DocumentoPlagio(d.id, texto, d.casos, d.autor))
    return salida


if __name__ == "__main__":
    elegidos = seleccionar()
    SELECCION.write_text("\n".join(elegidos) + "\n", encoding="utf-8")
    print(f"{len(elegidos)} documentos -> {SELECCION}")
