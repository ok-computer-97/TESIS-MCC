"""Rasgos por documento: ventanas frente al documento, método de 2009 y método por oración.

Cada documento se procesa de forma independiente (nada se ajusta sobre el corpus).
"""

import re

import numpy as np
import spacy
from rapidfuzz import process
from rapidfuzz.distance import Levenshtein
from scipy import sparse
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, CountVectorizer, HashingVectorizer
from threadpoolctl import threadpool_limits

from .analisis_v2 import resumir_tokens
from .config import MODELO_SPACY
from .pan11_datos import DocumentoPlagio

TAMANOS = (200, 400, 1000)  # palabras por ventana
BLOQUE = 50  # palabras; paso = tamaño / 4 = múltiplo del bloque
VISTAS = ("car", "pos", "func", "punt", "funcsec", "mascara", "pos3")
DISTANCIAS = ("cos", "nd1")
NOMBRES = [f"{v}_{d}" for d in DISTANCIAS for v in VISTAS] + ["long"]
MAX_REFERENCIAS = 1000
_PALABRA = re.compile(r"\S+")
_TROZO = 100_000  # caracteres por llamada a spaCy

_comun = dict(alternate_sign=False, norm=None)
_VECTORIZADORES = {
    "car": HashingVectorizer(analyzer="char", ngram_range=(3, 3), n_features=2**18, **_comun),
    "pos": HashingVectorizer(
        analyzer="char", ngram_range=(1, 2), lowercase=False, n_features=2**10, **_comun
    ),
    "func": CountVectorizer(vocabulary=sorted(ENGLISH_STOP_WORDS), token_pattern=r"(?u)\b\w+\b"),
    "punt": CountVectorizer(
        analyzer="char", vocabulary=list(",.;:!?\"'“”‘’()-—…*"), lowercase=False
    ),
    "funcsec": HashingVectorizer(
        analyzer="word",
        token_pattern=r"\S+",
        ngram_range=(1, 3),
        n_features=2**18,
        lowercase=False,
        **_comun,
    ),
    "mascara": HashingVectorizer(
        analyzer="word",
        token_pattern=r"\S+",
        ngram_range=(1, 3),
        n_features=2**18,
        lowercase=False,
        **_comun,
    ),
    "pos3": HashingVectorizer(
        analyzer="char", ngram_range=(3, 3), n_features=2**15, lowercase=False, **_comun
    ),
}
_nlp = None


def _modelo():
    global _nlp
    if _nlp is None:
        _nlp = spacy.load(MODELO_SPACY, disable=["parser", "ner", "lemmatizer"])
        _nlp.add_pipe("sentencizer", first=True)
    return _nlp


