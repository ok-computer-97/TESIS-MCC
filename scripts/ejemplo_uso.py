"""Ejemplo de uso para la tesis: un documento de la prueba final, sin mostrar su texto.

Regla de elección (fijada antes de mirar el gráfico): entre los documentos de la prueba final
(variante mismo tema) que tienen fragmentos insertados, el de plagdet individual más cercano a la
mediana; en caso de empate, el de menor identificador. Así el ejemplo es típico, no el mejor.

Uso: uv run python scripts/ejemplo_uso.py <carpeta de salida>
"""

import json
import sys
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np

from pan_estilo.es_experimento import detectar
from pan_estilo.es_propuesta import DIR_CORPUS, preparar, probabilidades
from pan_estilo.pan10_sistemas import suavizar
from pan_estilo.pan11_medidas import evaluar

RAIZ = Path(__file__).resolve().parents[1]
DESARROLLO = RAIZ / "experimentos" / "20261129-113106-es-propuesta-desarrollo"


def solape(a: int, b: int, tramos) -> int:
    return sum(max(0, min(b, f) - max(a, i)) for i, f in tramos)


def main(destino: Path) -> None:
    e = json.loads((DESARROLLO / "elecciones.json").read_text())["propuesta"]
    modelo = joblib.load(DESARROLLO / "modelo_propuesta.joblib")
    docs = [d for d in preparar("prueba_nueva", "mismo_tema", 1) if d["casos"]]
    probs = probabilidades(modelo, docs, e, tuple(e["grupos"]))
    dets = detectar(docs, probs, e)
    puntos = np.array([evaluar([d["casos"]], [t])["plagdet"] for d, t in zip(docs, dets)])
    mediana = float(np.median(puntos))
    k = min(range(len(docs)), key=lambda i: (abs(puntos[i] - mediana), docs[i]["id"]))
    d, p, tramos = docs[k], probs[k], dets[k]

    texto = DIR_CORPUS / "prueba_nueva" / "prueba_nueva" / "mismo_tema" / f"{d['id']}.txt"
    parrafos = texto.read_text(encoding="utf-8").split("\n\n")
    inicios = np.cumsum([0] + [len(x) + 2 for x in parrafos[:-1]])
    ventanas = d["ventanas"][e["base"]]["tramos"]
    centros = ventanas.mean(axis=1) / 1000
    suave = suavizar(p, e["suavizado"])

    print(f"documentos con fragmentos: {len(docs)}; mediana de plagdet: {mediana:.3f}")
    print(
        f"elegido: {d['id']}; plagdet {puntos[k]:.3f}; {len(parrafos)} párrafos; "
        f"{d['largo']} caracteres; {len(ventanas)} ventanas"
    )
    print("fragmentos insertados (inicio, fin, palabras aprox., % detectado):")
    for a, b in d["casos"]:
        print(f"  {a:>8} {b:>8} {(b - a) // 6:>6} {100 * solape(a, b, tramos) / (b - a):5.0f}%")
    print("tramos señalados (párrafo inicial, final, carácter inicial, final, máx., % ajeno):")
    for a, b in tramos:
        dentro = (ventanas[:, 0] < b) & (ventanas[:, 1] > a)
        primero = int(np.searchsorted(inicios, a, side="right"))
        ultimo = int(np.searchsorted(inicios, b - 1, side="right"))
        ajeno = 100 * solape(a, b, d["casos"]) / (b - a)
        print(f"  {primero:>4} {ultimo:>4} {a:>8} {b:>8} {p[dentro].max():.3f} {ajeno:5.0f}%")

    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    for i, (a, b) in enumerate(d["casos"]):
        ax.axvspan(
            a / 1000,
            b / 1000,
            color="#f4a261",
            alpha=0.35,
            lw=0,
            label="Fragmento insertado" if i == 0 else None,
        )
    ax.plot(centros, suave, color="#2a6f97", lw=1.4, label="Probabilidad suavizada")
    ax.axhline(e["umbral"], color="#444", ls="--", lw=1, label=f"Umbral ({e['umbral']:.3f})")
    for i, (a, b) in enumerate(tramos):
        ax.plot(
            [a / 1000, b / 1000],
            [-0.04, -0.04],
            color="#c0392b",
            lw=5,
            solid_capstyle="butt",
            label="Tramo señalado" if i == 0 else None,
        )
    ax.set_xlim(0, d["largo"] / 1000)
    ax.set_ylim(-0.08, 1)
    ax.set_xlabel("Posición en el documento (miles de caracteres)")
    ax.set_ylabel("Probabilidad de texto ajeno")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="upper right", ncol=2)
    fig.tight_layout()
    destino.mkdir(parents=True, exist_ok=True)
    fig.savefig(destino / "fig_ejemplo_uso.png", dpi=200)
    print("Figura en", destino / "fig_ejemplo_uso.png")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
