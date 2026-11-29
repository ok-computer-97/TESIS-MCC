"""Puntos de operación: limitar la falsa alarma por documento (desarrollo, mismo_tema)."""
import json

import numpy as np
import pandas as pd

from pan_estilo import es_propuesta as ep
from pan_estilo.config import Parametros
from pan_estilo.pan11_medidas import unir
from pan_estilo.registro import DIR_EXPERIMENTOS, Corrida
from pan_estilo.reportes import _tabla_md

LIMITES = (0.02, 0.05, 0.10, 0.20, 0.30)

if __name__ == "__main__":
    p = Parametros()
    docs = ep.preparar("desarrollo", "mismo_tema", p.procesos)
    e = json.loads((DIR_EXPERIMENTOS / ep.DESARROLLO / "elecciones.json").read_text())["propuesta"]
    c, g = {k: e[k] for k in ("base", "multi", "clases")}, tuple(e["grupos"])
    pliegue = np.array([d["grupo"] for d in docs])
    probs = [None] * len(docs)
    for k in range(ep.GRUPOS_CV):
        m = ep.entrenar(ep.entrenamiento_pliegue(docs, [], k), c, g, p.semilla + k)
        idx = np.flatnonzero(pliegue == k)
        for i, s in zip(idx, ep.probabilidades(m, [docs[i] for i in idx], c, g)):
            probs[i] = s
    pos = (e["suavizado"], e["hueco"], e["minimo"])
    rejilla = np.unique(np.quantile(np.concatenate(probs), np.linspace(0.5, 0.999, 120)))
    todas = [[ep._detectar_uno(d, s, c["base"], pos, u) for d, s in zip(docs, probs)] for u in rejilla]
    marca = np.array([[bool(x) for x in dets] for dets in todas])
    real = np.array([bool(d["casos"]) for d in docs])

    def umbral(limite, indices):
        """Menor umbral cuya falsa alarma no supera el límite en los documentos indicados."""
        limpios = indices[~real[indices]]
        return int(np.flatnonzero(marca[:, limpios].mean(axis=1) <= limite)[0])

    filas, fijos = [], {}
    for limite in LIMITES:
        dets = [None] * len(docs)
        for k in range(ep.GRUPOS_CV):
            j = umbral(limite, np.flatnonzero(pliegue != k))
            for i in np.flatnonzero(pliegue == k):
                dets[i] = todas[j][i]
        fijos[f"{limite:.2f}"] = float(rejilla[umbral(limite, np.arange(len(docs)))])
        pred = np.array([bool(x) for x in dets])
        tp = marcados = reales = total = tocados = n_casos = 0
        for d, det in zip(docs, dets):
            casos, det = unir(d["casos"]), unir(det)
            tp += sum(max(0, min(b, f) - max(a, i)) for a, b in det for i, f in casos)
            marcados += sum(b - a for a, b in det)
            reales += sum(b - a for a, b in casos)
            total += d["largo"]
            tocados += sum(any(a < f and b > i for a, b in det) for i, f in d["casos"])
            n_casos += len(d["casos"])
        filas.append({
            "limite": limite, "falsa_alarma": float(pred[~real].mean()),
            "documentos_detectados": float(pred[real].mean()),
            "fragmentos_tocados": tocados / n_casos, "texto_detectado": tp / reales,
            "precision_texto": tp / marcados if marcados else 0.0,
            "texto_a_revisar": marcados / total,
            "alertas_ciertas_si_10pct": float(0.1 * pred[real].mean() / (0.1 * pred[real].mean() + 0.9 * pred[~real].mean())),
        })
    t = pd.DataFrame(filas)
    run = Corrida("es-puntos-operacion", "supervisado", "es-tesis",
                  {**p.__dict__, "limites": LIMITES, "nota": "desarrollo"})
    run.guardar_json("umbrales.json", {"suavizado": pos[0], "hueco": pos[1], "minimo": pos[2], "umbral_por_limite": fijos})
    t.to_csv(run.dir / "tabla.csv", index=False)
    (run.dir / "reporte.md").write_text("# Puntos de operación (desarrollo, mismo_tema)\n\n" + _tabla_md(t) + "\n")
    (run.dir / "puntos.py").write_text(open(__file__).read())
    print(t.round(3).to_string(index=False)); print(fijos); print(run.run_id)
