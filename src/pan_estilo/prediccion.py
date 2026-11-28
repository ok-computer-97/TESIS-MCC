"""Interfaz oficial de ejecución: entrada con `problem-X.txt`, salida `solution-problem-X.json`."""

import json
from pathlib import Path

import joblib
import numpy as np

from .datos import Documento, cargar_particion
from .decision import z_por_documento
from .etiquetado import etiquetar
from .metodos import calcular_puntuaciones, matriz_supervisada


def escribir_soluciones(docs: list[Documento], pred: np.ndarray, destino: Path) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    inicio = 0
    for d in docs:
        n = len(d.oraciones) - 1
        cambios = pred[inicio : inicio + n].astype(int).tolist()
        inicio += n
        (destino / f"solution-problem-{d.id}.json").write_text(json.dumps({"changes": cambios}))
    assert inicio == len(pred), "Las predicciones no coinciden con los pares de los documentos"


def predecir(entrada: Path, salida: Path, ruta_modelo: Path, metodo: str, regla: str) -> int:
    """Predice un directorio nuevo con los umbrales (y el modelo) ya ajustados."""
    # Solo se cargan modelos generados localmente por este proyecto (joblib usa pickle).
    paquete = joblib.load(ruta_modelo)
    docs = cargar_particion(entrada)
    pos = [etiquetar(d.oraciones) for d in docs]
    punt = calcular_puntuaciones(docs, pos)
    if metodo == "supervisado_combinado":
        punt[metodo] = paquete["modelo"].predict_proba(matriz_supervisada(docs, punt))[:, 1]
    x = punt[metodo]
    if regla == "documento":
        x = z_por_documento(
            x, np.repeat(np.arange(len(docs)), [len(d.oraciones) - 1 for d in docs])
        )
    escribir_soluciones(docs, x > paquete["umbrales"][(metodo, regla)]["umbral"], salida)
    return len(docs)
