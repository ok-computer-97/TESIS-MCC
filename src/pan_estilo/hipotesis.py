"""Contraste de H2 y H3 de 01_pregunta_e_hipotesis.md.

Usa las variantes y umbrales que ya se fijaron en ajuste (todas_las_variantes.csv) y solo
recalcula sus predicciones en validación para obtener la diferencia pareada por documento.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from .config import DIR_DATOS, Parametros
from .datos import cargar_particion
from .decision import z_por_documento
from .etiquetado import etiquetar_documentos
from .evaluacion import bootstrap_f1, conteos_por_documento, metricas
from .pipeline import _verdad
from .propuesta import distancias_de_frontera, variantes
from .reportes import _tabla_md

# hipótesis: (descripción, filtro del grupo tratado, filtro del grupo de control)
CONTRASTES = {
    "H2": (
        "ventana > 1 frente a ventana = 1",
        ("ventana", ("w2", "w3", "multi")),
        ("ventana", ("w1",)),
    ),
    "H3": ("car+pos frente a car", ("vistas", ("car+pos",)), ("vistas", ("car",))),
}


def contrastar_hipotesis(destino: Path, p: Parametros) -> pd.DataFrame:
    tabla = pd.read_csv(destino / "todas_las_variantes.csv")
    filas = []
    for nivel in tabla.nivel.unique():
        fronteras = tabla[(tabla.nivel == nivel) & (tabla.familia == "fronteras")]
        elegidas = {
            (h, lado): fronteras.loc[fronteras[fronteras[factor].isin(valores)].f1_ajuste.idxmax()]
            for h, (_, *grupos) in CONTRASTES.items()
            for lado, (factor, valores) in zip(("tratado", "control"), grupos)
        }
        docs = cargar_particion(DIR_DATOS / nivel / "validation", p.docs_validacion, p.semilla)
        pos = etiquetar_documentos(docs, f"{nivel}-validacion", p.procesos)
        y, ids = _verdad(docs)
        necesarias = {f.variante for f in elegidas.values()}
        puntuaciones = {
            n: x for n, _, x in variantes(distancias_de_frontera(docs, pos), ids) if n in necesarias
        }

        def evaluar(fila, puntuaciones=puntuaciones, y=y, ids=ids):
            x = puntuaciones[fila.variante]
            if fila.regla == "documento":
                x = z_por_documento(x, ids)
            c = conteos_por_documento(y, (x > fila.umbral).astype(np.int64), ids)
            f1 = float(metricas(c.sum(axis=0))["f1_macro"])
            # Comprobación: debe reproducir el F1 de la corrida principal
            assert abs(f1 - fila.f1_macro) < 1e-6, (fila.variante, f1, fila.f1_macro)
            return f1, bootstrap_f1(c, p.replicas_bootstrap, p.semilla)

        for h, (descripcion, *_) in CONTRASTES.items():
            tratado, control = elegidas[(h, "tratado")], elegidas[(h, "control")]
            f_t, r_t = evaluar(tratado)
            f_c, r_c = evaluar(control)
            inf, sup = np.quantile(r_t - r_c, [0.025, 0.975])
            filas.append(
                {
                    "nivel": nivel,
                    "hipotesis": h,
                    "contraste": descripcion,
                    "f1_tratado": f_t,
                    "f1_control": f_c,
                    "diferencia": f_t - f_c,
                    "ic95": f"[{inf:+.3f}, {sup:+.3f}]",
                    "decision": "apoyada" if inf > 0 else "no apoyada",
                }
            )
    resultado = pd.DataFrame(filas)
    resultado.to_csv(destino / "hipotesis.csv", index=False)
    (destino / "hipotesis.md").write_text(
        "# Contraste de H2 y H3 (validación)\n\n" + _tabla_md(resultado) + "\n", encoding="utf-8"
    )
    return resultado
