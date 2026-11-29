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
    "propuesta": "Modelo propuesto",
    "propuesta_sin_gramatical": "Modelo propuesto sin rasgos POS",
    "estilo_palabras (reentrenado)": "Versión anterior (reentrenada)",
    "oberreuter_replica": "Réplica Oberreuter et al. (2011)",
    "propuesta (adaptación)": "Distancias por ventana",
    "estilo_palabras (congelado)": "Modelo entrenado en inglés",
    "stamatatos_2009": "Stamatatos (2009)",
    "marcar_todo": "Marcar todo",
    "marcar_al_azar": "Marcar al azar",
    "tesis_corregida_unida": "Método POS por oración (corregido)",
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


if __name__ == "__main__":
    destino = Path(sys.argv[1])
    destino.mkdir(parents=True, exist_ok=True)
    for f in (barras, longitud, curva, flujo):
        f(destino)
    print("Figuras en", destino)
