"""C6 de la enmienda 5 (03_metodo_evaluado_y_enmiendas.md): perfil del documento sin la ventana
(leave-window-out).

Repite `pan11_rasgos._ventanas` y `pan10_rasgos.rasgos_nuevos` para una ventana de 400 palabras,
con una opción: `sin_ventana=True` compara cada ventana con el documento menos la propia ventana.
Con `sin_ventana=False` reproduce exactamente los rasgos actuales (lo comprueba
`tests/test_controles.py`). Los módulos originales no se tocan, para no cambiar las huellas de los
rasgos ya calculados.
"""

import time

import numpy as np
from scipy import sparse

from . import pan10_rasgos, pan11_rasgos
from .analisis_v2 import resumir_tokens
from .es_rasgos import activar  # noqa: F401 (inicializador de los procesos)
from .pan11_datos import DocumentoPlagio

TAM = 400


def distancias(ventanas: sparse.csr_matrix, documento: np.ndarray, sin_ventana: bool):
    """(coseno, nd1) de cada fila frente al documento, o frente al documento menos la fila."""
    if not sin_ventana:
        return pan11_rasgos.distancias_a_documento(ventanas, documento)
    v = ventanas.tocsr().astype(np.float64)
    v.eliminate_zeros()
    n = v.shape[0]
    filas = np.repeat(np.arange(n), np.diff(v.indptr))
    total_v = np.bincount(filas, v.data, n)
    resto_total = documento.sum() - total_v
    resto = documento[v.indices] - v.data  # D - w en las columnas de la ventana
    f_a = v.data / total_v[filas]
    f_b = np.divide(
        resto, resto_total[filas], out=np.zeros_like(resto), where=resto_total[filas] > 0
    )

    punto_wd = np.bincount(filas, v.data * documento[v.indices], n)
    w2 = np.bincount(filas, v.data**2, n)
    punto = punto_wd - w2  # w · (D - w)
    norma_r = np.sqrt(np.maximum(documento @ documento - 2 * punto_wd + w2, 0))
    norma = np.sqrt(w2) * norma_r
    coseno = 1 - np.divide(punto, norma, out=np.ones(n), where=norma > 0)

    termino = (2 * (f_a - f_b) / (f_a + f_b)) ** 2
    n_rasgos = np.diff(v.indptr)
    nd1 = np.divide(
        np.bincount(filas, termino, n), 4 * n_rasgos, out=np.zeros(n), where=n_rasgos > 0
    )
    vacia = resto_total <= 0  # la ventana es todo el documento
    coseno[vacia], nd1[vacia] = np.nan, np.nan
    return coseno, nd1


