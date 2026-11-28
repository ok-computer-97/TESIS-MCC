"""Etiquetado gramatical (UPOS) con spaCy, con caché en disco."""

import hashlib
from functools import lru_cache

import pandas as pd
import spacy

from .config import DIR_CACHE, MODELO_SPACY
from .datos import Documento

# Mapeo FIJO etiqueta UPOS -> carácter. Permite usar distancias de cadenas muy rápidas
# sin que el alfabeto cambie entre pares de oraciones.
UPOS = (
    "ADJ ADP ADV AUX CCONJ DET INTJ NOUN NUM PART PRON PROPN PUNCT SCONJ SYM VERB X SPACE"
).split()
UPOS_A_CAR = {etiqueta: chr(ord("A") + i) for i, etiqueta in enumerate(UPOS)}


@lru_cache(maxsize=1)
def _modelo():
    """Carga spaCy una sola vez, sin los componentes que no se usan."""
    return spacy.load(MODELO_SPACY, disable=["parser", "ner", "lemmatizer"])


def etiquetar(oraciones: list[str], procesos: int = 1) -> list[str]:
    """Convierte cada oración en una cadena (un carácter por token).

    El texto se pasa intacto al etiquetador: no se borran tildes, signos ni cifras.
    Los tokens de espacio (SPACE) se descartan porque no aportan sintaxis.
    """
    procesos = procesos if len(oraciones) > 5000 else 1
    return [
        "".join(UPOS_A_CAR.get(t.pos_, UPOS_A_CAR["X"]) for t in doc if t.pos_ != "SPACE")
        for doc in _modelo().pipe(oraciones, batch_size=1000, n_process=procesos)
    ]


def etiquetar_documentos(docs: list[Documento], nombre: str, procesos: int) -> list[list[str]]:
    """Etiqueta una partición completa reutilizando la caché si el contenido no cambió."""
    oraciones = [o for d in docs for o in d.oraciones]
    huella = hashlib.sha256(
        "\x00".join([MODELO_SPACY, spacy.__version__, *oraciones]).encode()
    ).hexdigest()[:16]
    ruta = DIR_CACHE / f"{nombre}-{huella}.parquet"

    if ruta.exists():
        etiquetas = pd.read_parquet(ruta)["upos"].tolist()
    else:
        etiquetas = etiquetar(oraciones, procesos)
        DIR_CACHE.mkdir(parents=True, exist_ok=True)
        pd.DataFrame({"upos": etiquetas}).to_parquet(ruta, index=False)

    # Reagrupar por documento
    resultado, inicio = [], 0
    for d in docs:
        resultado.append(etiquetas[inicio : inicio + len(d.oraciones)])
        inicio += len(d.oraciones)
    return resultado
