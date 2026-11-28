"""Generación de todos los entregables en `outputs/`.

Ningún archivo copia el texto de las oraciones: el corpus es ficción de fans y puede
contener material explícito. Los ejemplos muestran solo etiquetas POS y puntuaciones.
"""

import json
import platform
import subprocess
import sys
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import psutil  # noqa: E402

from .config import MD5_DATASET, MODELO_SPACY, NIVELES, RAIZ, RUTA_OFICIALES, Parametros  # noqa: E402
from .etiquetado import UPOS_A_CAR, etiquetar  # noqa: E402
from .evaluacion import metricas  # noqa: E402
from .pipeline import guardar_modelo  # noqa: E402
from .prediccion import escribir_soluciones  # noqa: E402

DESCRIPCION = {
    "predict_0": "Trivial: nunca hay cambio",
    "predict_1": "Trivial: siempre hay cambio",
    "longitud": "|diferencia de longitud| (línea base)",
    "par_publicado": "Score publicado en la tesis sobre el par (m+n)",
    "pos_levenshtein": "Levenshtein normalizado entre secuencias POS",
    "pos_frecuencias": "Frecuencias POS (1-2 gramas), coseno",
    "char_3gramas": "3-gramas de caracteres, coseno",
    "tesis_pos_corregida": "Flujo de la tesis con distancia corregida",
    "tesis_publicada": "Flujo de la tesis con el score publicado",
    "supervisado_combinado": "Gradient boosting supervisado (referencia, no es la tesis)",
}


def _tabla_md(df: pd.DataFrame) -> str:
    cab = "| " + " | ".join(map(str, df.columns)) + " |"
    sep = "|" + "---|" * len(df.columns)
    filas = [
        "| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in fila) + " |"
        for fila in df.itertuples(index=False)
    ]
    return "\n".join([cab, sep, *filas])


def mejores_reglas(met: pd.DataFrame) -> pd.DataFrame:
    """Para cada método y nivel, la regla elegida según el F1 de AJUSTE (nunca validación)."""
    triviales = met[met.regla == "fija"]
    resto = met[met.regla != "fija"]
    elegidas = resto.loc[resto.groupby(["nivel", "metodo"])["f1_ajuste"].idxmax()]
    return pd.concat([triviales, elegidas], ignore_index=True)


def tabla_comparativa(met: pd.DataFrame) -> pd.DataFrame:
    """Resultados propios (validación) junto a los oficiales (test oculto)."""
    propios = mejores_reglas(met).pivot(index="metodo", columns="nivel", values="f1_macro")
    propios = propios.reset_index().rename(columns={"metodo": "sistema"})
    propios["origen"] = "propio (validación)"
    oficiales = pd.read_csv(RUTA_OFICIALES).rename(columns={"equipo": "sistema"})
    oficiales["origen"] = "oficial PAN26 (test) - " + oficiales.pop("tipo")
    tabla = pd.concat([propios, oficiales], ignore_index=True)
    niveles = [n for n in NIVELES if n in tabla.columns]
    tabla["promedio"] = tabla[niveles].mean(axis=1)
    return tabla[["sistema", "origen", *niveles, "promedio"]].sort_values(
        "promedio", ascending=False
    )


def _figura_comparacion(tabla: pd.DataFrame, niveles: list[str], destino: Path) -> None:
    fig, ejes = plt.subplots(1, len(niveles), figsize=(6 * len(niveles), 8), squeeze=False)
    for eje, nivel in zip(ejes[0], niveles):
        t = tabla.dropna(subset=[nivel]).sort_values(nivel)
        propios = t.origen.str.startswith("propio")
        eje.barh(
            [f"{s}{'' if p else ' *'}" for s, p in zip(t.sistema, propios)],
            t[nivel],
            color=np.where(propios, "#2b6cb0", "#b7b7b7"),
        )
        eje.set_title(f"{nivel}: F1 macro")
        eje.set_xlim(0, 1.05)
    fig.suptitle(
        "Azul: propio (validación). Gris *: oficial PAN 2026 (test). No es el mismo split."
    )
    fig.tight_layout()
    fig.savefig(destino, dpi=140)
    plt.close(fig)


