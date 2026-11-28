"""De puntuaciones por ventana (u oración) a detecciones, y su evaluación."""

import itertools

import numpy as np

from .pan11_medidas import conteos_documento, medidas_de_conteos, unir
from .pan11_rasgos import NOMBRES, TAMANOS, VISTAS

CONJUNTOS = {
    "car": ("car",),
    "car+func+punt": ("car", "func", "punt"),
    "car+pos+func+punt": ("car", "pos", "func", "punt"),
    "car+pos+func+punt+mascara": ("car", "pos", "func", "punt", "mascara"),
    "todas": (*VISTAS, "long"),
}
K_DOCUMENTO = np.arange(-0.5, 5.01, 0.25)
CUANTILES = np.concatenate(
    [np.linspace(0.30, 0.80, 11), np.linspace(0.82, 0.98, 17), np.linspace(0.983, 0.999, 9)]
)
STAMATATOS = dict(t1=0.02, t2=1500, a=2.0)


def z(x: np.ndarray) -> np.ndarray:
    """Puntaje z por columna dentro del documento (desviación nula -> 0)."""
    if len(x) == 0:
        return x
    d = x.std(axis=0)
    return np.divide(x - x.mean(axis=0), d, out=np.zeros_like(x), where=d > 1e-9)


def detecciones(tramos: np.ndarray, marcadas: np.ndarray) -> list[tuple[int, int]]:
    if not marcadas.any():
        return []
    return unir([(int(a), int(b)) for a, b in tramos[marcadas]])


def aplicar(sistema: list[tuple], regla: str, umbral: float) -> list[list[tuple[int, int]]]:
    """`sistema` = [(tramos, puntuación)] por documento."""
    salida = []
    for tramos, s in sistema:
        if regla == "documento":
            s = z(s)
        salida.append(detecciones(tramos, s > umbral))
    return salida


def conteos(casos: list, dets: list) -> np.ndarray:
    return np.array([conteos_documento(c, d) for c, d in zip(casos, dets, strict=True)])


def rejilla_umbrales(sistema: list[tuple], regla: str) -> np.ndarray:
    """Candidatos sin usar etiquetas: k fijos, o cuantiles de las puntuaciones."""
    if regla == "documento":
        return K_DOCUMENTO
    return np.unique(np.quantile(np.concatenate([s for _, s in sistema]), CUANTILES))


def matriz_conteos(sistema: list[tuple], casos: list, regla: str) -> tuple[np.ndarray, np.ndarray]:
    """(umbrales, conteos[umbral, documento, 6]). Los conteos son aditivos: elegir un umbral
    para cualquier subconjunto de documentos es sumar y tomar el máximo."""
    rejilla = rejilla_umbrales(sistema, regla)
    salida = np.zeros((len(rejilla), len(casos), 6), dtype=np.float32)
    for i, ((tramos, s), c) in enumerate(zip(sistema, casos, strict=True)):
        if regla == "documento":
            s = z(s)
        vacio = conteos_documento(c, [])
        for j, u in enumerate(rejilla):
            m = s > u
            salida[j, i] = conteos_documento(c, detecciones(tramos, m)) if m.any() else vacio
    return rejilla, salida


def mejor_umbral(matriz: np.ndarray, documentos: np.ndarray) -> tuple[int, float]:
    """(índice del umbral, plagdet) óptimo sobre los documentos indicados."""
    suma = matriz[:, documentos].sum(axis=1, dtype=np.float64)
    valores = medidas_de_conteos(suma)["plagdet"]
    j = int(np.argmax(valores))
    return j, float(valores[j])


def puntuacion_fronteras(docs: list[dict], tam: int, dist: str, conjunto: str, fusion: str):
    columnas = [
        NOMBRES.index("long" if v == "long" else f"{v}_{dist}") for v in CONJUNTOS[conjunto]
    ]
    salida = []
    for d in docs:
        v = d["ventanas"][tam]
        x = v["x"][:, columnas].astype(np.float64)
        if fusion == "media_z":
            x = z(x)
        salida.append((v["tramos"], x.mean(axis=1)))
    return salida


def sistema_oraciones(docs: list[dict], version: str):
    return [(d["oraciones"]["tramos"], d["oraciones"][version].astype(np.float64)) for d in docs]


