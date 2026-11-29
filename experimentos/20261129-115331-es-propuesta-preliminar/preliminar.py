"""Comparación preliminar en los documentos de desarrollo (mismo_tema)."""
import json, numpy as np, pandas as pd
from pan_estilo.config import Parametros
from pan_estilo.es_propuesta import preparar, evaluar_cv, _referencias, ruta_receta
from pan_estilo.es_experimento import medir
from pan_estilo.registro import DIR_EXPERIMENTOS, RAIZ, Corrida
from pan_estilo.reportes import _tabla_md

if __name__ == "__main__":
    p = Parametros()
    docs = preparar("desarrollo", "mismo_tema", p.procesos)
    dev = DIR_EXPERIMENTOS / "20261129-113106-es-propuesta-desarrollo"
    e = json.loads((dev / "elecciones.json").read_text())["propuesta"]
    r = evaluar_cv(docs, {k: e[k] for k in ("base", "multi", "clases")}, tuple(e["grupos"]), p)
    sistemas = {"propuesta (fuera de muestra, CV)": ("supervisado", r["dets"])}
    ref = _referencias(docs, "mismo_tema", p, DIR_EXPERIMENTOS)
    ref.pop("estilo_palabras (reentrenado)")  # entrenado con parte de estas tesis
    sistemas |= ref
    receta = json.loads(ruta_receta("desarrollo").read_text())
    cat = {d["id"]: [c["categoria"] for c in d["variantes"]["mismo_tema"]["casos"]] for d in receta["documentos"]}
    filas, _, _, cribado, bolsa = medir(docs, sistemas, [cat[d["id"]] for d in docs], p)
    a = "propuesta (fuera de muestra, CV)"
    t = pd.DataFrame(filas).merge(pd.DataFrame(cribado), on="metodo").sort_values("valor", ascending=False)
    t["dif_propuesta_inf"] = [np.quantile(bolsa[a] - bolsa[m], 0.025) for m in t.metodo]
    c = Corrida("es-propuesta-preliminar", "ambos", "es-tesis", {**p.__dict__, "nota": "preliminar, no es la prueba final"})
    c.registrar([{**f, "particion": "español desarrollo, comparación preliminar (mismo_tema)", "nivel": "intrinseco", "metrica": "plagdet"} for f in filas])
    t.to_csv(c.dir / "tabla.csv", index=False)
    (c.dir / "preliminar.py").write_text(open(__file__).read())
    (c.dir / "reporte.md").write_text("# Comparación preliminar (documentos de desarrollo)\n\nNo es la prueba final.\n\n" + _tabla_md(t) + "\n")
    print(c.run_id); print(t[["metodo","valor","ic95_inf","ic95_sup","precision","recall","con_insercion_marcados","sin_insercion_marcados","dif_propuesta_inf"]].round(3).to_string(index=False))
