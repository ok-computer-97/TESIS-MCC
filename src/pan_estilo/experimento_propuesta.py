"""Selección en ajuste y evaluación en validación de la propuesta (ver
06_pan26_propuesta_ventanas.md)."""

import json
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .config import DIR_DATOS, Parametros  # noqa: E402
from .datos import cargar_particion  # noqa: E402
from .decision import REGLAS, ajustar_umbral, z_por_documento  # noqa: E402
from .etiquetado import etiquetar_documentos  # noqa: E402
from .evaluacion import bootstrap_f1, conteos_por_documento, metricas  # noqa: E402
from .hipotesis import contrastar_hipotesis  # noqa: E402
from .metodos import calcular_puntuaciones  # noqa: E402
from .pipeline import _verdad, cronometro  # noqa: E402
from .prediccion import escribir_soluciones  # noqa: E402
from .propuesta import VENTANAS, distancias_de_frontera, fronteras_por_agrupamiento, variantes  # noqa: E402,I001
from .reportes import _tabla_md  # noqa: E402

COMPARADORES = ("char_3gramas", "longitud")


def _candidatos(docs, pos, id_doc):
    """(familia, nombre, factores, puntuación, reglas) de comparadores y propuesta."""
    base = calcular_puntuaciones(docs, pos)
    for nombre in COMPARADORES:
        yield "comparador", nombre, {}, base[nombre], REGLAS
    for nombre, factores, x in variantes(distancias_de_frontera(docs, pos), id_doc):
        yield "fronteras", nombre, factores, x, REGLAS
    for w in VENTANAS:
        x = fronteras_por_agrupamiento(docs, pos, w)
        yield "agrupamiento", f"grupos|w{w}", {"ventana": f"w{w}"}, x, ("global",)


def ejecutar_nivel(nivel: str, p: Parametros, tiempos: list, destino: Path) -> pd.DataFrame:
    base = DIR_DATOS / nivel
    # Mismas particiones que la primera corrida: ajuste disjunto del entrenamiento
    particiones = {
        "ajuste": cargar_particion(
            base / "train", p.docs_ajuste, p.semilla, saltar=p.docs_entrenamiento
        ),
        "validacion": cargar_particion(base / "validation", p.docs_validacion, p.semilla),
    }
    pos = {n: etiquetar_documentos(d, f"{nivel}-{n}", p.procesos) for n, d in particiones.items()}
    verdad = {n: _verdad(d) for n, d in particiones.items()}

    # 1) AJUSTE: umbral de cada candidato
    elegidos = {}
    y, ids = verdad["ajuste"]
    with cronometro(tiempos, nivel, "ajuste de la rejilla"):
        for familia, nombre, factores, x, reglas in _candidatos(
            particiones["ajuste"], pos["ajuste"], ids
        ):
            for regla in reglas:
                v = z_por_documento(x, ids) if regla == "documento" else x
                umbral, _, curva = ajustar_umbral(v, y, regla)
                elegidos[(nombre, regla)] = {
                    "familia": familia,
                    **factores,
                    "umbral": umbral,
                    "f1_ajuste": float(curva.max()),
                }

    # 2) VALIDACIÓN: se aplican los umbrales ya fijados, sin volver a elegir nada
    y, ids = verdad["validacion"]
    conteos = {("predict_0", "fija"): conteos_por_documento(y, np.zeros_like(y), ids)}
    predicciones = {}
    with cronometro(tiempos, nivel, "validación"):
        for _, nombre, _, x, reglas in _candidatos(
            particiones["validacion"], pos["validacion"], ids
        ):
            for regla in reglas:
                v = z_por_documento(x, ids) if regla == "documento" else x
                pred = (v > elegidos[(nombre, regla)]["umbral"]).astype(np.int64)
                predicciones[(nombre, regla)] = pred
                conteos[(nombre, regla)] = conteos_por_documento(y, pred, ids)

    tabla = pd.DataFrame(
        [
            {
                "nivel": nivel,
                "variante": n,
                "regla": r,
                **elegidos.get((n, r), {"familia": "comparador"}),
                **{k: float(v) for k, v in metricas(c.sum(axis=0)).items()},
            }
            for (n, r), c in conteos.items()
        ]
    )

    # 3) Ganadores (por F1 de ajuste) y contraste pareado
    def ganador(filtro):
        sub = tabla[filtro]
        fila = sub.loc[sub.f1_ajuste.idxmax()]
        return fila.variante, fila.regla

    claves = {
        "propuesta (fronteras)": ganador(tabla.familia == "fronteras"),
        "propuesta (agrupamiento)": ganador(tabla.familia == "agrupamiento"),
        **{c: ganador(tabla.variante == c) for c in COMPARADORES},
        "predict_0": ("predict_0", "fija"),
    }
    replicas = {
        k: bootstrap_f1(conteos[c], p.replicas_bootstrap, p.semilla) for k, c in claves.items()
    }
    autores = np.array([d.autores for d in particiones["validacion"]])
    resumen = []
    for etiqueta, (nombre, regla) in claves.items():
        c = conteos[(nombre, regla)]
        m = metricas(c.sum(axis=0))
        fila = {
            "nivel": nivel,
            "sistema": etiqueta,
            "variante": nombre,
            "regla": regla,
            "f1_macro": float(m["f1_macro"]),
            "ic95": "[{:.3f}, {:.3f}]".format(*np.quantile(replicas[etiqueta], [0.025, 0.975])),
        }
        for comp in (*COMPARADORES, "predict_0"):
            dif = replicas[etiqueta] - replicas[comp]
            fila[f"dif_vs_{comp}"] = "{:+.3f} [{:+.3f}, {:+.3f}]".format(
                dif.mean(), *np.quantile(dif, [0.025, 0.975])
            )
        for a in np.unique(autores):
            fila[f"f1_{a}_autores"] = float(metricas(c[autores == a].sum(axis=0))["f1_macro"])
        resumen.append(fila)

    nombre, regla = claves["propuesta (fronteras)"]
    escribir_soluciones(
        particiones["validacion"], predicciones[(nombre, regla)], destino / "soluciones" / nivel
    )
    pd.DataFrame(resumen).to_csv(destino / f"resumen_{nivel}.csv", index=False)
    return tabla


