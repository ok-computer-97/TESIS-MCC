"""Lectura de la parte intrínseca de PAN-PC-11."""

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from .config import DIR_RAW

RUTA_CORPUS = DIR_RAW / "pan-pc-11" / "corpus"
PATRON = "**/intrinsic-detection-corpus/**/suspicious-document*.xml"


@dataclass(frozen=True)
class DocumentoPlagio:
    id: str
    ruta: Path  # texto
    casos: list[tuple[int, int]]  # (inicio, fin) en caracteres, sin contar la marca BOM
    autor: str

    def texto(self) -> str:
        # Los desfases oficiales no cuentan la marca BOM; no se tocan los saltos de línea
        with self.ruta.open(encoding="utf-8-sig", newline="") as f:
            return f.read()


def leer_documento(ruta_xml: Path) -> DocumentoPlagio:
    raiz = ET.parse(ruta_xml).getroot()
    casos, autor = [], ""
    for f in raiz.findall("feature"):
        if f.get("name") == "plagiarism":
            inicio = int(f.get("this_offset"))
            casos.append((inicio, inicio + int(f.get("this_length"))))
        elif f.get("name") == "about":
            autor = f.get("authors", "")
    return DocumentoPlagio(ruta_xml.stem, ruta_xml.with_suffix(".txt"), sorted(casos), autor)


def cargar_corpus(max_docs: int = 0) -> list[DocumentoPlagio]:
    """Todos los documentos, o `max_docs` equiespaciados."""
    rutas = sorted(RUTA_CORPUS.glob(PATRON), key=lambda r: r.name)
    if not rutas:
        raise FileNotFoundError(
            f"No hay documentos en {RUTA_CORPUS}. Descarga PAN-PC-11 (ver README)."
        )
    if max_docs:
        rutas = rutas[:: max(len(rutas) // max_docs, 1)][:max_docs]
    return [leer_documento(r) for r in rutas]
