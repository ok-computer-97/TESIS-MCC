"""Contraste complementario de la prueba final: propuesta frente a oberreuter_replica.

Se calcula después de la prueba final y no forma parte del criterio registrado en
03_metodo_evaluado_y_enmiendas.md.
Usa los conteos por documento ya guardados y el mismo bootstrap pareado de la ejecución (1 000
réplicas, semilla 42). Como comprobación, reproduce primero los contrastes de contrastes.csv.

Uso: uv run python scripts/contraste_oberreuter.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

from pan_estilo.pan10_experimento import _bootstrap
from pan_estilo.pan11_medidas import medidas_de_conteos

RAIZ = Path(__file__).resolve().parents[1]
FINAL = RAIZ / "experimentos" / "20261129-151648-es-propuesta-final"
# Orden que espera medidas_de_conteos.
CONTEOS = [
    "suma_cobertura",
    "casos",
    "suma_precision",
    "detecciones",
    "suma_granularidad",
    "casos_detectados",
]
REPLICAS, SEMILLA = 1000, 42


def contrastes(variante: str, referencias: list[str]) -> list[dict]:
    todos = pd.read_csv(FINAL / "metricas_por_documento.csv")
    todos = todos[todos.variante == variante]
    orden = list(todos[todos.metodo == "propuesta"].documento)
    bolsa, valor = {}, {}
    for metodo in ["propuesta", *referencias]:
        g = todos[todos.metodo == metodo]
        assert list(g.documento) == orden, f"{metodo}: documentos en otro orden"
        c = g[CONTEOS].to_numpy(float)
        valor[metodo] = float(medidas_de_conteos(c.sum(axis=0))["plagdet"])
        bolsa[metodo] = _bootstrap(c, np.ones(len(c)), REPLICAS, SEMILLA)
    filas = []
    for b in referencias:
        inf, sup = np.quantile(bolsa["propuesta"] - bolsa[b], [0.025, 0.975])
        filas.append(
            {
                "variante": variante,
                "contraste": f"propuesta − {b}",
                "diferencia": round(valor["propuesta"] - valor[b], 3),
                "ic95_inf": round(float(inf), 3),
                "ic95_sup": round(float(sup), 3),
                "sobre_0": bool(inf > 0),
            }
        )
    return filas


def main() -> None:
    registrados = pd.read_csv(FINAL / "contrastes.csv")
    for variante in ("mismo_tema", "otro_tema"):
        esperado = registrados[registrados.variante == variante]
        referencias = [c.removeprefix("propuesta − ") for c in esperado.contraste]
        for fila, (_, reg) in zip(contrastes(variante, referencias), esperado.iterrows()):
            for k in ("ic95_inf", "ic95_sup"):
                assert abs(fila[k] - reg[k]) < 5e-4, f"no se reproduce {reg.contraste}: {k}"
    print("Contrastes registrados reproducidos.")
    filas = [f for v in ("mismo_tema", "otro_tema") for f in contrastes(v, ["oberreuter_replica"])]
    print(pd.DataFrame(filas).to_string(index=False))


if __name__ == "__main__":
    main()
