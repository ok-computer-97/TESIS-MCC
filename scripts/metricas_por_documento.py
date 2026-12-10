"""Conteos por documento de la prueba final, sin texto de las tesis.

Uso: uv run python scripts/metricas_por_documento.py
"""

from pathlib import Path

import pandas as pd

from pan_estilo.es_propuesta import DIR_CORPUS
from pan_estilo.pan11_datos import leer_documento
from pan_estilo.pan11_medidas import conteos_documento, unir

RUN = Path(__file__).resolve().parents[1] / "experimentos" / "20261129-151648-es-propuesta-final"

if __name__ == "__main__":
    detecciones = pd.read_parquet(RUN / "detecciones.parquet")
    metodos = list(pd.read_csv(RUN / "resultados.csv").metodo.unique())
    filas = []
    for variante in ("mismo_tema", "otro_tema"):
        carpeta = DIR_CORPUS / "prueba_nueva" / "prueba_nueva" / variante
        docs = [leer_documento(r) for r in sorted(carpeta.glob("*.xml"))]
        largos = {d.id: len(d.texto()) for d in docs}
        for metodo in metodos:
            t = detecciones[(detecciones.variante == variante) & (detecciones.sistema == metodo)]
            por_doc = {k: list(zip(g.inicio, g.fin)) for k, g in t.groupby("documento")}
            for d in docs:
                det = unir(por_doc.get(d.id, []))
                casos = unir(d.casos)
                vp = sum(max(0, min(b, f) - max(a, i)) for a, b in det for i, f in casos)
                fp = sum(b - a for a, b in det) - vp
                fn = sum(f - i for i, f in casos) - vp
                c = conteos_documento(d.casos, por_doc.get(d.id, []))
                filas.append(
                    {
                        "variante": variante,
                        "metodo": metodo,
                        "documento": d.id,
                        "casos": len(d.casos),
                        "detecciones": len(det),
                        "marcado": bool(det),
                        "caracteres": largos[d.id],
                        "VP": vp,
                        "FP": fp,
                        "FN": fn,
                        "VN": largos[d.id] - vp - fp - fn,
                        "suma_cobertura": c[0],
                        "suma_precision": c[2],
                        "suma_granularidad": c[4],
                        "casos_detectados": int(c[5]),
                    }
                )
    t = pd.DataFrame(filas)
    # Todos los métodos se evalúan sobre los mismos casos
    assert t.groupby(["variante", "metodo"]).casos.sum().nunique() == 1
    t.to_csv(RUN / "metricas_por_documento.csv", index=False)
    print(
        len(t), "filas;", t.groupby(["variante", "metodo"]).casos.sum().iloc[0], "casos por método"
    )
