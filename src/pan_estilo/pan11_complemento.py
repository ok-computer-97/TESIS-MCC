"""Complemento posterior a la corrida principal de PAN-PC-11 (ver 05_pan_pc11_evaluacion.md,
«Corrección»).

1. Repite los dos métodos por oración uniendo las oraciones marcadas consecutivas.
2. Diagnóstico (no selecciona nada): mejor plagdet de cada conjunto de señales sobre todo el
   corpus, ajustado y medido en los mismos documentos, por lo que es optimista.
"""

import pandas as pd
from joblib import Parallel, delayed

from .config import Parametros
from .pan11_experimento import PLIEGUES, _replicas, pliegues_por_autor, preparar
from .pan11_medidas import medidas_de_conteos
from .pan11_sistemas import (
    aplicar,
    conteos,
    matriz_conteos,
    mejor_umbral,
    rejilla_no_supervisada,
    sistema_oraciones_unidas,
)
from .registro import Corrida, leer_registro
from .reportes import _tabla_md

NOMBRE = "pan11-complemento"


def ejecutar_complemento(p: Parametros):
    if leer_registro().run_id.astype(str).str.endswith(NOMBRE).any():
        raise SystemExit("El complemento ya está registrado")
    corrida = Corrida(NOMBRE, "no_supervisado", "pan-pc-11", {**p.__dict__, "pliegues": PLIEGUES})
    docs = preparar(p.procesos)
    casos = [d["casos"] for d in docs]
    pliegue = pliegues_por_autor(docs, p.semilla)

    filas = []
    for version in ("corregida", "publicada"):
        reglas = ("global", "documento")
        matrices = [
            matriz_conteos(sistema_oraciones_unidas(docs, version), casos, r) for r in reglas
        ]
        dets: list = [None] * len(docs)
        usadas = []
        for k in range(PLIEGUES):
            ajuste = (pliegue != k).nonzero()[0]
            prueba = (pliegue == k).nonzero()[0]
            candidatos = [(*mejor_umbral(m, ajuste), i) for i, (_, m) in enumerate(matrices)]
            j, _, i = max(candidatos, key=lambda c: c[1])
            usadas.append(reglas[i])
            sistema = sistema_oraciones_unidas([docs[x] for x in prueba], version)
            for x, d in zip(prueba, aplicar(sistema, reglas[i], float(matrices[i][0][j]))):
                dets[x] = d
        c = conteos(casos, dets)
        m = {k: float(v) for k, v in medidas_de_conteos(c.sum(axis=0)).items()}
        rep = _replicas(c, p.replicas_bootstrap, p.semilla)
        filas.append(
            {
                "paradigma": "no_supervisado",
                "particion": "PAN-PC-11 (CV 10 por autor)",
                "nivel": "intrinseco",
                "metodo": f"tesis_{version}_unida",
                "metrica": "plagdet",
                "valor": m["plagdet"],
                "ic95_inf": float(pd.Series(rep).quantile(0.025)),
                "ic95_sup": float(pd.Series(rep).quantile(0.975)),
                "precision": m["precision"],
                "recall": m["recall"],
                "granularidad": m["granularidad"],
                "notas": pd.Series(usadas).mode()[0] + "; corrección posterior",
            }
        )

    variantes = rejilla_no_supervisada()["propuesta"]
    todos = pd.Series(range(len(docs))).to_numpy()

    resultados = Parallel(n_jobs=p.procesos)(
        delayed(matriz_conteos)(funcion(docs, *args), casos, regla)
        for _, (funcion, *args), regla in variantes
    )
    diag = pd.DataFrame(
        [
            dict(
                zip(("ventana", "distancia", "senales", "fusion", "regla"), n.split("|")),
                plagdet=mejor_umbral(m, todos)[1],
            )
            for (n, _, _), (_, m) in zip(variantes, resultados)
        ]
    )
    mejores = diag.sort_values("plagdet", ascending=False).groupby("senales").head(1)

    corrida.registrar(filas)
    diag.to_csv(corrida.dir / "diagnostico_variantes.csv", index=False)
    texto = [
        "# Complemento PAN-PC-11",
        "## Métodos por oración con oraciones consecutivas unidas",
        _tabla_md(
            pd.DataFrame(filas)[
                [
                    "metodo",
                    "notas",
                    "valor",
                    "ic95_inf",
                    "ic95_sup",
                    "precision",
                    "recall",
                    "granularidad",
                ]
            ]
        ),
        "## Diagnóstico: mejor variante por conjunto de señales (optimista, no selecciona nada)",
        _tabla_md(mejores),
    ]
    (corrida.dir / "reporte.md").write_text("\n\n".join(texto) + "\n", encoding="utf-8")
    return corrida.dir
