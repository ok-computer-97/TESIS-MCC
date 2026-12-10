"""Medidas de PAN para detección de plagio: precisión, cobertura, granularidad y plagdet.

Implementación propia de las definiciones publicadas (Potthast et al., 2011, sección 1.2;
Potthast et al., 2010, «An Evaluation Framework for Plagiarism Detection»), restringida al
caso intrínseco (sin documento fuente). No es el script oficial, pero coincide con él
(cotejo en `scripts/evaluador_oficial.py`, enmienda 5 de 03_metodo_evaluado_y_enmiendas.md).

Un caso o una detección es un tramo (inicio, fin) en caracteres, con `fin` excluido.
`casos` y `detecciones` son listas paralelas: un elemento por documento.
"""

import math
from bisect import bisect_right

import numpy as np

Tramos = list[tuple[int, int]]


def unir(tramos: Tramos) -> Tramos:
    """Une los tramos que se solapan o se tocan; devuelve tramos disjuntos y ordenados."""
    unidos: Tramos = []
    for ini, fin in sorted(tramos):
        if unidos and ini <= unidos[-1][1]:
            if fin > unidos[-1][1]:
                unidos[-1] = (unidos[-1][0], fin)
        else:
            unidos.append((ini, fin))
    return unidos


def _cobertura(objetivo: Tramos, otros: Tramos) -> float:
    """Suma, sobre los tramos de `objetivo`, de la fracción cubierta por la unión de `otros`."""
    union = unir(otros)
    finales = [b for _, b in union]
    total = 0.0
    for ini, fin in objetivo:
        cubierto = 0
        for k in range(bisect_right(finales, ini), len(union)):
            a, b = union[k]
            if a >= fin:
                break
            cubierto += min(b, fin) - max(a, ini)
        total += cubierto / (fin - ini)
    return total


def conteos_documento(casos: Tramos, detecciones: Tramos) -> np.ndarray:
    """Sumas aditivas por documento; permiten agregar y hacer bootstrap sin recalcular.

    (suma de cobertura por caso, n.º casos, suma de precisión por detección,
     n.º detecciones, suma de detecciones sobre casos detectados, n.º casos detectados)
    """
    por_caso = [sum(a < f and b > i for a, b in detecciones) for i, f in casos]
    return np.array(
        [
            _cobertura(casos, detecciones),
            len(casos),
            _cobertura(detecciones, casos),
            len(detecciones),
            sum(por_caso),
            sum(n > 0 for n in por_caso),
        ],
        dtype=float,
    )


def medidas_de_conteos(suma: np.ndarray) -> dict[str, np.ndarray]:
    """Medidas macro-promediadas a partir de sumas de conteos [..., 6]."""
    cob, n_casos, pre, n_det, gran_suma, n_detectados = np.moveaxis(np.asarray(suma, float), -1, 0)

    def div(a, b, si_vacio):
        return np.divide(a, b, out=np.full_like(a, si_vacio), where=b > 0)

    ambos_vacios = (n_casos == 0) & (n_det == 0)
    cobertura = np.where(ambos_vacios, 1.0, div(cob, n_casos, 0.0))
    precision = np.where(ambos_vacios, 1.0, div(pre, n_det, 0.0))
    granularidad = div(gran_suma, n_detectados, 1.0)
    f1 = div(2 * precision * cobertura, precision + cobertura, 0.0)
    return {
        "plagdet": f1 / np.log2(1 + granularidad),
        "precision": precision,
        "recall": cobertura,
        "granularidad": granularidad,
    }


def evaluar(casos: list[Tramos], detecciones: list[Tramos]) -> dict[str, float]:
    suma = sum(conteos_documento(c, d) for c, d in zip(casos, detecciones, strict=True))
    return {k: float(v) for k, v in medidas_de_conteos(suma).items()}


def plagdet(f1: float, granularidad: float) -> float:
    return f1 / math.log2(1 + granularidad)
