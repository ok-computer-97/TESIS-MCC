"""Medidas clásicas (por carácter y por documento) en desarrollo, mismo_tema."""
import json

import numpy as np
import pandas as pd

from pan_estilo.config import Parametros
from pan_estilo.es_propuesta import DESARROLLO, _referencias, evaluar_cv, preparar
from pan_estilo.pan11_medidas import unir
from pan_estilo.registro import DIR_EXPERIMENTOS, Corrida
from pan_estilo.reportes import _tabla_md


def largo(tramos):
    return sum(b - a for a, b in tramos)


def medidas(tp, fp, fn, tn):
    d = lambda a, b: a / b if b else 0.0
    sens, esp, prec = d(tp, tp + fn), d(tn, tn + fp), d(tp, tp + fp)
    return {"exactitud": d(tp + tn, tp + fp + fn + tn), "sensibilidad": sens,
            "especificidad": esp, "precision": prec, "f1": d(2 * prec * sens, prec + sens),
            "exactitud_balanceada": (sens + esp) / 2, "VP": tp, "FP": fp, "FN": fn, "VN": tn}


if __name__ == "__main__":
    p = Parametros()
    docs = preparar("desarrollo", "mismo_tema", p.procesos)
    e = json.loads((DIR_EXPERIMENTOS / DESARROLLO / "elecciones.json").read_text())["propuesta"]
    r = evaluar_cv(docs, {k: e[k] for k in ("base", "multi", "clases")}, tuple(e["grupos"]), p)
    ref = _referencias(docs, "mismo_tema", p, DIR_EXPERIMENTOS)
    ref.pop("estilo_palabras (reentrenado)")  # entrenado con parte de estas tesis
    sistemas = {"propuesta (CV)": r["dets"], **{k: v[1] for k, v in ref.items()},
                "no_marcar_nada": [[] for _ in docs]}
    texto, documento = [], []
    for nombre, dets in sistemas.items():
        c = np.zeros(4)
        for d, det in zip(docs, dets):
            casos, det = unir(d["casos"]), unir(det)
            tp = sum(max(0, min(b, f) - max(a, i)) for a, b in det for i, f in casos)
            fp, fn = largo(det) - tp, largo(casos) - tp
            c += (tp, fp, fn, d["largo"] - tp - fp - fn)
        texto.append({"metodo": nombre, **medidas(*c)})
        real = np.array([bool(d["casos"]) for d in docs])
        pred = np.array([bool(x) for x in dets])
        documento.append({"metodo": nombre, **medidas(
            int((real & pred).sum()), int((~real & pred).sum()),
            int((real & ~pred).sum()), int((~real & ~pred).sum()))})
    run = Corrida("es-medidas-clasicas", "ambos", "es-tesis",
                  {**p.__dict__, "nota": "desarrollo, no es la prueba final"})
    partes = ["# Medidas clásicas en desarrollo (mismo_tema)", "No es la prueba final."]
    for nombre, filas in (("por_caracter", texto), ("por_documento", documento)):
        t = pd.DataFrame(filas).sort_values("exactitud_balanceada", ascending=False)
        t.to_csv(run.dir / f"{nombre}.csv", index=False)
        partes += [f"## {nombre}", _tabla_md(t)]
        print(nombre)
        print(t.drop(columns=["VP", "FP", "FN", "VN"]).round(3).to_string(index=False))
        print(t[t.metodo == "propuesta (CV)"][["VP", "FP", "FN", "VN"]].to_string(index=False))
    (run.dir / "reporte.md").write_text("\n\n".join(partes) + "\n")
    (run.dir / "medidas.py").write_text(open(__file__).read())
    print(run.run_id)
