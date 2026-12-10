"""Propuesta: fronteras de estilo por ventanas, multi-vista y calibradas por documento.

Ver 06_pan26_propuesta_ventanas.md. Todo es no supervisado por documento; las etiquetas solo se
usan (en la
partición de ajuste) para elegir el umbral y la variante.
"""

import itertools

import numpy as np
import pandas as pd
from rapidfuzz.distance import Levenshtein
from scipy import sparse
from sklearn.cluster import AgglomerativeClustering
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, CountVectorizer, HashingVectorizer
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import normalize

from .datos import Documento

VENTANAS = (1, 2, 3)
CONJUNTOS_VISTAS = {
    "car": ("car",),
    "car+pos": ("car", "pos"),
    "car+pos+func+punt": ("car", "pos", "func", "punt"),
    "todas": ("car", "pos", "func", "punt", "long", "lev"),
}
_PUNTUACION = list(",.;:!?\"'“”‘’()-—…*")


def vistas_por_oracion(textos: list[str], pos: list[str]) -> dict[str, sparse.csr_matrix]:
    """Matrices de CONTEOS (oración x rasgo). Sin estado ajustado: no hay fuga."""
    comun = dict(alternate_sign=False, norm=None)
    return {
        "car": HashingVectorizer(
            analyzer="char", ngram_range=(3, 3), n_features=2**18, **comun
        ).transform(textos),
        "pos": HashingVectorizer(
            analyzer="char", ngram_range=(1, 2), lowercase=False, n_features=2**10, **comun
        ).transform(pos),
        "func": CountVectorizer(
            vocabulary=sorted(ENGLISH_STOP_WORDS), token_pattern=r"(?u)\b\w+\b"
        ).transform(textos),
        "punt": CountVectorizer(analyzer="char", vocabulary=_PUNTUACION, lowercase=False).transform(
            textos
        ),
    }


def matrices_de_ventana(tamanos: np.ndarray, w: int) -> tuple[sparse.csr_matrix, sparse.csr_matrix]:
    """Matrices indicadoras (par x oración) de las w oraciones a cada lado de cada frontera.

    Las ventanas se recortan en los bordes y nunca cruzan de un documento a otro.
    """
    inicios = np.concatenate([[0], np.cumsum(tamanos)[:-1]])
    pares = tamanos - 1
    ini = np.repeat(inicios, pares)
    fin = np.repeat(inicios + tamanos, pares)  # exclusivo
    izq = ini + np.arange(pares.sum()) - np.repeat(np.cumsum(pares) - pares, pares)
    n_par, n_ora = len(izq), int(tamanos.sum())

    def indicadora(primera, ultima_excl):
        largo = ultima_excl - primera
        filas = np.repeat(np.arange(n_par), largo)
        desplaz = np.arange(largo.sum()) - np.repeat(np.cumsum(largo) - largo, largo)
        columnas = np.repeat(primera, largo) + desplaz
        datos = np.ones(len(filas), dtype=np.float32)
        return sparse.csr_matrix((datos, (filas, columnas)), shape=(n_par, n_ora))

    return (
        indicadora(np.maximum(izq - w + 1, ini), izq + 1),
        indicadora(izq + 1, np.minimum(izq + 1 + w, fin)),
    )


def distancias_de_frontera(docs: list[Documento], pos_docs: list[list[str]]) -> pd.DataFrame:
    """Una columna `<vista>_w<w>` por cada vista y tamaño de ventana."""
    textos = [o for d in docs for o in d.oraciones]
    pos = [p for doc in pos_docs for p in doc]
    tamanos = np.array([len(d.oraciones) for d in docs])
    vistas = vistas_por_oracion(textos, pos)
    largos = np.array([len(p) for p in pos], dtype=np.float32)

    columnas = {}
    for w in VENTANAS:
        izq, der = matrices_de_ventana(tamanos, w)
        for nombre, x in vistas.items():
            a, b = normalize(izq @ x), normalize(der @ x)
            similitud = np.asarray(a.multiply(b).sum(axis=1)).ravel()
            columnas[f"{nombre}_w{w}"] = 1.0 - similitud

        media_i = (izq @ largos) / np.asarray(izq.sum(axis=1)).ravel()
        media_d = (der @ largos) / np.asarray(der.sum(axis=1)).ravel()
        columnas[f"long_w{w}"] = np.abs(media_i - media_d) / np.maximum(media_i + media_d, 1)

        columnas[f"lev_w{w}"] = np.fromiter(
            (
                Levenshtein.normalized_distance("".join(pos[a:b]), "".join(pos[c:d]))
                for a, b, c, d in zip(*_limites(izq), *_limites(der))
            ),
            dtype=np.float32,
            count=izq.shape[0],
        )
    return pd.DataFrame(columnas, dtype=np.float32)