def ventanas_x(texto: str, oraciones, tokens, sin_ventana: bool) -> dict:
    """Como `pan11_rasgos._ventanas`, solo para la ventana de 400 palabras."""
    p11 = pan11_rasgos
    palabras = np.array([(m.start(), m.end()) for m in p11._PALABRA.finditer(texto)])
    n_bloques = max(-(-len(palabras) // p11.BLOQUE), 1)
    limites = palabras[:: p11.BLOQUE, 0]
    fines_bloque = np.append(palabras[p11.BLOQUE - 1 :: p11.BLOQUE, 1], palabras[-1, 1])[:n_bloques]

    def bloque_de(posiciones):
        return np.clip(np.searchsorted(limites, posiciones, side="right") - 1, 0, n_bloques - 1)

    crudo = [
        texto[limites[i] : (limites[i + 1] if i + 1 < n_bloques else len(texto))]
        for i in range(n_bloques)
    ]
    por_bloque = [[] for _ in range(n_bloques)]
    for (_, textual, pos), b in zip(tokens, bloque_de([t[0] for t in tokens])):
        por_bloque[b].append((textual, pos))

    class _Token:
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
    conteos = {v: p11._VECTORIZADORES[v].transform(cadenas[v]) for v in p11.VISTAS}

    b_oracion = bloque_de([o[0] for o in oraciones])
    suma = np.bincount(b_oracion, [len(o[2]) for o in oraciones], n_bloques)
    numero = np.bincount(b_oracion, minlength=n_bloques).astype(float)
    media_doc = suma.sum() / max(numero.sum(), 1)

    m, inicios = p11._indicadora(n_bloques, TAM // p11.BLOQUE)
    ancho = min(TAM // p11.BLOQUE, n_bloques)
    columnas = {}
    for v in p11.VISTAS:
        doc = np.asarray(conteos[v].sum(axis=0)).ravel()
        columnas[f"{v}_cos"], columnas[f"{v}_nd1"] = distancias(m @ conteos[v], doc, sin_ventana)
    s_v, n_o = m @ suma, m @ numero
    media = np.divide(s_v, n_o, out=np.full(len(n_o), media_doc), where=n_o > 0)
    if sin_ventana:
        n_resto = numero.sum() - n_o
        referencia = np.divide(
            suma.sum() - s_v, n_resto, out=np.full(len(n_o), np.nan), where=n_resto > 0
        )
    else:
        referencia = media_doc
    columnas["long"] = np.abs(media - referencia) / np.maximum(media + referencia, 1)
    return {
        "tramos": np.column_stack([limites[inicios], fines_bloque[inicios + ancho - 1]]),
        "x": np.column_stack([columnas[n] for n in p11.NOMBRES]).astype(np.float32),
    }


def _clases(ventanas: sparse.csr_matrix, documento: np.ndarray, sin_ventana: bool):
    if not sin_ventana:
        return pan10_rasgos._clases_trigramas(ventanas, documento)
    v = ventanas.tocsr()
    n, k = v.shape[0], pan10_rasgos.N_CLASES
    salida = np.zeros((n, k))
    documento = documento.astype(np.float64)
    # Máximo de D - w: o una columna fuera de la ventana (la mayor de D que no esté en ella)
    # o una de la ventana. Una ventana tiene menos columnas distintas que `mayores`.
    mayores = np.argsort(-documento, kind="stable")[: 2 * TAM * 10]
    for i in range(n):
        a, b = v.indptr[i], v.indptr[i + 1]
        cols, vals = v.indices[a:b], v.data[a:b]
        r = documento[cols] - vals
        fuera = mayores[~np.isin(mayores, cols)]
        maximo = max(documento[fuera[0]] if len(fuera) else 0.0, r.max(initial=0.0), 1.0)
        clase = np.full(len(cols), k - 1, dtype=float)  # solo en la ventana: la más rara
        hay = r > 0
        clase[hay] = np.minimum(np.floor(np.log2(maximo / r[hay])), k - 1)
        salida[i] = np.bincount(clase.astype(int), vals, k)
    return salida / np.maximum(salida.sum(axis=1, keepdims=True), 1)


def _senal_palabras(ventanas: sparse.csr_matrix, documento: np.ndarray, sin_ventana: bool):
    if not sin_ventana:
        return pan10_rasgos.senal_palabras(ventanas, documento)
    v = ventanas.tocsr()
    n = v.shape[0]
    por_fila = np.diff(v.indptr)
    filas = np.repeat(np.arange(n), por_fila)
    resto = documento[v.indices] - v.data
    termino = np.abs(resto - v.data) / (resto + v.data)
    suma = np.bincount(filas, termino, n)
    return np.divide(suma, por_fila, out=np.zeros(n), where=por_fila > 0)


def nuevos(texto: str, sin_ventana: bool) -> dict:
    """Como `pan10_rasgos.rasgos_nuevos`, solo para la ventana de 400 palabras."""
    p10 = pan10_rasgos
    encontradas = list(p10._PALABRA.finditer(texto))
    palabras = [x.group() for x in encontradas]
    n_bloques = max(-(-len(palabras) // p10.BLOQUE), 1)
    inicios = [encontradas[i].start() for i in range(0, len(encontradas), p10.BLOQUE)]
    crudo = [
        texto[a : (inicios[i + 1] if i + 1 < n_bloques else len(texto))]
        for i, a in enumerate(inicios)
    ]
    trigramas = p10._VECTORIZADORES["car"].transform(crudo)
    lexico = p10.matriz_palabras(palabras)
    base = p10._conteos_estilo(palabras)
    f_trigramas = np.asarray(trigramas.sum(axis=0)).ravel()
    f_palabras = np.asarray(lexico.sum(axis=0)).ravel()
    m, _ = p10._indicadora(n_bloques, TAM // p10.BLOQUE)
    s = m @ base
    n, letras, largas, func, mayus, digitos, signos, caracteres = s.T
    w = (m @ lexico).tocsr()
    total = np.maximum(np.asarray(w.sum(axis=1)).ravel(), 1)
    distintas = np.diff(w.indptr)
    unicas = np.asarray((w == 1).sum(axis=1)).ravel()
    estilo = np.column_stack(
        [
            letras / np.maximum(n, 1),
            largas / np.maximum(n, 1),
            func / np.maximum(n, 1),
            mayus / np.maximum(letras, 1),
            digitos / np.maximum(caracteres, 1),
            signos / np.maximum(caracteres, 1),
            distintas / total,
            unicas / total,
        ]
    )
    return {
        "clases": _clases(m @ trigramas, f_trigramas, sin_ventana).astype(np.float32),
        "estilo": estilo.astype(np.float32),
        "palabras": _senal_palabras(w, f_palabras, sin_ventana)[:, None].astype(np.float32),
    }


def rasgos_ambos(doc: DocumentoPlagio) -> dict:
    """Rasgos de la ventana de 400 con el perfil actual y sin la ventana, con sus tiempos.

    Requiere `es_rasgos.activar` en el proceso.
    """
    texto = doc.texto()
    t0 = time.perf_counter()
    oraciones, tokens = pan11_rasgos.analizar(texto)
    t1 = time.perf_counter()
    salida = {"id": doc.id, "casos": doc.casos, "largo": len(texto), "tiempos": {"spacy": t1 - t0}}
    for nombre, sin in (("actual", False), ("sin_ventana", True)):
        inicio = time.perf_counter()
        v = ventanas_x(texto, oraciones, tokens, sin)
        v.update(nuevos(texto, sin))
        salida[nombre] = v
        salida["tiempos"][nombre] = time.perf_counter() - inicio
    return salida
