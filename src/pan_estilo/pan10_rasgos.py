"""Rasgos de 04_pan_pc10_desarrollo.md por documento: los de PAN-11 más clases de trigramas,
estilometría y
señal de palabras. Cada documento se procesa de forma independiente."""

import re

import numpy as np
from scipy import sparse
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from .pan11_datos import DocumentoPlagio
from .pan11_rasgos import (
    _PALABRA,
    _VECTORIZADORES,
    BLOQUE,
    NOMBRES,
    TAMANOS,
    _indicadora,
    _ventanas,
    analizar,
    stamatatos,
)

N_CLASES = 5
ESTILO = (
    "largo_palabra",
    "largas",
    "funcionales",
    "mayusculas",
    "digitos",
    "puntuacion",
    "riqueza",
    "hapax",
)
_NO_LETRA = re.compile(r"[^a-z]")


def matriz_palabras(palabras: list[str]) -> sparse.csr_matrix:
    """Conteos bloque x palabra (solo a-z, como en Oberreuter et al.)."""
    vocabulario: dict[str, int] = {}
    filas, columnas = [], []
    for i, p in enumerate(palabras):
        limpia = _NO_LETRA.sub("", p.lower())
        if limpia:
            filas.append(i // BLOQUE)
            columnas.append(vocabulario.setdefault(limpia, len(vocabulario)))
    n_bloques = max(-(-len(palabras) // BLOQUE), 1)
    return sparse.csr_matrix(
        (np.ones(len(filas)), (filas, columnas)), shape=(n_bloques, max(len(vocabulario), 1))
    )


def senal_palabras(ventanas: sparse.csr_matrix, documento: np.ndarray) -> np.ndarray:
    """Media, sobre las palabras de cada ventana, de |F-f|/(F+f).

    F es la frecuencia en el documento y f en la ventana. Un valor bajo indica palabras que casi
    solo aparecen en la ventana.
    """
    v = ventanas.tocsr()
    n = v.shape[0]
    por_fila = np.diff(v.indptr)
    filas = np.repeat(np.arange(n), por_fila)
    total = documento[v.indices]
    termino = np.abs(total - v.data) / (total + v.data)
    suma = np.bincount(filas, termino, n)
    return np.divide(suma, por_fila, out=np.zeros(n), where=por_fila > 0)


def _clases_trigramas(ventanas: sparse.csr_matrix, documento: np.ndarray) -> np.ndarray:
    """Proporción de cada ventana en 5 clases de frecuencia del trigrama en el documento."""
    v = ventanas.tocsr()
    n = v.shape[0]
    filas = np.repeat(np.arange(n), np.diff(v.indptr))
    maximo = max(documento.max(), 1)
    clase = np.minimum(np.floor(np.log2(maximo / documento[v.indices])), N_CLASES - 1)
    tabla = np.bincount(filas * N_CLASES + clase.astype(int), v.data, n * N_CLASES).reshape(
        n, N_CLASES
    )
    return tabla / np.maximum(tabla.sum(axis=1, keepdims=True), 1)


def _conteos_estilo(palabras: list[str]) -> np.ndarray:
    """Conteos por bloque.

    Columnas: palabras, letras, largas, funcionales, mayúsculas, dígitos, signos y caracteres.
    """
    n_bloques = max(-(-len(palabras) // BLOQUE), 1)
    salida = np.zeros((n_bloques, 8))
    for i, p in enumerate(palabras):
        letras = sum(c.isalpha() for c in p)
        salida[i // BLOQUE] += (
            1,
            letras,
            letras >= 7,
            p.lower().strip(".,;:!?\"'()") in ENGLISH_STOP_WORDS,
            sum(c.isupper() for c in p),
            sum(c.isdigit() for c in p),
            sum(not c.isalnum() for c in p),
            len(p),
        )
    return salida


def rasgos_nuevos(texto: str) -> dict:
    """{tamaño: {clases, estilo, palabras}}, con las mismas ventanas que `_ventanas`."""
    encontradas = list(_PALABRA.finditer(texto))
    palabras = [m.group() for m in encontradas]
    n_bloques = max(-(-len(palabras) // BLOQUE), 1)
    inicios = [encontradas[i].start() for i in range(0, len(encontradas), BLOQUE)]
    crudo = [
        texto[a : (inicios[i + 1] if i + 1 < n_bloques else len(texto))]
        for i, a in enumerate(inicios)
    ]
    trigramas = _VECTORIZADORES["car"].transform(crudo)
    lexico = matriz_palabras(palabras)
    base = _conteos_estilo(palabras)
    f_trigramas = np.asarray(trigramas.sum(axis=0)).ravel()
    f_palabras = np.asarray(lexico.sum(axis=0)).ravel()
    salida = {}
    for tam in TAMANOS:
        m, _ = _indicadora(n_bloques, tam // BLOQUE)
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
        salida[tam] = {
            "clases": _clases_trigramas(m @ trigramas, f_trigramas).astype(np.float32),
            "estilo": estilo.astype(np.float32),
            "palabras": senal_palabras(w, f_palabras)[:, None].astype(np.float32),
        }
    return salida


def _vacio() -> dict:
    anchos = {"x": len(NOMBRES), "clases": N_CLASES, "estilo": len(ESTILO), "palabras": 1}
    ceros = {k: np.zeros((0, n), dtype=np.float32) for k, n in anchos.items()}
    return {"tramos": np.zeros((0, 2), dtype=int), **ceros}


def rasgos_documento(doc: DocumentoPlagio) -> dict:
    texto = doc.texto()
    base = {"id": doc.id, "casos": doc.casos, "autor": doc.autor, "largo": len(texto)}
    oraciones, tokens = analizar(texto)
    if not oraciones:
        return {**base, "ventanas": {t: _vacio() for t in TAMANOS}, "stamatatos": stamatatos(texto)}
    ventanas = _ventanas(texto, oraciones, tokens)
    for tam, extra in rasgos_nuevos(texto).items():
        ventanas[tam].update(extra)
    return {**base, "ventanas": ventanas, "stamatatos": stamatatos(texto)}