def _figura_sensibilidad(curvas: pd.DataFrame, niveles: list[str], destino: Path) -> None:
    fig, ejes = plt.subplots(1, len(niveles), figsize=(6 * len(niveles), 4), squeeze=False)
    for eje, nivel in zip(ejes[0], niveles):
        c = curvas[(curvas.nivel == nivel) & (curvas.regla == "documento")]
        for metodo, g in c.groupby("metodo"):
            eje.plot(g.umbral, g.f1_macro_ajuste, label=metodo)
        eje.set(
            title=f"{nivel}: sensibilidad a k (ajuste)", xlabel="k en μ + kσ", ylabel="F1 macro"
        )
    ejes[0][-1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(destino, dpi=140)
    plt.close(fig)


def _figura_distribuciones(resultados: list[dict], destino: Path) -> None:
    metodos = [
        "longitud",
        "pos_levenshtein",
        "tesis_pos_corregida",
        "char_3gramas",
        "supervisado_combinado",
    ]
    fig, ejes = plt.subplots(
        len(resultados), len(metodos), figsize=(18, 3 * len(resultados)), squeeze=False
    )
    for fila, r in zip(ejes, resultados):
        for eje, m in zip(fila, metodos):
            x = r["puntuaciones"][m]
            bordes = np.histogram_bin_edges(x[x <= np.quantile(x, 0.99)], bins=30)
            for clase, nombre in ((0, "sin cambio"), (1, "cambio")):
                eje.hist(x[r["y"] == clase], bins=bordes, density=True, alpha=0.5, label=nombre)
            eje.set_title(f"{r['nivel']} · {m}", fontsize=9)
    ejes[0][0].legend()
    fig.tight_layout()
    fig.savefig(destino, dpi=120)
    plt.close(fig)


def _por_autores(resultados: list[dict]) -> pd.DataFrame:
    filas = []
    for r in resultados:
        autores = np.array([d.autores for d in r["docs"]])
        for (metodo, regla), c in r["conteos"].items():
            for a in np.unique(autores):
                filas.append(
                    {
                        "nivel": r["nivel"],
                        "metodo": metodo,
                        "regla": regla,
                        "autores": int(a),
                        "documentos": int((autores == a).sum()),
                        "f1_macro": float(metricas(c[autores == a].sum(axis=0))["f1_macro"]),
                    }
                )
    return pd.DataFrame(filas)


def _ejemplo(r: dict) -> str:
    """Un documento de validación paso a paso, sin reproducir su texto."""
    doc = r["docs"][0]
    nombres = {c: e for e, c in UPOS_A_CAR.items()}
    pos = etiquetar(doc.oraciones)
    n = len(doc.cambios)
    lineas = [
        f"## Nivel {r['nivel']} · problem-{doc.id} ({doc.autores} autores)",
        "",
        "| par | POS oración i | POS oración i+1 | long. | pos_lev "
        "| tesis corr. | verdad | pred. sup. |",
        "|---|---|---|---|---|---|---|---|",
    ]
    regla_sup = "global"
    for i in range(min(n, 15)):

        def corto(s):
            etiquetas = [nombres[c] for c in s]
            return " ".join(etiquetas[:8]) + (" …" if len(etiquetas) > 8 else "")

        p = r["puntuaciones"]
        lineas.append(
            f"| {i}-{i + 1} | {corto(pos[i])} | {corto(pos[i + 1])} | {p['longitud'][i]:.0f} "
            f"| {p['pos_levenshtein'][i]:.3f} | {p['tesis_pos_corregida'][i]:.3f} "
            f"| {doc.cambios[i]} | {r['predicciones'][('supervisado_combinado', regla_sup)][i]} |"
        )
    return "\n".join(lineas)


def _info_ejecucion(p: Parametros, resultados: list[dict]) -> dict:
    try:
        commit = (
            subprocess.run(
                ["git", "-C", str(RAIZ), "rev-parse", "HEAD"], capture_output=True, text=True
            ).stdout.strip()
            or None
        )
    except OSError:
        commit = None
    paquetes = [
        "spacy",
        MODELO_SPACY.replace("_", "-"),
        "numpy",
        "scikit-learn",
        "rapidfuzz",
        "pandas",
        "biopython",
    ]
    return {
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "parametros": p.__dict__,
        "dataset_md5": MD5_DATASET,
        "python": sys.version.split()[0],
        "plataforma": platform.platform(),
        "cpu_logicas": psutil.cpu_count(),
        "ram_gb": round(psutil.virtual_memory().total / 2**30, 1),
        "versiones": {n: version(n) for n in paquetes},
        "git_commit": commit,
        "particiones": {r["nivel"]: r["tamanos"] for r in resultados},
    }


def generar_reportes(resultados: list[dict], p: Parametros, tiempos: list, destino: Path) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    niveles = [r["nivel"] for r in resultados]
    met = pd.concat([r["metricas"] for r in resultados], ignore_index=True)
    curvas = pd.concat([r["curvas"] for r in resultados], ignore_index=True)
    tabla = tabla_comparativa(met)
    autores = _por_autores(resultados)

    met.to_csv(destino / "metricas.csv", index=False)
    met.to_json(destino / "metricas.json", orient="records", indent=2)
    curvas.to_csv(destino / "sensibilidad_umbral.csv", index=False)
    tabla.to_csv(destino / "tabla_comparativa.csv", index=False)
    autores.to_csv(destino / "f1_por_autores.csv", index=False)
    pd.DataFrame(tiempos).to_csv(destino / "tiempos.csv", index=False)

    for r in resultados:
        nivel = r["nivel"]
        # Predicciones y puntuaciones por par (permiten recalcular todas las métricas)
        pares = pd.DataFrame(
            {
                "doc_id": np.array([d.id for d in r["docs"]])[r["id_doc"]],
                "par": np.concatenate([np.arange(len(d.cambios)) for d in r["docs"]]),
                "verdad": r["y"],
                **{f"score_{m}": v for m, v in r["puntuaciones"].items()},
                **{f"pred_{m}__{g}": v for (m, g), v in r["predicciones"].items()},
            }
        )
        pares.to_parquet(destino / f"predicciones_pares_{nivel}.parquet", index=False)

        por_doc = []
        for (metodo, regla), c in r["conteos"].items():
            d = pd.DataFrame(c, columns=["tn", "fp", "fn", "tp"])
            d.insert(0, "doc_id", [x.id for x in r["docs"]])
            d.insert(1, "metodo", metodo)
            d.insert(2, "regla", regla)
            por_doc.append(d)
        pd.concat(por_doc).to_csv(destino / f"conteos_por_documento_{nivel}.csv", index=False)

        # Soluciones en formato oficial para los métodos principales
        elegidas = mejores_reglas(r["metricas"])
        for metodo in ("supervisado_combinado", "tesis_pos_corregida", "pos_levenshtein"):
            regla = elegidas.loc[elegidas.metodo == metodo, "regla"].iloc[0]
            escribir_soluciones(
                r["docs"],
                r["predicciones"][(metodo, regla)],
                destino / "soluciones" / metodo / nivel,
            )
        guardar_modelo(r, destino / "modelos" / f"{nivel}.joblib")

    _figura_comparacion(tabla, niveles, destino / "comparacion_oficial.png")
    _figura_sensibilidad(curvas, niveles, destino / "sensibilidad_k.png")
    _figura_distribuciones(resultados, destino / "distribuciones.png")

    (destino / "ejemplo_paso_a_paso.md").write_text(
        "# Ejemplo paso a paso (sin texto del corpus)\n\n"
        + "\n\n".join(_ejemplo(r) for r in resultados),
        encoding="utf-8",
    )
    info = _info_ejecucion(p, resultados)
    (destino / "run_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")

    detalle = mejores_reglas(met)[
        [
            "nivel",
            "metodo",
            "regla",
            "f1_macro",
            "ic95_inf",
            "ic95_sup",
            "dif_vs_longitud",
            "dif_ic95_inf",
            "dif_ic95_sup",
            "precision_cambio",
            "recall_cambio",
        ]
    ].sort_values(["nivel", "f1_macro"], ascending=[True, False])
    tamanos = pd.DataFrame(
        [
            {"nivel": r["nivel"], "particion": n, **t}
            for r in resultados
            for n, t in r["tamanos"].items()
        ]
    )
    reporte = [
        "# Reporte de resultados: PAN 2026, cambios de estilo entre oraciones",
        f"Generado: {info['fecha']}",
        "> Los resultados propios se miden sobre **validación**; los oficiales sobre el **test** "
        "(sin etiquetas públicas). La comparación es orientativa.",
        "## Datos usados",
        _tabla_md(tamanos),
        "## Comparación con los resultados oficiales (F1 macro)",
        _tabla_md(tabla),
        "## Detalle por método (regla elegida en ajuste; IC 95 % bootstrap por documento)",
        "`dif_vs_longitud` es la diferencia pareada frente a la línea base de longitud con la "
        "misma regla de decisión.",
        _tabla_md(detalle),
        "## Métodos",
        "\n".join(f"- **{k}**: {v}" for k, v in DESCRIPCION.items()),
    ]
    (destino / "reporte.md").write_text("\n\n".join(reporte) + "\n", encoding="utf-8")