def _limites(indicadora: sparse.csr_matrix) -> tuple[list[int], list[int]]:
    """(primera, última+1) de cada fila; las columnas de una ventana son contiguas."""
    indicadora.sort_indices()
    primeras = indicadora.indices[indicadora.indptr[:-1]]
    ultimas = indicadora.indices[indicadora.indptr[1:] - 1] + 1
    return primeras.tolist(), ultimas.tolist()


def percentil_por_documento(distancias: pd.DataFrame, id_doc: np.ndarray) -> pd.DataFrame:
    """Posición relativa (0-1] de cada frontera entre las fronteras de su propio documento."""
    return distancias.groupby(id_doc).rank(pct=True).astype(np.float32)


def solo_picos(x: np.ndarray, id_doc: np.ndarray) -> np.ndarray:
    """Hunde las fronteras que no son máximo local para que ningún umbral razonable las marque."""
    previo = np.concatenate([[-np.inf], x[:-1]])
    siguiente = np.concatenate([x[1:], [-np.inf]])
    previo[np.concatenate([[True], id_doc[1:] != id_doc[:-1]])] = -np.inf
    siguiente[np.concatenate([id_doc[1:] != id_doc[:-1], [True]])] = -np.inf
    es_pico = (x >= previo) & (x >= siguiente)
    return np.where(es_pico, x, x - 1.0)  # las distancias están en [0, 1]


def variantes(distancias: pd.DataFrame, id_doc: np.ndarray):
    """Genera (nombre, factores, puntuación) para toda la rejilla de fronteras."""
    bases = {"cruda": distancias, "percentil": percentil_por_documento(distancias, id_doc)}
    escalas = {"w1": (1,), "w2": (2,), "w3": (3,), "multi": VENTANAS}
    for (norma, tabla), (conj, vistas), (esc, ws), pico in itertools.product(
        bases.items(), CONJUNTOS_VISTAS.items(), escalas.items(), (False, True)
    ):
        columnas = [f"{v}_w{w}" for v in vistas for w in ws]
        x = tabla[columnas].to_numpy().mean(axis=1)
        if pico:
            x = solo_picos(x, id_doc)
        nombre = f"{conj}|{esc}|{norma}{'|picos' if pico else ''}"
        factores = {"vistas": conj, "ventana": esc, "norma": norma, "picos": pico}
        yield nombre, factores, x


def fronteras_por_agrupamiento(
    docs: list[Documento], pos_docs: list[list[str]], w: int
) -> np.ndarray:
    """Agrupa las oraciones (suavizadas con sus vecinas) y marca frontera si cambia el grupo."""
    textos = [o for d in docs for o in d.oraciones]
    pos = [p for doc in pos_docs for p in doc]
    vistas = vistas_por_oracion(textos, pos)
    x = sparse.hstack([normalize(v) for v in vistas.values()]).tocsr()

    salida, inicio = [], 0
    for d in docs:
        n = len(d.oraciones)
        bloque = x[inicio : inicio + n]
        inicio += n
        etiquetas = np.zeros(n, dtype=int)
        if n >= 4:
            radio = w - 1
            suave = sparse.diags(
                [np.ones(n - abs(k)) for k in range(-radio, radio + 1) if abs(k) < n],
                [k for k in range(-radio, radio + 1) if abs(k) < n],
            )
            denso = normalize(suave @ bloque).toarray()
            denso = denso[:, denso.any(axis=0)]
            distancia = np.clip(1 - denso @ denso.T, 0, 2)
            np.fill_diagonal(distancia, 0)
            mejor = -np.inf
            for k in range(2, min(4, n - 1) + 1):
                candidato = AgglomerativeClustering(
                    n_clusters=k, metric="precomputed", linkage="average"
                ).fit_predict(distancia)
                silueta = silhouette_score(distancia, candidato, metric="precomputed")
                if silueta > mejor:
                    mejor, etiquetas = silueta, candidato
        salida.append((np.diff(etiquetas) != 0).astype(np.float32))
    return np.concatenate(salida)
