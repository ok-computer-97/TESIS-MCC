"""Análisis léxico-gramatical alineado: POS, palabras funcionales y texto con contenido oculto."""

import hashlib

import pandas as pd
import spacy

from .config import DIR_CACHE, MODELO_SPACY
from .datos import Documento
from .etiquetado import UPOS_A_CAR, _modelo

ESQUEMA = "v2.1"  # cambiarlo invalida la caché si cambian las columnas
CERRADAS = frozenset({"ADP", "AUX", "CCONJ", "DET", "PART", "PRON", "SCONJ"})
ABIERTAS = frozenset({"NOUN", "PROPN", "VERB", "ADJ", "ADV", "INTJ", "NUM", "X"})
MASCARA = "*"
COLUMNAS = ["upos", "funcsec", "mascara"]


def resumir_tokens(tokens) -> tuple[str, str, str]:
    """(UPOS por carácter, palabras funcionales, texto enmascarado) de una oración.

    La primera y la tercera cadena tienen un elemento por token que no es espacio.
    """
    visibles = [(t.text.lower(), t.pos_) for t in tokens if t.pos_ != "SPACE"]
    return (
        "".join(UPOS_A_CAR.get(pos, UPOS_A_CAR["X"]) for _, pos in visibles),
        " ".join(texto for texto, pos in visibles if pos in CERRADAS),
        " ".join(MASCARA if pos in ABIERTAS else texto for texto, pos in visibles),
    )


def analizar_documentos(docs: list[Documento], nombre: str, procesos: int) -> pd.DataFrame:
    """Una fila por oración, en orden. Usa caché en disco."""
    oraciones = [o for d in docs for o in d.oraciones]
    huella = hashlib.sha256(
        "\x00".join([ESQUEMA, MODELO_SPACY, spacy.__version__, *oraciones]).encode()
    ).hexdigest()[:16]
    ruta = DIR_CACHE / f"v2-{nombre}-{huella}.parquet"
    if ruta.exists():
        return pd.read_parquet(ruta)

    procesos = procesos if len(oraciones) > 5000 else 1
    filas = [
        resumir_tokens(doc)
        for doc in _modelo().pipe(oraciones, batch_size=1000, n_process=procesos)
    ]
    tabla = pd.DataFrame(filas, columns=COLUMNAS)
    DIR_CACHE.mkdir(parents=True, exist_ok=True)
    tabla.to_parquet(ruta, index=False)
    return tabla