def _figura_ablacion(tabla: pd.DataFrame, destino: Path) -> None:
    """F1 de validación del mejor representante (según ajuste) de cada valor de cada factor."""
    factores = ("vistas", "ventana", "norma", "picos")
    niveles = list(tabla.nivel.unique())
    fig, ejes = plt.subplots(
        len(niveles), len(factores), figsize=(16, 3.2 * len(niveles)), squeeze=False
    )
    for fila, nivel in zip(ejes, niveles):
        t = tabla[(tabla.nivel == nivel) & (tabla.familia == "fronteras")]
        ref = tabla[(tabla.nivel == nivel) & (tabla.variante == "char_3gramas")]
        ref = ref.loc[ref.f1_ajuste.idxmax(), "f1_macro"]
        for eje, factor in zip(fila, factores):
            mejor = t.loc[t.groupby(factor).f1_ajuste.idxmax()]
            eje.bar(mejor[factor].astype(str), mejor.f1_macro, color="#2b6cb0")
            eje.axhline(ref, color="#c53030", ls="--", lw=1)
            eje.set_title(f"{nivel} · {factor}", fontsize=10)
            eje.set_ylim(0.4, max(mejor.f1_macro.max(), ref) * 1.05)
            eje.tick_params(axis="x", labelrotation=20, labelsize=8)
    fig.suptitle("Ablación en validación (línea roja: char_3gramas)")
    fig.tight_layout()
    fig.savefig(destino, dpi=130)
    plt.close(fig)


def ejecutar_propuesta(niveles: list[str], p: Parametros, destino: Path) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    tiempos: list = []
    tabla = pd.concat([ejecutar_nivel(n, p, tiempos, destino) for n in niveles], ignore_index=True)
    tabla.to_csv(destino / "todas_las_variantes.csv", index=False)
    pd.DataFrame(tiempos).to_csv(destino / "tiempos.csv", index=False)
    _figura_ablacion(tabla, destino / "ablacion.png")
    resumen = pd.concat(
        [pd.read_csv(destino / f"resumen_{n}.csv") for n in niveles], ignore_index=True
    )
    resumen.to_csv(destino / "resumen.csv", index=False)
    (destino / "run_info.json").write_text(
        json.dumps(
            {"fecha": datetime.now().isoformat(timespec="seconds"), "parametros": p.__dict__},
            indent=2,
        )
    )
    columnas_autores = [c for c in resumen.columns if c.endswith("_autores")]
    texto = [
        "# Resultados de la propuesta (validación)",
        "Variante, regla y umbral elegidos **solo en ajuste**. Ver "
        "`06_pan26_propuesta_ventanas.md`.",
        "## Resumen",
        _tabla_md(
            resumen[["nivel", "sistema", "variante", "regla", "f1_macro", "ic95"]].replace(
                {r"\|": " · "}, regex=True
            )
        ),
        "## Diferencias pareadas (IC 95 %, bootstrap por documento)",
        _tabla_md(
            resumen[
                ["nivel", "sistema", "dif_vs_char_3gramas", "dif_vs_longitud", "dif_vs_predict_0"]
            ]
        ),
        "## F1 según número de autores",
        _tabla_md(resumen[["nivel", "sistema", *columnas_autores]]),
        "## Hipótesis\n\nH2 y H3: [hipotesis.md](hipotesis.md). H1: `dif_vs_char_3gramas`.",
        f"## Variantes evaluadas\n\n{len(tabla)} filas en `todas_las_variantes.csv`.",
    ]
    (destino / "reporte.md").write_text("\n\n".join(texto) + "\n", encoding="utf-8")
    contrastar_hipotesis(destino, p)
