"""Entrena, elige en desarrollo y evalúa una sola vez en documentos no usados."""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from .config import DIR_DATOS, DIR_SALIDAS, Parametros
from .datos import cargar_particion
from .decision import ajustar_umbral
from .evaluacion import bootstrap_f1, conteos_por_documento, metricas
from .experimento_v2 import _ganadora_v1
from .pipeline import _verdad, cronometro
from .registro import DIR_EXPERIMENTOS, Corrida, leer_registro
from .reportes import _tabla_md
from .supervisado import CANDIDATOS, crear_modelo, rasgos

PARTICIONES = {
    "entrenamiento": ("train", 0, 5000),
    "desarrollo": ("train", 5000, 2000),
    "final": ("train", 9250, 1250),
    "validation": ("validation", 0, 0),  # ya vista: solo referencia
}
ETIQUETAS = {"final": "train[9250:10500]", "validation": "validation"}
NOMBRE = "supervisado-pan26"


def _cargar(nivel: str, nombre: str, p: Parametros, prueba: int):
    carpeta, saltar, n = PARTICIONES[nombre]
    if prueba:  # en modo prueba nada sale de la zona de desarrollo
        orden = list(PARTICIONES).index(nombre)
        carpeta, saltar, n = "train", 5000 + orden * prueba, prueba
    # La validación se carga completa y sin barajar, igual que en las corridas anteriores
    return cargar_particion(DIR_DATOS / nivel / carpeta, n, p.semilla, saltar=saltar)


def ejecutar_nivel(nivel: str, p: Parametros, destino: Path, tiempos: list, prueba: int):
    nombre_v1, regla_v1 = _ganadora_v1(nivel)
    if regla_v1 != "global":
        raise RuntimeError("v1 usa una regla no contemplada en este experimento")

    def preparar(nombre):
        docs = _cargar(nivel, nombre, p, prueba)
        with cronometro(tiempos, nivel, f"rasgos ({nombre})"):
            x = rasgos(docs, f"sup-{nivel}-{nombre}", p.procesos, nombre_v1)
        return x, *_verdad(docs)

    x_ent, y_ent, _ = preparar("entrenamiento")
    modelos = {}
    for c in CANDIDATOS:
        with cronometro(tiempos, nivel, f"entrenar {c}"):
            modelos[c] = crear_modelo(c, p.semilla).fit(x_ent[c], y_ent)
    del x_ent

    anterior = joblib.load(DIR_SALIDAS / "modelos" / f"{nivel}.joblib")["modelo"]

    def puntuar(x):
        s = {c: m.predict_proba(x[c])[:, 1] for c, m in modelos.items()}
        s["supervisado_anterior"] = anterior.predict_proba(x["gbm_basico"])[:, 1]
        s["v1"], s["char_3gramas"] = x["v1"], x["char_3gramas"]
        return s

    x_des, y_des, _ = preparar("desarrollo")
    umbrales, f1_des = {}, {}
    for nombre, s in puntuar(x_des).items():
        umbrales[nombre], _, curva = ajustar_umbral(s, y_des, "global")
        f1_des[nombre] = float(curva.max())
    elegido = max(CANDIDATOS, key=f1_des.get)
    del x_des
    joblib.dump(
        {"modelos": modelos, "umbrales": umbrales, "elegido": elegido},
        destino / f"modelos-{nivel}.joblib",
        compress=3,
    )

    filas, contrastes = [], []
    for particion in ("final", "validation"):
        x, y, ids = preparar(particion)
        preds = {n: s > umbrales[n] for n, s in puntuar(x).items()}
        preds["azar_analitico"] = None
        conteos = {
            n: conteos_por_documento(y, v.astype(np.int64), ids)
            for n, v in preds.items()
            if v is not None
        }
        replicas = {n: bootstrap_f1(c, p.replicas_bootstrap, p.semilla) for n, c in conteos.items()}
        pd.DataFrame({"documento": ids, "verdad": y, **{n: preds[n] for n in conteos}}).to_parquet(
            destino / f"predicciones-{nivel}-{particion}.parquet", index=False
        )
        for n, c in conteos.items():
            m = metricas(c.sum(axis=0))
            inf, sup = np.quantile(replicas[n], [0.025, 0.975])
            filas.append(
                {
                    "paradigma": "no_supervisado" if n in ("v1", "char_3gramas") else "supervisado",
                    "particion": ETIQUETAS[particion],
                    "nivel": nivel,
                    "metodo": n,
                    "metrica": "f1_macro",
                    "valor": float(m["f1_macro"]),
                    "ic95_inf": float(inf),
                    "ic95_sup": float(sup),
                    "precision": float(m["precision_cambio"]),
                    "recall": float(m["recall_cambio"]),
                    "notas": ("elegido en desarrollo" if n == elegido else ""),
                }
            )
        pares = (
            ("elegido − supervisado_anterior", elegido, "supervisado_anterior"),
            ("lr_distancias − v1", "lr_distancias", "v1"),
            ("elegido − v1", elegido, "v1"),
            ("gbm_basico − supervisado_anterior", "gbm_basico", "supervisado_anterior"),
        )
        for texto, a, b in pares:
            d = replicas[a] - replicas[b]
            inf, sup = np.quantile(d, [0.025, 0.975])
            puntual = (
                metricas(conteos[a].sum(0))["f1_macro"] - metricas(conteos[b].sum(0))["f1_macro"]
            )
            contrastes.append(
                {
                    "nivel": nivel,
                    "particion": ETIQUETAS[particion],
                    "contraste": texto,
                    "elegido": elegido,
                    "diferencia": float(puntual),
                    "ic95_inf": float(inf),
                    "ic95_sup": float(sup),
                }
            )
    desarrollo = [{"nivel": nivel, "sistema": n, "f1_desarrollo": v} for n, v in f1_des.items()]
    return filas, contrastes, desarrollo


