"""Puntuaciones por par de oraciones consecutivas (mayor = cambio más probable).

Todas las funciones devuelven un vector plano con un valor por par, en el mismo orden
que los documentos. Así la decisión y la evaluación son idénticas para todos los métodos.
"""

import re

import numpy as np
from rapidfuzz import process
from rapidfuzz.distance import Levenshtein
from sklearn.feature_extraction.text import HashingVectorizer

from .datos import Documento

# Vectorizadores sin estado (no necesitan ajuste, por lo que no hay fuga de información)
_VEC_CARACTERES = HashingVectorizer(
    analyzer="char", ngram_range=(3, 3), n_features=2**18, alternate_sign=False, norm="l2"
)
_VEC_POS = HashingVectorizer(
    analyzer="char",
    ngram_range=(1, 2),
    lowercase=False,
    n_features=2**10,
    alternate_sign=False,
    norm="l2",
)
_SIGNOS = re.compile(r"[,.;:!?\"'“”‘’()\-—…]")


def indices_de_pares(docs: list[Documento]) -> tuple[np.ndarray, np.ndarray]:
    """Índices (izquierda, derecha) de cada par dentro de la lista plana de oraciones."""
    izquierda, base = [], 0
    for d in docs:
        n = len(d.oraciones)
        izquierda.append(np.arange(base, base + n - 1))
        base += n
    izq = np.concatenate(izquierda)
    return izq, izq + 1


def _coseno_consecutivo(vectorizador, textos, izq, der) -> np.ndarray:
    m = vectorizador.transform(textos)  # filas ya normalizadas: producto = coseno
    similitud = np.asarray(m[izq].multiply(m[der]).sum(axis=1)).ravel()
    return 1.0 - similitud


def _anomalia_tesis(distancias: np.ndarray) -> np.ndarray:
    """Mediana de la distancia de cada oración a las demás, SIN la diagonal (OBS-011)."""
    n = len(distancias)
    if n < 2:
        return np.zeros(n)
    sin_diagonal = distancias[~np.eye(n, dtype=bool)].reshape(n, n - 1)
    return np.median(sin_diagonal, axis=1)


def puntuaciones_por_documento(pos: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """Método de la tesis adaptado a pares: |a(i) - a(i+1)|, con a = anomalía de la oración.

    Devuelve (versión corregida, versión publicada).
    - Corregida: distancia de Levenshtein normalizada entre secuencias UPOS.
    - Publicada: el alineamiento del Anexo B.5 vale exactamente len(s)+len(t) (OBS-001),
      por lo que se usa esa forma cerrada (verificada con Biopython en los tests).
    """
    corregida = _anomalia_tesis(
        process.cdist(pos, pos, scorer=Levenshtein.normalized_distance, dtype=np.float32)
    )
    largos = np.array([len(s) for s in pos], dtype=np.float32)
    publicada = _anomalia_tesis(largos[:, None] + largos[None, :])
    return np.abs(np.diff(corregida)), np.abs(np.diff(publicada))


def calcular_puntuaciones(
    docs: list[Documento], pos_docs: list[list[str]]
) -> dict[str, np.ndarray]:
    """Calcula todas las puntuaciones no supervisadas de una partición."""
    textos = [o for d in docs for o in d.oraciones]
    pos = [p for doc in pos_docs for p in doc]
    izq, der = indices_de_pares(docs)
    largos = np.array([len(p) for p in pos], dtype=np.float32)

    por_doc = [puntuaciones_por_documento(p) for p in pos_docs]

    return {
        # Línea base de longitud
        "longitud": np.abs(largos[izq] - largos[der]),
        # Score publicado aplicado directamente al par: S = m + n
        "par_publicado": largos[izq] + largos[der],
        # POS corregido, directamente entre las dos oraciones del par
        "pos_levenshtein": np.fromiter(
            (Levenshtein.normalized_distance(pos[i], pos[j]) for i, j in zip(izq, der)),
            dtype=np.float32,
            count=len(izq),
        ),
        # Frecuencias de unigramas y bigramas POS, sin alineamiento
        "pos_frecuencias": _coseno_consecutivo(_VEC_POS, pos, izq, der),
        # N-gramas de caracteres (línea base clásica de Stamatatos)
        "char_3gramas": _coseno_consecutivo(_VEC_CARACTERES, textos, izq, der),
        # Flujo de la tesis (anomalía por oración)
        "tesis_pos_corregida": np.concatenate([c for c, _ in por_doc]),
        "tesis_publicada": np.concatenate([p for _, p in por_doc]),
    }


def _rasgos_oracion(texto: str) -> list[float]:
    palabras = texto.split()
    n_car = max(len(texto), 1)
    return [
        len(texto),
        len(palabras),
        sum(map(len, palabras)) / max(len(palabras), 1),
        len(_SIGNOS.findall(texto)) / n_car,
        sum(c.isupper() for c in texto) / n_car,
        sum(c.isdigit() for c in texto) / n_car,
        float(any(c in "“”‘’" for c in texto)),  # comillas tipográficas
        float(any(c in "\"'" for c in texto)),  # comillas rectas
        texto.count(",") / n_car,
        float(texto.rstrip().endswith(("?", "!"))),
    ]


def matriz_supervisada(docs: list[Documento], puntuaciones: dict[str, np.ndarray]) -> np.ndarray:
    """Rasgos para el método combinado: puntuaciones anteriores + diferencias estilísticas."""
    rasgos = np.array([_rasgos_oracion(o) for d in docs for o in d.oraciones], dtype=np.float32)
    izq, der = indices_de_pares(docs)
    return np.column_stack(
        [
            *(puntuaciones[k] for k in sorted(puntuaciones)),
            np.abs(rasgos[izq] - rasgos[der]),
            (rasgos[izq] + rasgos[der]) / 2,
        ]
    ).astype(np.float32)
