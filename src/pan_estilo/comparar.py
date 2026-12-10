"""Genera 09_comparacion_resultados.md a partir de experimentos/registro.csv.

Solo se comparan entre sí resultados del mismo corpus y la misma partición.
"""

from pathlib import Path

import pandas as pd

from .config import RAIZ
from .registro import DIR_EXPERIMENTOS, leer_registro
from .reportes import _tabla_md

# De la primera corrida solo se muestran los métodos que no reaparecen en corridas posteriores
PRIMERA = ("tesis_publicada", "tesis_pos_corregida", "longitud", "predict_0")


def tabla_comparativa(registro: pd.DataFrame) -> str:
    r = registro[
        ~((registro.run_id == "retro-evaluar") & ~registro.metodo.str.startswith(PRIMERA))
    ].copy()
    r["enfoque"] = r.metodo.str.split(":").str[0].str.replace("|", " · ", regex=False)
    r["etiquetas"] = r.paradigma.map(
        {"supervisado": "entrena", "no_supervisado": "solo elige umbral/variante"}
    )
    sin_etiquetas = (
        "predict_0",
        "marcar_todo",
        "marcar_al_azar",
        "stamatatos_2009",
        "oberreuter_replica",
    )
    r.loc[r.metodo.str.startswith(sin_etiquetas), "etiquetas"] = "no usa"

    texto = [
        "# Comparación de enfoques",
        "Generado con `uv run pan-estilo comparar`; no editar a mano. Cada tabla usa un único "
        "corpus y partición: **no compares cifras entre tablas**.",
        "PAN26 se mide con F1 macro (azar = 0.50). PAN-PC-11 se mide con plagdet (marcar todo "
        "= 0.112). Cifras publicadas por otros: `05_pan_pc11_evaluacion.md`, "
        "`04_pan_pc10_desarrollo.md` y `referencias/`. "
        "Conjunto en español: `02_corpus_tesis_espanol.md`.",
    ]
    for (dataset, particion), t in r.groupby(["dataset", "particion"], sort=True):
        texto.append(f"## {dataset} · {particion}")
        if dataset == "pan26":
            ancho = t.pivot_table(
                index=["enfoque", "etiquetas", "run_id"], columns="nivel", values="valor"
            ).reset_index()
            ancho = ancho.sort_values(
                "hard" if "hard" in ancho else ancho.columns[-1], ascending=False
            )
            texto.append(_tabla_md(ancho))
        else:
            columnas = [
                "enfoque",
                "etiquetas",
                "valor",
                "ic95_inf",
                "ic95_sup",
                "precision",
                "recall",
                "granularidad",
                "run_id",
            ]
            texto.append(_tabla_md(t.sort_values("valor", ascending=False)[columnas]))
    corridas = (
        r[["run_id", "fecha", "sha_codigo", "sha_lock", "notas"]]
        .drop_duplicates("run_id")
        .assign(notas=lambda t: t.notas.where(t.run_id.str.startswith("retro"), ""))
        .fillna("")
        .sort_values("run_id")
    )
    texto += ["## Corridas incluidas", _tabla_md(corridas)]
    return "\n\n".join(texto) + "\n"


def comparar(
    destino: Path = RAIZ / "docs/09_comparacion_resultados.md", raiz: Path = DIR_EXPERIMENTOS
) -> Path:
    destino.write_text(tabla_comparativa(leer_registro(raiz)), encoding="utf-8")
    return destino