def ejecutar_supervisado(
    niveles: list[str], p: Parametros, prueba: int, verificar: str = "", raiz=DIR_EXPERIMENTOS
) -> Path:
    """`verificar` = run_id anterior: repite la corrida y compara, sin registrar de nuevo."""
    registro = leer_registro(raiz)
    hecho = registro[registro.run_id.astype(str).str.endswith(NOMBRE)]
    if not prueba and not verificar and len(hecho):
        raise SystemExit(
            f"La evaluación final ya se hizo ({hecho.run_id.iloc[0]}). Usa --verificar <run_id> "
            "para reproducirla; para un experimento nuevo escribe otras reglas y otra partición."
        )
    sufijo = "verificacion" if verificar else "prueba" if prueba else NOMBRE
    if prueba or verificar:
        raiz = raiz.parent / "data" / "pruebas"
    corrida = Corrida(
        sufijo,
        "supervisado",
        "pan26",
        {**p.__dict__, "niveles": niveles, "particiones": PARTICIONES, "prueba": prueba},
        raiz,
    )
    tiempos: list = []
    filas, contrastes, desarrollo = [], [], []
    for nivel in niveles:
        f, c, d = ejecutar_nivel(nivel, p, corrida.dir, tiempos, prueba)
        filas += f
        contrastes += c
        desarrollo += d
    corrida.registrar(filas)
    tablas = {
        "contrastes": pd.DataFrame(contrastes),
        "desarrollo": pd.DataFrame(desarrollo),
        "tiempos": pd.DataFrame(tiempos),
    }
    for nombre, t in tablas.items():
        t.to_csv(corrida.dir / f"{nombre}.csv", index=False)
    r = pd.DataFrame(filas)
    texto = ["# Experimento supervisado PAN26", "Reglas en `08_pan26_supervisado.md`."]
    for particion in ETIQUETAS.values():
        t = r[r.particion == particion].pivot(index="metodo", columns="nivel", values="valor")
        texto += [f"## F1 macro: {particion}", _tabla_md(t.reset_index())]
    texto += ["## Contrastes", _tabla_md(tablas["contrastes"])]
    (corrida.dir / "reporte.md").write_text("\n\n".join(texto) + "\n", encoding="utf-8")

    if verificar:
        previo = registro[registro.run_id == verificar]
        claves = ["particion", "nivel", "metodo"]
        union = previo.merge(r, on=claves, suffixes=("_antes", "_ahora"))
        if len(union) != len(r) or not np.allclose(union.valor_antes, union.valor_ahora, atol=1e-9):
            raise SystemExit(f"NO reproduce {verificar}: revisa {corrida.dir}")
        print(f"Reproducido: {len(union)} resultados idénticos a {verificar}")
    return corrida.dir
