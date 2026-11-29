"""Curva de aprendizaje en desarrollo: mismo diseño, menos documentos de entrenamiento."""
import json, numpy as np, pandas as pd
from pan_estilo import es_propuesta as ep
from pan_estilo.config import Parametros
from pan_estilo.registro import DIR_EXPERIMENTOS, Corrida
from pan_estilo.reportes import _tabla_md

if __name__ == "__main__":
    p = Parametros()
    docs = ep.preparar("desarrollo", "mismo_tema", p.procesos)
    e = json.loads((DIR_EXPERIMENTOS / "20261129-113106-es-propuesta-desarrollo/elecciones.json").read_text())["propuesta"]
    c, g = {k: e[k] for k in ("base", "multi", "clases")}, tuple(e["grupos"])
    completo = ep.entrenar
    run = Corrida("es-curva-aprendizaje", "supervisado", "es-tesis", {**p.__dict__, "fracciones": [0.125, 0.25, 0.5, 1.0], "repeticiones": 3})
    filas = []
    for f in (0.125, 0.25, 0.5, 1.0):
        for rep in range(1 if f == 1 else 3):
            n = []
            def parcial(train, c, g, semilla, f=f, rep=rep):
                i = np.random.default_rng([semilla, rep]).choice(len(train), round(f * len(train)), replace=False)
                n.append(len(i))
                return completo([train[j] for j in sorted(i)], c, g, semilla)
            ep.entrenar = parcial
            r = ep.evaluar_cv(docs, c, g, p)
            filas.append({"fraccion": f, "documentos_entrenamiento": int(np.mean(n)), "repeticion": rep, "plagdet": r["plagdet"], "precision": r["precision"], "recall": r["recall"]})
            print(filas[-1], flush=True)
    t = pd.DataFrame(filas)
    t.to_csv(run.dir / "curva.csv", index=False)
    (run.dir / "curva.py").write_text(open(__file__).read())
    m = t.groupby("documentos_entrenamiento")[["plagdet", "precision", "recall"]].agg(["mean"]).droplevel(1, axis=1).reset_index()
    (run.dir / "reporte.md").write_text("# Curva de aprendizaje (desarrollo, mismo_tema)\n\n" + _tabla_md(m) + "\n")
    print(m.round(3).to_string(index=False)); print(t.groupby("documentos_entrenamiento").plagdet.agg(["min","max"]).round(3)); print(run.run_id)