def sistema_oraciones_unidas(docs: list[dict], version: str):
    """Como `sistema_oraciones`, pero cada oración llega hasta el inicio de la siguiente, de modo
    que dos oraciones marcadas seguidas forman una sola detección (corrección posterior)."""
    salida = []
    for tramos, s in sistema_oraciones(docs, version):
        tramos = tramos.copy()
        if len(tramos) > 1:
            tramos[:-1, 1] = np.maximum(tramos[:-1, 1], tramos[1:, 0])
        salida.append((tramos, s))
    return salida


def sistema_longitud(docs: list[dict], tam: int):
    j = NOMBRES.index("long")
    return [(d["ventanas"][tam]["tramos"], d["ventanas"][tam]["x"][:, j]) for d in docs]


def rejilla_no_supervisada() -> dict[str, list[tuple]]:
    """familia -> [(nombre de variante, constructor, regla)]."""
    reglas = ("global", "documento")
    propuesta = [
        (f"{t}|{d}|{c}|{f}|{r}", (puntuacion_fronteras, t, d, c, f), r)
        for t, d, c, f, r in itertools.product(
            TAMANOS, ("cos", "nd1"), CONJUNTOS, ("media", "media_z"), reglas
        )
    ]
    return {
        "propuesta": propuesta,
        "longitud": [
            (f"{t}|{r}", (sistema_longitud, t), r) for t, r in itertools.product(TAMANOS, reglas)
        ],
        "tesis_corregida": [(r, (sistema_oraciones, "corregida"), r) for r in reglas],
        "tesis_publicada": [(r, (sistema_oraciones, "publicada"), r) for r in reglas],
    }


def detector_stamatatos(docs: list[dict]) -> list[list[tuple[int, int]]]:
    p, salida = STAMATATOS, []
    for d in docs:
        tramos, sc = d["stamatatos"]["tramos"], d["stamatatos"]["sc"]
        if len(sc) == 0 or sc.std() < p["t1"]:  # criterio de documento sin plagio
            salida.append([])
            continue
        resto = sc[sc <= sc.mean() + sc.std()]
        marcadas = (sc > resto.mean() + p["a"] * resto.std()) & (
            tramos[:, 1] - tramos[:, 0] < p["t2"]
        )
        salida.append(detecciones(tramos, marcadas))
    return salida


def marcar_todo(docs: list[dict]) -> list:
    return [[(0, d["largo"])] for d in docs]


def marcar_al_azar(docs: list[dict], semilla: int, proporcion: float = 0.06) -> list:
    rng = np.random.default_rng(semilla)
    salida = []
    for d in docs:
        tramos = d["ventanas"][200]["tramos"]
        salida.append(detecciones(tramos, rng.random(len(tramos)) < proporcion))
    return salida


# ---------------------------------------------------------------- supervisado


def rasgos_supervisados(d: dict, tam: int) -> np.ndarray:
    x = d["ventanas"][tam]["x"].astype(np.float32)
    n = np.full((len(x), 1), np.log1p(len(x)), dtype=np.float32)
    return np.hstack([x, z(x), n])


def etiquetas_ventana(d: dict, tam: int) -> np.ndarray:
    """1 si más de la mitad de los caracteres de la ventana pertenecen a un caso."""
    tramos = d["ventanas"][tam]["tramos"]
    casos = unir(d["casos"])
    y = np.zeros(len(tramos), dtype=np.int8)
    for i, (a, b) in enumerate(tramos):
        dentro = sum(max(0, min(b, f) - max(a, ini)) for ini, f in casos)
        y[i] = dentro > (b - a) / 2
    return y


def matriz(docs: list[dict], tam: int) -> tuple[np.ndarray, np.ndarray]:
    return (
        np.vstack([rasgos_supervisados(d, tam) for d in docs]),
        np.concatenate([etiquetas_ventana(d, tam) for d in docs]),
    )


def predecir(modelo, docs: list[dict], tam: int):
    """Sistema [(tramos, probabilidad)] a partir de un modelo entrenado."""
    cortes = np.cumsum([len(d["ventanas"][tam]["tramos"]) for d in docs])[:-1]
    x = np.vstack([rasgos_supervisados(d, tam) for d in docs])
    p = modelo.predict_proba(x)[:, 1]
    return [(d["ventanas"][tam]["tramos"], s) for d, s in zip(docs, np.split(p, cortes))]
