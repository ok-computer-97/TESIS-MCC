"""Rasgos por configuración, probabilidades por ventana, posprocesado y elección
(04_pan_pc10_desarrollo.md)."""

import itertools

import numpy as np
from joblib import Parallel, delayed
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .pan11_medidas import conteos_documento, medidas_de_conteos, unir
from .pan11_rasgos import TAMANOS
from .pan11_sistemas import CUANTILES, etiquetas_ventana, z
from .supervisado import crear_modelo

MAX_VENTANAS = 400_000
SUAVIZADOS, HUECOS, MINIMOS = (1, 3, 5), (0, 2000, 10000), (0, 1500, 4000)
SIN_POSPROCESO = [(1, 0, 0)]
POSPROCESOS = list(itertools.product(SUAVIZADOS, HUECOS, MINIMOS))
COMPUERTAS = tuple(round(0.1 * i, 1) for i in range(8))
OBERREUTER = dict(tam=400, delta=0.075)


def pesos_documento(docs: list[dict]) -> np.ndarray:
    """Los documentos sin plagio pesan lo necesario para igualar a los que tienen."""
    con = np.array([bool(d["casos"]) for d in docs])
    peso = con.sum() / max((~con).sum(), 1)
    return np.where(con, 1.0, peso)


def rasgos(d: dict, base: int, grupos: tuple[str, ...]) -> np.ndarray:
    v = d["ventanas"][base]
    x = v["x"].astype(np.float32)
    columnas = [x, z(x), np.full((len(x), 1), np.log1p(len(x)), dtype=np.float32)]
    if "multi" in grupos:
        centros = v["tramos"].mean(axis=1)
        for tam in TAMANOS:
            if tam == base:
                continue
            otro = d["ventanas"][tam]
            c = otro["tramos"].mean(axis=1)  # crecientes
            i = np.clip(np.searchsorted(c, centros), 1, max(len(c) - 1, 1))
            i = i - (np.abs(centros - c[i - 1]) <= np.abs(c[np.minimum(i, len(c) - 1)] - centros))
            i = np.clip(i, 0, len(c) - 1)
            y = otro["x"].astype(np.float32)
            columnas += [y[i], z(y)[i]]
    for grupo in ("clases", "estilo", "palabras"):
        if grupo in grupos:
            y = v[grupo].astype(np.float32)
            columnas += [y, z(y)]
    return np.hstack(columnas)


def entrenar(docs: list[dict], pesos: np.ndarray, base: int, grupos, semilla: int):
    x = np.vstack([rasgos(d, base, grupos) for d in docs])
    y = np.concatenate([etiquetas_ventana(d, base) for d in docs])
    w = np.repeat(pesos, [len(d["ventanas"][base]["tramos"]) for d in docs])
    if len(y) > MAX_VENTANAS:
        filas = np.random.default_rng(semilla).choice(len(y), MAX_VENTANAS, replace=False)
        x, y, w = x[filas], y[filas], w[filas]
    return crear_modelo("gbm_ventanas", semilla).fit(x, y, sample_weight=w)


def predecir(modelo, docs: list[dict], base: int, grupos) -> list[np.ndarray]:
    salida = []
    for d in docs:
        if len(d["ventanas"][base]["tramos"]) == 0:  # documento sin texto analizable
            salida.append(np.zeros(0, dtype=np.float32))
            continue
        x = rasgos(d, base, grupos)
        salida.append(modelo.predict_proba(x)[:, 1].astype(np.float32))
    return salida


def probabilidades_cv(docs, pesos, pliegue, base, grupos, semilla) -> list[np.ndarray]:
    """Probabilidad de cada ventana con un modelo que no vio el documento."""
    salida: list = [None] * len(docs)
    for k in range(int(pliegue.max()) + 1):
        ent, prueba = np.flatnonzero(pliegue != k), np.flatnonzero(pliegue == k)
        modelo = entrenar([docs[i] for i in ent], pesos[ent], base, grupos, semilla + k)
        for i, p in zip(prueba, predecir(modelo, [docs[i] for i in prueba], base, grupos)):
            salida[i] = p
    return salida


def resumen_documento(p: np.ndarray) -> list[float]:
    if len(p) == 0:
        return [0.0] * 8
    return [
        p.max(),
        np.quantile(p, 0.95),
        np.quantile(p, 0.75),
        p.mean(),
        p.std(),
        (p > 0.3).mean(),
        (p > 0.5).mean(),
        np.log1p(len(p)),
    ]


def entrenar_compuerta(probs, docs, pesos):
    """Segundo clasificador: ¿tiene plagio el documento?"""
    x = np.array([resumen_documento(p) for p in probs])
    y = np.array([bool(d["casos"]) for d in docs])
    modelo = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
    return modelo.fit(x, y, logisticregression__sample_weight=pesos)


