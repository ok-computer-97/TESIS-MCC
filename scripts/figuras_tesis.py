"""Figuras de la tesis a partir de resultados registrados (sin texto de tesis ni nombres).

Uso: uv run python scripts/figuras_tesis.py <carpeta de destino>
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
FINAL = RAIZ / "experimentos" / "20261129-151648-es-propuesta-final"
CURVA = RAIZ / "experimentos" / "20261129-115844-es-curva-aprendizaje"
NOMBRES = {
    "propuesta": "Método propuesto",
    "propuesta_sin_gramatical": "Método propuesto sin rasgos POS",
    "estilo_palabras (reentrenado)": "Primera versión (PAN-PC-10), reentrenada",
    "oberreuter_replica": "Réplica Oberreuter et al. (2011)",
    "propuesta (adaptación)": "Distancias por ventana",
    "estilo_palabras (congelado)": "Primera versión, sin ajuste",
    "stamatatos_2009": "Stamatatos (2009)",
    "marcar_todo": "Marcar todo",
    "marcar_al_azar": "Marcar al azar",
    "tesis_corregida_unida": "Variante por oración (mejor)",
}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})


def barras(destino: Path) -> None:
    r = pd.read_csv(FINAL / "resultados.csv")
    r = r[(r.variante == "mismo_tema") & r.metodo.isin(NOMBRES)].sort_values("valor")
    fig, ax = plt.subplots(figsize=(7, 4.2))
    colores = ["#2a6f97" if m.startswith("propuesta") and "(" not in m else "#9aa5b1"
               for m in r.metodo]  # fmt: skip
    ax.barh([NOMBRES[m] for m in r.metodo], r.valor, color=colores,
            xerr=[r.valor - r.ic95_inf, r.ic95_sup - r.valor], capsize=2)  # fmt: skip
    for y, (v, sup) in enumerate(zip(r.valor, r.ic95_sup)):
        ax.text(sup + 0.01, y, f"{v:.3f}", va="center", fontsize=9)
    ax.set_xlabel("plagdet (IC 95 % por bootstrap de documentos)")
    ax.set_xlim(0, 0.55)
    fig.tight_layout()
    fig.savefig(destino / "fig_resultados_prueba.png", dpi=200)


def longitud(destino: Path) -> None:
    c = pd.read_csv(FINAL / "casos.csv")
    c = c[(c.variante == "mismo_tema") & c.metodo.isin(
        ["propuesta", "stamatatos_2009", "oberreuter_replica"])]  # fmt: skip
    orden = ["corto", "medio", "largo"]
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    ancho = 0.26
    for i, (m, g) in enumerate(c.groupby("metodo", sort=False)):
        g = g.set_index("caso").loc[orden]
        ax.bar([k + (i - 1) * ancho for k in range(3)], g.casos_tocados * 100, ancho,
               label=NOMBRES[m])  # fmt: skip
    n = c[c.metodo == "propuesta"].set_index("caso").loc[orden].casos
    ax.set_xticks(range(3), [f"{k} (n = {v})" for k, v in zip(orden, n)])
    ax.set_ylabel("% de fragmentos con alguna detección")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(destino / "fig_longitud_caso.png", dpi=200)


def curva(destino: Path) -> None:
    t = pd.read_csv(CURVA / "curva.csv")
    m = t.groupby("documentos_entrenamiento").plagdet.agg(["mean", "min", "max"]).reset_index()
    fig, ax = plt.subplots(figsize=(5.5, 3.4))
    ax.plot(m.documentos_entrenamiento, m["mean"], marker="o", color="#2a6f97")
    ax.fill_between(m.documentos_entrenamiento, m["min"], m["max"], alpha=0.2, color="#2a6f97")
    ax.set_xscale("log", base=2)
    ax.set_xticks(m.documentos_entrenamiento, [str(x) for x in m.documentos_entrenamiento])
    ax.set_xlabel("Documentos de entrenamiento por pliegue")
    ax.set_ylabel("plagdet (desarrollo)")
    fig.tight_layout()
    fig.savefig(destino / "fig_curva_aprendizaje.png", dpi=200)


def flujo(destino: Path) -> None:
    pasos = [
        "PDF de la tesis",
        "Extracción y limpieza\n(PyMuPDF)",
        "Ventanas de 400 palabras\n(paso de 100)",
        "59 rasgos: ventana frente\na su documento",
        "Clasificador\n(gradient boosting)",
        "Suavizado, umbral\ny unión de tramos",
        "Fragmentos para\nrevisión humana",
    ]
    fig, ax = plt.subplots(figsize=(4.2, 5.6))
    ax.set_axis_off()
    alto, sep = 0.1, 0.04
    for i, texto in enumerate(pasos):
        y = 1 - (i + 1) * (alto + sep)
        ax.add_patch(FancyBboxPatch((0.05, y), 0.9, alto, boxstyle="round,pad=0.005",
                                    fc="#dbe9f4", ec="#2a6f97"))  # fmt: skip
        ax.text(0.5, y + alto / 2, texto.replace("\n", " "), ha="center", va="center",
                fontsize=9)  # fmt: skip
        if i:
            ax.annotate("", (0.5, y + alto), (0.5, y + alto + sep),
                        arrowprops=dict(arrowstyle="->"))  # fmt: skip
    ax.set_xlim(0, 1)
    ax.set_ylim(1 - len(pasos) * (alto + sep) - 0.01, 1 - sep + 0.01)
    fig.tight_layout()
    fig.savefig(destino / "fig_flujo.png", dpi=200)


def ejemplo_estilometria(destino: Path) -> None:
    """Ventanas de desarrollo en dos rasgos: propias frente a insertadas (sin texto)."""
    import numpy as np

    from pan_estilo.es_propuesta import preparar
    from pan_estilo.pan11_rasgos import NOMBRES
    from pan_estilo.pan11_sistemas import etiquetas_ventana

    docs = preparar("desarrollo", "mismo_tema", 8)
    j = NOMBRES.index("func_cos")
    x, y, e = [], [], []
    for d in docs:
        if not d["casos"]:
            continue
        v = d["ventanas"][400]
        x.append(v["x"][:, j])
        y.append(v["palabras"][:, 0])
        e.append(etiquetas_ventana(d, 400))
    x, y, e = map(np.concatenate, (x, y, e))
    azar = np.random.default_rng(42)
    fig, ax = plt.subplots(figsize=(5.8, 4))
    for etiqueta, color, nombre in ((0, "#9aa5b1", "Texto del autor"),
                                    (1, "#c0392b", "Fragmento insertado")):  # fmt: skip
        idx = np.flatnonzero(e == etiqueta)
        idx = azar.choice(idx, min(1500, len(idx)), replace=False)
        ax.scatter(x[idx], y[idx], s=6, alpha=0.5, color=color, label=nombre)
    ax.set_xlabel("Distancia de palabras funcionales a su documento (coseno)")
    ax.set_ylabel("Señal de palabras poco repetidas")
    ax.legend(frameon=False, markerscale=3)
    fig.tight_layout()
    fig.savefig(destino / "fig_ejemplo_estilometria.png", dpi=200)


def taxonomia(destino: Path) -> None:
    grupos = [
        (
            "Basados en distancia",
            "Perfiles de n-gramas\nde caracteres\nÁrboles gramaticales\n(pq-gram)",
        ),
        ("Estadísticos", "Cambios de estilo\nsin referencia\nLSI y estilometría\nTF-IDF"),
        ("No supervisados", "Agrupamiento\n(DBSCAN)\nVentanas de\noraciones"),
        ("Supervisados", "Ensambles de\nclasificadores\nClases de n-gramas\nBERT"),
    ]
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.set_axis_off()
    ax.add_patch(FancyBboxPatch((0.3, 0.78), 0.4, 0.14, boxstyle="round,pad=0.01",
                                fc="#2a6f97", ec="#2a6f97"))  # fmt: skip
    ax.text(0.5, 0.85, "Detección intrínseca", ha="center", va="center", color="white",
            fontsize=10)  # fmt: skip
    for i, (titulo, ejemplos) in enumerate(grupos):
        x = 0.02 + i * 0.245
        ax.annotate("", (x + 0.105, 0.6), (0.5, 0.77), arrowprops=dict(arrowstyle="->"))
        ax.add_patch(FancyBboxPatch((x, 0.47), 0.21, 0.12, boxstyle="round,pad=0.01",
                                    fc="#dbe9f4", ec="#2a6f97"))  # fmt: skip
        ax.text(x + 0.105, 0.53, titulo, ha="center", va="center", fontsize=8.5)
        ax.text(x + 0.105, 0.3, ejemplos, ha="center", va="center", fontsize=7)
    ax.set_xlim(0, 1)
    ax.set_ylim(0.15, 0.95)
    fig.tight_layout()
    fig.savefig(destino / "fig_taxonomia.png", dpi=200)


if __name__ == "__main__":
    destino = Path(sys.argv[1])
    destino.mkdir(parents=True, exist_ok=True)
    for f in (barras, longitud, curva, flujo, ejemplo_estilometria, taxonomia):
        f(destino)
    print("Figuras en", destino)
