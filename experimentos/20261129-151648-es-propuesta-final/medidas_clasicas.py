"""Medidas por carácter y por documento sobre las detecciones de la prueba nueva (enmienda 3)."""
import sys

import numpy as np
import pandas as pd

from pan_estilo.es_propuesta import DIR_CORPUS
from pan_estilo.pan11_datos import leer_documento
from pan_estilo.pan11_medidas import unir
from pan_estilo.registro import DIR_EXPERIMENTOS
from pan_estilo.reportes import _tabla_md


def medidas(tp, fp, fn, tn):
    d = lambda a, b: float(a / b) if b else 0.0
    s, e, pr = d(tp, tp + fn), d(tn, tn + fp), d(tp, tp + fp)
    return {"exactitud": d(tp + tn, tp + fp + fn + tn), "sensibilidad": s, "especificidad": e,
            "precision": pr, "f1": d(2 * pr * s, pr + s), "exactitud_balanceada": (s + e) / 2,
            "VP": int(tp), "FP": int(fp), "FN": int(fn), "VN": int(tn)}


run = DIR_EXPERIMENTOS / sys.argv[1]
D = pd.read_parquet(run / "detecciones.parquet")
sistemas = list(pd.read_csv(run / "resultados.csv").metodo.unique())
filas = []
for v in ("mismo_tema", "otro_tema"):
    docs = [leer_documento(r) for r in sorted((DIR_CORPUS / "prueba_nueva" / "prueba_nueva" / v).glob("*.xml"))]
    largos = [len(d.texto()) for d in docs]
    real = np.array([bool(d.casos) for d in docs])
    for s in sistemas + ["no_marcar_nada"]:
        t = D[(D.variante == v) & (D.sistema == s)]
        g = {k: list(zip(x.inicio, x.fin)) for k, x in t.groupby("documento")}
        c = np.zeros(4)
        pred = np.zeros(len(docs), bool)
        for i, (d, n) in enumerate(zip(docs, largos)):
            casos, det = unir(d.casos), unir(g.get(d.id, []))
            tp = sum(max(0, min(b, f) - max(a, ini)) for a, b in det for ini, f in casos)
            fp = sum(b - a for a, b in det) - tp
            fn = sum(f - ini for ini, f in casos) - tp
            c += (tp, fp, fn, n - tp - fp - fn)
            pred[i] = bool(det)
        filas.append({"variante": v, "nivel": "caracter", "metodo": s, **medidas(*c)})
        filas.append({"variante": v, "nivel": "documento", "metodo": s, **medidas(
            (real & pred).sum(), (~real & pred).sum(), (real & ~pred).sum(), (~real & ~pred).sum())})
t = pd.DataFrame(filas)
t.to_csv(run / "medidas_clasicas.csv", index=False)
(run / "medidas_clasicas.py").write_text(open(__file__).read())
(run / "medidas_clasicas.md").write_text("# Medidas clásicas en la prueba nueva\n\n" + _tabla_md(t) + "\n")
q = t[(t.variante == "mismo_tema")].drop(columns=["variante", "FP", "VP", "FN", "VN"])
for n in ("caracter", "documento"):
    print(n); print(q[q.nivel == n].drop(columns="nivel").sort_values("exactitud_balanceada", ascending=False).round(3).to_string(index=False))
print(t[(t.metodo == "propuesta") & (t.nivel == "documento")][["variante", "sensibilidad", "especificidad", "VP", "FP", "FN", "VN"]].to_string(index=False))