def _trozos(texto: str):
    """Parte textos largos en saltos de línea o espacios; devuelve (desfase, trozo)."""
    inicio = 0
    while inicio < len(texto):
        fin = min(inicio + _TROZO, len(texto))
        if fin < len(texto):
            corte = texto.rfind("\n", inicio + _TROZO // 2, fin)
            if corte < 0:
                corte = texto.rfind(" ", inicio + _TROZO // 2, fin)
            fin = corte + 1 if corte >= 0 else fin
        yield inicio, texto[inicio:fin]
        inicio = fin


def analizar(texto: str):
    """Oraciones del documento: (inicio, fin, upos, palabras funcionales, enmascarado)."""
    oraciones, tokens_doc = [], []
    for desfase, trozo in _trozos(texto):
        for oracion in _modelo()(trozo).sents:
            visibles = [t for t in oracion if t.pos_ != "SPACE"]
            if not visibles:
                continue
            upos, funcsec, mascara = resumir_tokens(visibles)
            inicio = desfase + visibles[0].idx
            fin = desfase + visibles[-1].idx + len(visibles[-1])
            oraciones.append((inicio, fin, upos, funcsec, mascara))
            tokens_doc.extend((desfase + t.idx, t.text.lower(), t.pos_) for t in visibles)
    return oraciones, tokens_doc


def _indicadora(n_bloques: int, ancho: int) -> tuple[sparse.csr_matrix, np.ndarray]:
    """Matriz ventana x bloque y primer bloque de cada ventana (cubre siempre el final)."""
    ancho = min(ancho, n_bloques)
    paso = max(ancho // 4, 1)
    inicios = np.arange(0, n_bloques - ancho + 1, paso)
    if inicios[-1] != n_bloques - ancho:
        inicios = np.append(inicios, n_bloques - ancho)
    filas = np.repeat(np.arange(len(inicios)), ancho)
    columnas = (inicios[:, None] + np.arange(ancho)).ravel()
    m = sparse.csr_matrix(
        (np.ones(len(filas), dtype=np.float32), (filas, columnas)),
        shape=(len(inicios), n_bloques),
    )
    return m, inicios


def distancias_a_documento(ventanas: sparse.csr_matrix, documento: np.ndarray):
    """(coseno, nd1) de cada fila de conteos frente a los conteos del documento."""
    v = ventanas.tocsr().astype(np.float64)
    v.eliminate_zeros()
    n_filas = v.shape[0]
    filas = np.repeat(np.arange(n_filas), np.diff(v.indptr))
    total_v = np.bincount(filas, v.data, n_filas)
    f_a = v.data / total_v[filas]
    f_b = documento[v.indices] / max(documento.sum(), 1)

    punto = np.bincount(filas, v.data * documento[v.indices], n_filas)
    norma = np.sqrt(np.bincount(filas, v.data**2, n_filas)) * np.linalg.norm(documento)
    coseno = 1 - np.divide(punto, norma, out=np.ones(n_filas), where=norma > 0)

    termino = (2 * (f_a - f_b) / (f_a + f_b)) ** 2
    n_rasgos = np.diff(v.indptr)
    nd1 = np.divide(
        np.bincount(filas, termino, n_filas),
        4 * n_rasgos,
        out=np.zeros(n_filas),
        where=n_rasgos > 0,
    )
    return coseno, nd1


def _ventanas(texto: str, oraciones, tokens) -> dict:
    palabras = np.array([(m.start(), m.end()) for m in _PALABRA.finditer(texto)])
    n_bloques = max(-(-len(palabras) // BLOQUE), 1)
    limites = palabras[::BLOQUE, 0]  # carácter donde empieza cada bloque
    fines_bloque = np.append(palabras[BLOQUE - 1 :: BLOQUE, 1], palabras[-1, 1])[:n_bloques]

    def bloque_de(posiciones):
        return np.clip(np.searchsorted(limites, posiciones, side="right") - 1, 0, n_bloques - 1)

    # Cadenas por bloque para cada señal
    crudo = [
        texto[limites[i] : (limites[i + 1] if i + 1 < n_bloques else len(texto))]
        for i in range(n_bloques)
    ]
    por_bloque = [[] for _ in range(n_bloques)]
    for (_, textual, pos), b in zip(tokens, bloque_de([t[0] for t in tokens])):
        por_bloque[b].append((textual, pos))

    class _Token:  # adaptador para reutilizar `resumir_tokens`
        __slots__ = ("text", "pos_")

        def __init__(self, text, pos_):
            self.text, self.pos_ = text, pos_

    resumenes = [resumir_tokens([_Token(*t) for t in b]) for b in por_bloque]
    upos = [r[0] for r in resumenes]
    cadenas = {
        "car": crudo,
        "pos": upos,
        "func": crudo,
        "punt": crudo,
        "funcsec": [r[1] for r in resumenes],
        "mascara": [r[2] for r in resumenes],
        "pos3": upos,
    }
    conteos = {v: _VECTORIZADORES[v].transform(cadenas[v]) for v in VISTAS}

    # Longitud media de oración (tokens) por bloque: suma y número de oraciones que empiezan en él
    b_oracion = bloque_de([o[0] for o in oraciones])
    suma = np.bincount(b_oracion, [len(o[2]) for o in oraciones], n_bloques)
    numero = np.bincount(b_oracion, minlength=n_bloques).astype(float)
    media_doc = suma.sum() / max(numero.sum(), 1)

    salida = {}
    for tam in TAMANOS:
        m, inicios = _indicadora(n_bloques, tam // BLOQUE)
        ancho = min(tam // BLOQUE, n_bloques)
        columnas = {}
        for v in VISTAS:
            doc = np.asarray(conteos[v].sum(axis=0)).ravel()
            columnas[f"{v}_cos"], columnas[f"{v}_nd1"] = distancias_a_documento(m @ conteos[v], doc)
        n_o = m @ numero
        media = np.divide(m @ suma, n_o, out=np.full(len(n_o), media_doc), where=n_o > 0)
        columnas["long"] = np.abs(media - media_doc) / np.maximum(media + media_doc, 1)
        salida[tam] = {
            "tramos": np.column_stack([limites[inicios], fines_bloque[inicios + ancho - 1]]),
            "x": np.column_stack([columnas[n] for n in NOMBRES]).astype(np.float32),
        }
    return salida


def stamatatos(texto: str, largo=1000, paso=200) -> dict:
    """Función de cambio de estilo (Stamatatos, 2009): ventanas medidas en letras."""
    bajo = texto.lower()
    if len(bajo) != len(texto):  # unos pocos caracteres cambian de longitud al bajar a minúsculas
        bajo = "".join(c.lower()[0] for c in texto)
    codigos = np.frombuffer(bajo.encode("utf-32-le"), dtype=np.uint32).astype(np.int64)
    es_letra = np.fromiter((c.isalpha() for c in bajo), dtype=bool, count=len(bajo))
    letras = np.flatnonzero(es_letra)
    if len(letras) == 0 or len(codigos) < 3:
        return {"tramos": np.zeros((0, 2), dtype=int), "sc": np.zeros(0)}

    validos = es_letra[:-2] | es_letra[1:-1] | es_letra[2:]  # trigramas con alguna letra
    ids = (codigos[:-2] << 42) | (codigos[1:-1] << 21) | codigos[2:]
    posiciones = np.flatnonzero(validos)
    _, columnas = np.unique(ids[posiciones], return_inverse=True)

    n_pasos = max(-(-len(letras) // paso), 1)
    inicio_paso = letras[::paso]
    inicio_paso[0] = 0
    fila = np.searchsorted(inicio_paso, posiciones, side="right") - 1
    bloques = sparse.csr_matrix(
        (np.ones(len(fila), dtype=np.float32), (fila, columnas)),
        shape=(n_pasos, columnas.max() + 1),
    )
    ancho = min(largo // paso, n_pasos)
    inicios = np.arange(n_pasos - ancho + 1)
    filas = np.repeat(np.arange(len(inicios)), ancho)
    m = sparse.csr_matrix(
        (np.ones(len(filas)), (filas, (inicios[:, None] + np.arange(ancho)).ravel())),
        shape=(len(inicios), n_pasos),
    )
    _, sc = distancias_a_documento(m @ bloques, np.asarray(bloques.sum(axis=0)).ravel())
    fin_paso = np.append(inicio_paso[1:], len(texto))
    tramos = np.column_stack([inicio_paso[inicios], fin_paso[inicios + ancho - 1]])
    return {"tramos": tramos, "sc": sc}


def _mediana_a_referencias(cadenas: list[str]) -> np.ndarray:
    """Mediana de la distancia de cada oración a las demás (sin sí misma)."""
    n = len(cadenas)
    if n < 2:
        return np.zeros(n, dtype=np.float32)
    ref = np.unique(np.linspace(0, n - 1, min(n, MAX_REFERENCIAS)).round().astype(int))
    columna = np.full(n, -1)
    columna[ref] = np.arange(len(ref))
    salida = np.empty(n, dtype=np.float32)
    referencias = [cadenas[i] for i in ref]
    for i in range(0, n, 2000):
        d = process.cdist(
            cadenas[i : i + 2000],
            referencias,
            scorer=Levenshtein.normalized_distance,
            dtype=np.float32,
        )
        propia = columna[i : i + len(d)]
        con = np.flatnonzero(propia >= 0)  # filas que son referencia: excluirse a sí mismas
        sin = np.flatnonzero(propia < 0)
        bloque = np.empty(len(d), dtype=np.float32)
        if len(sin):
            bloque[sin] = np.median(d[sin], axis=1)
        if len(con):
            sub = d[con]
            sub[np.arange(len(con)), propia[con]] = np.inf  # queda al final al ordenar
            m = sub.shape[1] - 1
            k1, k2 = (m - 1) // 2, m // 2
            sub.partition((k1, k2), axis=1)
            bloque[con] = (sub[:, k1] + sub[:, k2]) / 2
        salida[i : i + len(d)] = bloque
    return salida


def _publicada(largos: np.ndarray) -> np.ndarray:
    """Con S = len(s) + len(t) la mediana es len(s) + mediana de las demás longitudes."""
    n = len(largos)
    if n < 2:
        return np.zeros(n, dtype=np.float32)
    orden = np.sort(largos)
    pos = np.searchsorted(orden, largos)  # posición de una copia propia, que se excluye
    k1, k2 = (n - 2) // 2, (n - 1) // 2
    m1 = orden[np.where(pos <= k1, k1 + 1, k1)]
    m2 = orden[np.where(pos <= k2, k2 + 1, k2)]
    return (largos + (m1 + m2) / 2).astype(np.float32)


def limitar_hilos() -> None:
    """Evita que cada proceso del grupo lance además varios hilos de álgebra lineal."""
    threadpool_limits(1)


def rasgos_documento(doc: DocumentoPlagio) -> dict:
    texto = doc.texto()
    base = {"id": doc.id, "casos": doc.casos, "autor": doc.autor, "largo": len(texto)}
    oraciones, tokens = analizar(texto)
    if not oraciones:
        vacio = {"tramos": np.zeros((0, 2), dtype=int), "x": np.zeros((0, len(NOMBRES)))}
        sin = {"tramos": np.zeros((0, 2), dtype=int)}
        return {
            **base,
            "ventanas": {t: vacio for t in TAMANOS},
            "stamatatos": {**sin, "sc": np.zeros(0)},
            "oraciones": {**sin, "corregida": np.zeros(0), "publicada": np.zeros(0)},
        }
    upos = [o[2] for o in oraciones]
    return {
        **base,
        "ventanas": _ventanas(texto, oraciones, tokens),
        "stamatatos": stamatatos(texto),
        "oraciones": {
            "tramos": np.array([(o[0], o[1]) for o in oraciones]),
            "corregida": _mediana_a_referencias(upos),
            "publicada": _publicada(np.array([len(u) for u in upos], dtype=np.float32)),
        },
    }
