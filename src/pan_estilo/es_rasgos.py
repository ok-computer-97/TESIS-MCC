"""Los rasgos de PAN-10 y PAN-11 calculados en español (02_corpus_tesis_espanol.md).

`activar` cambia, solo en el proceso que la llama, el modelo de spaCy y las listas que dependen
del idioma. Los módulos en inglés no se modifican, así que sus corridas siguen reproduciéndose.
"""

import re

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from spacy.lang.es.stop_words import STOP_WORDS

from . import pan10_rasgos, pan11_rasgos
from .pan11_datos import DocumentoPlagio

MODELO = "es_core_news_lg"
VACIAS = frozenset(STOP_WORDS)
SIGNOS = list(",.;:!?\"'“”‘’()-—…*¿¡«»")
_BORDE = ".,;:!?\"'()¿¡«»“”…"
_conteos_en_ingles = pan10_rasgos._conteos_estilo


def _conteos_estilo(palabras: list[str]) -> np.ndarray:
    """Como en inglés, salvo la columna de palabras funcionales."""
    salida = _conteos_en_ingles(palabras)
    salida[:, 3] = 0
    for i, p in enumerate(palabras):
        salida[i // pan11_rasgos.BLOQUE, 3] += p.lower().strip(_BORDE) in VACIAS
    return salida


def activar() -> None:
    pan11_rasgos.limitar_hilos()
    pan11_rasgos.MODELO_SPACY = MODELO
    pan11_rasgos._nlp = None
    pan11_rasgos._VECTORIZADORES["func"] = CountVectorizer(
        vocabulary=sorted(VACIAS), token_pattern=r"(?u)\b\w+\b"
    )
    pan11_rasgos._VECTORIZADORES["punt"] = CountVectorizer(
        analyzer="char", vocabulary=SIGNOS, lowercase=False
    )
    pan10_rasgos._NO_LETRA = re.compile(r"[^a-záéíóúüñ]")
    pan10_rasgos._conteos_estilo = _conteos_estilo


def rasgos_documento(doc: DocumentoPlagio) -> dict:
    """Rasgos de ventanas (PAN-10), Stamatatos y por oración (método de la tesis).

    Requiere haber llamado antes a `activar`.
    """
    p11, p10 = pan11_rasgos, pan10_rasgos
    texto = doc.texto()
    oraciones, tokens = p11.analizar(texto)
    ventanas = p11._ventanas(texto, oraciones, tokens)
    for tam, extra in p10.rasgos_nuevos(texto).items():
        ventanas[tam].update(extra)
    upos = [o[2] for o in oraciones]
    return {
        "id": doc.id,
        "casos": doc.casos,
        "autor": doc.autor,
        "largo": len(texto),
        "ventanas": ventanas,
        "stamatatos": p11.stamatatos(texto),
        "oraciones": {
            "tramos": np.array([(o[0], o[1]) for o in oraciones]),
            "corregida": p11._mediana_a_referencias(upos),
            "publicada": p11._publicada(np.array([len(u) for u in upos], dtype=np.float32)),
        },
    }
