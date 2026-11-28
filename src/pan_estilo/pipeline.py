"""Experimento completo: etiquetar -> puntuar -> ajustar -> evaluar en validación."""

import time
from contextlib import contextmanager

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

from .config import DIR_DATOS, Parametros
from .datos import Documento, cargar_particion
from .decision import REGLAS, ajustar_umbral, z_por_documento
from .etiquetado import etiquetar_documentos
from .evaluacion import bootstrap_f1, conteos_por_documento, metricas
from .metodos import calcular_puntuaciones, matriz_supervisada

REFERENCIA = "longitud"  # método contra el que se calculan las diferencias pareadas


@contextmanager
def cronometro(registro: list, nivel: str, etapa: str):
    inicio = time.perf_counter()
    yield
    segundos = time.perf_counter() - inicio
    registro.append({"nivel": nivel, "etapa": etapa, "segundos": round(segundos, 3)})
    print(f"  [{nivel}] {etapa}: {segundos:.1f} s")


def _verdad(docs: list[Documento]) -> tuple[np.ndarray, np.ndarray]:
    y = np.concatenate([d.cambios for d in docs]).astype(np.int64)
    id_doc = np.repeat(np.arange(len(docs)), [len(d.cambios) for d in docs])
    return y, id_doc


def _preparar(nivel, nombre, docs, p, tiempos):
    with cronometro(tiempos, nivel, f"etiquetado POS ({nombre})"):
        pos = etiquetar_documentos(docs, f"{nivel}-{nombre}", p.procesos)
    with cronometro(tiempos, nivel, f"puntuaciones ({nombre})"):
        return calcular_puntuaciones(docs, pos)


def ejecutar_nivel(nivel: str, p: Parametros, tiempos: list) -> dict:
    """Ejecuta el experimento de un nivel y devuelve todos los resultados en memoria."""
    base = DIR_DATOS / nivel
    particiones = {
        "entrenamiento": cargar_particion(base / "train", p.docs_entrenamiento, p.semilla),
        "ajuste": cargar_particion(
            base / "train", p.docs_ajuste, p.semilla, saltar=p.docs_entrenamiento
        ),
        "validacion": cargar_particion(base / "validation", p.docs_validacion, p.semilla),
    }
    punt = {n: _preparar(nivel, n, d, p, tiempos) for n, d in particiones.items()}
    verdad = {n: _verdad(d) for n, d in particiones.items()}

    # Método supervisado (referencia superior sin redes neuronales; NO es el método de la tesis)
    with cronometro(tiempos, nivel, "entrenamiento supervisado"):
        x_ent = matriz_supervisada(particiones["entrenamiento"], punt["entrenamiento"])
        modelo = HistGradientBoostingClassifier(
            max_iter=300, learning_rate=0.05, random_state=p.semilla, early_stopping=False
        ).fit(x_ent, verdad["entrenamiento"][0])
    for nombre in ("ajuste", "validacion"):
        x = matriz_supervisada(particiones[nombre], punt[nombre])
        punt[nombre]["supervisado_combinado"] = modelo.predict_proba(x)[:, 1]

    y_aj, id_aj = verdad["ajuste"]
    y_val, id_val = verdad["validacion"]
    filas, curvas, umbrales, predicciones, conteos = [], [], {}, {}, {}

    # Líneas base triviales del artículo oficial
    for nombre, valor in (("predict_0", 0), ("predict_1", 1)):
        predicciones[(nombre, "fija")] = np.full(len(y_val), valor, dtype=np.int64)

    with cronometro(tiempos, nivel, "ajuste de umbrales"):
        for metodo in punt["ajuste"]:
            for regla in REGLAS:
                x_aj, x_val = punt["ajuste"][metodo], punt["validacion"][metodo]
                if regla == "documento":
                    x_aj, x_val = z_por_documento(x_aj, id_aj), z_por_documento(x_val, id_val)
                umbral, rejilla, curva = ajustar_umbral(x_aj, y_aj, regla)
                umbrales[(metodo, regla)] = {"umbral": umbral, "f1_ajuste": float(curva.max())}
                predicciones[(metodo, regla)] = (x_val > umbral).astype(np.int64)
                curvas.append(
                    pd.DataFrame(
                        {
                            "nivel": nivel,
                            "metodo": metodo,
                            "regla": regla,
                            "umbral": rejilla,
                            "f1_macro_ajuste": curva,
                        }
                    )
                )

    with cronometro(tiempos, nivel, "evaluación y bootstrap"):
        replicas = {}
        for clave, pred in predicciones.items():
            conteos[clave] = conteos_por_documento(y_val, pred, id_val)
            replicas[clave] = bootstrap_f1(conteos[clave], p.replicas_bootstrap, p.semilla)

        for (metodo, regla), c in conteos.items():
            m = {k: float(v) for k, v in metricas(c.sum(axis=0)).items()}
            rep = replicas[(metodo, regla)]
            base_ref = replicas[(REFERENCIA, "global" if regla == "fija" else regla)]
            dif = rep - base_ref
            filas.append(
                {
                    "nivel": nivel,
                    "metodo": metodo,
                    "regla": regla,
                    "umbral": umbrales.get((metodo, regla), {}).get("umbral"),
                    "f1_ajuste": umbrales.get((metodo, regla), {}).get("f1_ajuste"),
                    **m,
                    "ic95_inf": float(np.quantile(rep, 0.025)),
                    "ic95_sup": float(np.quantile(rep, 0.975)),
                    "dif_vs_longitud": float(dif.mean()),
                    "dif_ic95_inf": float(np.quantile(dif, 0.025)),
                    "dif_ic95_sup": float(np.quantile(dif, 0.975)),
                }
            )

    return {
        "nivel": nivel,
        "docs": particiones["validacion"],
        "y": y_val,
        "id_doc": id_val,
        "puntuaciones": punt["validacion"],
        "predicciones": predicciones,
        "conteos": conteos,
        "metricas": pd.DataFrame(filas),
        "curvas": pd.concat(curvas, ignore_index=True),
        "tamanos": {
            n: {
                "documentos": len(d),
                "pares": int(len(verdad[n][0])),
                "prevalencia": float(verdad[n][0].mean()),
            }
            for n, d in particiones.items()
        },
        "modelo": modelo,
        "umbrales": umbrales,
    }


def guardar_modelo(resultado: dict, ruta) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"modelo": resultado["modelo"], "umbrales": resultado["umbrales"]}, ruta)