def aplicar_compuerta(modelo, probs) -> np.ndarray:
    return modelo.predict_proba(np.array([resumen_documento(p) for p in probs]))[:, 1]


def compuerta_cv(probs, docs, pesos, pliegue) -> np.ndarray:
    salida = np.zeros(len(docs))
    for k in range(int(pliegue.max()) + 1):
        ent, prueba = np.flatnonzero(pliegue != k), np.flatnonzero(pliegue == k)
        m = entrenar_compuerta([probs[i] for i in ent], [docs[i] for i in ent], pesos[ent])
        salida[prueba] = aplicar_compuerta(m, [probs[i] for i in prueba])
    return salida


def suavizar(p: np.ndarray, ancho: int) -> np.ndarray:
    """Media móvil; en los extremos promedia solo las ventanas existentes."""
    if ancho <= 1 or len(p) < ancho:
        return p
    nucleo = np.ones(ancho)
    centro = slice((ancho - 1) // 2, (ancho - 1) // 2 + len(p))
    return np.convolve(p, nucleo)[centro] / np.convolve(np.ones(len(p)), nucleo)[centro]


def posprocesar(tramos, marcadas, hueco: int, minimo: int) -> list[tuple[int, int]]:
    """Une ventanas marcadas, salva huecos de hasta `hueco` y descarta tramos cortos."""
    if not marcadas.any():
        return []
    salida: list[tuple[int, int]] = []
    for a, b in unir([(int(a), int(b)) for a, b in tramos[marcadas]]):
        if salida and a - salida[-1][1] <= hueco:
            salida[-1] = (salida[-1][0], b)
        else:
            salida.append((a, b))
    return [(a, b) for a, b in salida if b - a >= minimo]


def umbrales(probs: list[np.ndarray]) -> np.ndarray:
    return np.unique(np.quantile(np.concatenate(probs), CUANTILES))


def _matriz(tramos, probs, casos, rejilla, posproceso) -> np.ndarray:
    ancho, hueco, minimo = posproceso
    salida = np.zeros((len(rejilla), len(casos), 6), dtype=np.float32)
    for i, (t, p, c) in enumerate(zip(tramos, probs, casos, strict=True)):
        s = suavizar(p, ancho)
        vacio = conteos_documento(c, [])
        for j, u in enumerate(rejilla):
            m = s > u
            salida[j, i] = (
                conteos_documento(c, posprocesar(t, m, hueco, minimo)) if m.any() else vacio
            )
    return salida


def matrices(docs, probs, base, posprocesos, procesos):
    """Umbrales y una matriz [umbral, documento, 6] por posprocesado."""
    tramos = [d["ventanas"][base]["tramos"] for d in docs]
    casos = [d["casos"] for d in docs]
    # La rejilla sale de las probabilidades sin suavizar y no usa etiquetas
    rejilla = umbrales(probs)
    salida = Parallel(n_jobs=procesos)(
        delayed(_matriz)(tramos, probs, casos, rejilla, pp) for pp in posprocesos
    )
    return rejilla, salida


def vacios(docs) -> np.ndarray:
    return np.array([conteos_documento(d["casos"], []) for d in docs], dtype=np.float32)


def elegir(mats, sin_nada, p_doc, compuertas, indices, pesos):
    """(plagdet, posprocesado, umbral, compuerta) óptimos sobre los documentos indicados."""
    mejor = (-1.0, 0, 0, 0.0)
    w = pesos[indices][:, None]
    for g in compuertas:
        pasa = (p_doc[indices] >= g)[:, None]
        for a, m in enumerate(mats):
            c = np.where(pasa[None], m[:, indices], sin_nada[indices][None])
            valores = medidas_de_conteos((c * w[None]).sum(axis=1, dtype=np.float64))["plagdet"]
            j = int(np.argmax(valores))
            if valores[j] > mejor[0]:
                mejor = (float(valores[j]), a, j, g)
    return mejor


def conteos_elegidos(mats, sin_nada, p_doc, eleccion, indices) -> np.ndarray:
    _, a, j, g = eleccion
    return np.where((p_doc[indices] >= g)[:, None], mats[a][j, indices], sin_nada[indices])


def replica_oberreuter(docs: list[dict]) -> list[list[tuple[int, int]]]:
    salida = []
    for d in docs:
        v = d["ventanas"][OBERREUTER["tam"]]
        s = v["palabras"][:, 0]
        if len(s) == 0:
            salida.append([])
            continue
        marcadas = s < s.mean() - OBERREUTER["delta"]
        salida.append(posprocesar(v["tramos"], marcadas, 0, 0))
    return salida
