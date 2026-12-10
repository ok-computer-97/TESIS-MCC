"""Desarrollo en PAN-PC-10 y evaluación única en PAN-PC-11 (reglas en 04_pan_pc10_desarrollo.md)."""

import json
import time
from multiprocessing import get_context
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from . import pan10_datos, pan11_datos
from .config import DIR_CACHE, Parametros
from .pan10_rasgos import rasgos_documento
from .pan10_sistemas import (
    COMPUERTAS,
    OBERREUTER,
    POSPROCESOS,
    SIN_POSPROCESO,
    aplicar_compuerta,
    compuerta_cv,
    conteos_elegidos,
    elegir,
    entrenar,
    entrenar_compuerta,
    matrices,
    pesos_documento,
    posprocesar,
    predecir,
    probabilidades_cv,
    replica_oberreuter,
    suavizar,
    vacios,
)
from .pan11_experimento import PUBLICADOS, pliegues_por_autor
from .pan11_medidas import medidas_de_conteos
from .pan11_rasgos import TAMANOS, limitar_hilos
from .pan11_sistemas import (
    aplicar,
    conteos,
    detector_stamatatos,
    matriz_conteos,
    mejor_umbral,
    rejilla_no_supervisada,
)
from .registro import DIR_EXPERIMENTOS, RAIZ, Corrida, huella, leer_registro
from .reportes import _tabla_md

MEJORA_MINIMA = 0.005
CORPUS = {"pan10": pan10_datos.cargar_corpus, "pan11": pan11_datos.cargar_corpus}
ESTILO_PASOS = (
    ("E2", "compuerta"),
    ("E3", "multi"),
    ("E4", "clases"),
    ("E5", "estilo"),
)
GRUPOS = ("multi", "clases", "estilo", "palabras")


def preparar(corpus: str, procesos: int, max_docs: int = 0) -> list[dict]:
    """Rasgos de un corpus. El nombre del corpus y la huella del código forman la caché."""
    src = RAIZ / "src" / "pan_estilo"
    archivos = [
        "pan10_rasgos.py",
        "pan11_rasgos.py",
        "pan11_datos.py",
        "analisis_v2.py",
        f"{corpus}_datos.py",
    ]
    rutas = sorted({src / n for n in archivos})
    if corpus == "pan10":
        rutas.append(pan10_datos.SELECCION)
    ruta = DIR_CACHE / f"mejoras-{corpus}-{max_docs}-{huella(rutas)}.joblib"
    if ruta.exists():
        return joblib.load(ruta)
    docs = CORPUS[corpus](max_docs)
    print(f"  Calculando rasgos de {corpus}: {len(docs)} documentos", flush=True)
    orden = sorted(docs, key=lambda d: -d.ruta.stat().st_size)
    inicio, salida = time.time(), []
    with get_context("spawn").Pool(procesos, initializer=limitar_hilos) as pool:
        for i, r in enumerate(pool.imap_unordered(rasgos_documento, orden), 1):
            salida.append(r)
            if i % 500 == 0:
                print(f"    {i}/{len(docs)} ({time.time() - inicio:.0f} s)", flush=True)
    salida.sort(key=lambda r: r["id"])
    DIR_CACHE.mkdir(parents=True, exist_ok=True)
    joblib.dump(salida, ruta)
    print(f"  rasgos: {time.time() - inicio:.0f} s", flush=True)
    return salida


def _bootstrap(c: np.ndarray, pesos: np.ndarray, replicas: int, semilla: int) -> np.ndarray:
    """plagdet por réplica remuestreando documentos (misma semilla = pareado)."""
    n = len(c)
    r = np.random.default_rng(semilla).multinomial(n, np.full(n, 1 / n), size=replicas)
    return medidas_de_conteos(r @ (c * pesos[:, None]))["plagdet"]


class Desarrollo:
    """Evalúa configuraciones en PAN-PC-10 reutilizando probabilidades ya calculadas."""

    def __init__(self, docs: list[dict], p: Parametros):
        self.docs, self.p = docs, p
        self.pesos = pesos_documento(docs)
        self.pliegue = pliegues_por_autor(docs, p.semilla)
        self.sin_nada = vacios(docs)
        self._probs: dict = {}

    def probabilidades(self, base: int, grupos: tuple):
        clave = (base, grupos)
        if clave not in self._probs:
            self._probs[clave] = probabilidades_cv(
                self.docs, self.pesos, self.pliegue, base, grupos, self.p.semilla
            )
        return self._probs[clave]

    def evaluar(self, c: dict) -> dict:
        """Elección de cada partición con las otras nueve; devuelve conteos por documento."""
        grupos = tuple(g for g in GRUPOS if c.get(g))
        probs = self.probabilidades(c["base"], grupos)
        posprocesos = POSPROCESOS if c.get("posproceso") else SIN_POSPROCESO
        _, mats = matrices(self.docs, probs, c["base"], posprocesos, self.p.procesos)
        if c.get("compuerta"):
            p_doc, compuertas = (
                compuerta_cv(probs, self.docs, self.pesos, self.pliegue),
                COMPUERTAS,
            )
        else:
            p_doc, compuertas = np.ones(len(self.docs)), (0.0,)
        salida = np.zeros((len(self.docs), 6), dtype=np.float64)
        for k in range(int(self.pliegue.max()) + 1):
            ajuste = np.flatnonzero(self.pliegue != k)
            prueba = np.flatnonzero(self.pliegue == k)
            e = elegir(mats, self.sin_nada, p_doc, compuertas, ajuste, self.pesos)
            salida[prueba] = conteos_elegidos(mats, self.sin_nada, p_doc, e, prueba)
        m = medidas_de_conteos((salida * self.pesos[:, None]).sum(axis=0))
        bolsa = _bootstrap(salida, self.pesos, self.p.replicas_bootstrap, self.p.semilla)
        return {"bolsa": bolsa, **{k: float(v) for k, v in m.items()}}


def desarrollar(p: Parametros, prueba: int = 0, raiz: Path = DIR_EXPERIMENTOS) -> Path:
    corrida = Corrida(
        "prueba" if prueba else "pan10-desarrollo",
        "supervisado",
        "pan-pc-10",
        {**p.__dict__, "prueba": prueba},
        RAIZ / "data" / "pruebas" if prueba else raiz,
    )
    d = Desarrollo(preparar("pan10", p.procesos, prueba), p)
    filas, pasos = [], []

    def probar(paso: str, nombre: str, c: dict, anterior=None):
        inicio = time.time()
        r = d.evaluar(c)
        inf, sup = np.quantile(r["bolsa"], [0.025, 0.975])
        info = {
            "paso": paso,
            "cambio": nombre,
            "plagdet": r["plagdet"],
            "precision": r["precision"],
            "recall": r["recall"],
            "granularidad": r["granularidad"],
        }
        acepta = None
        if anterior is not None:
            dif = np.quantile(r["bolsa"] - anterior["bolsa"], [0.025, 0.975])
            mejora = r["plagdet"] - anterior["plagdet"]
            acepta = bool(mejora >= MEJORA_MINIMA and dif[0] > 0)
            info |= {
                "diferencia": mejora,
                "dif_inf": float(dif[0]),
                "dif_sup": float(dif[1]),
                "aceptado": acepta,
            }
        pasos.append(info)
        filas.append(
            {
                "particion": "PAN-PC-10 desarrollo (CV 10 por autor, equilibrado)",
                "nivel": "intrinseco",
                "metodo": f"{paso} {nombre}",
                "metrica": "plagdet",
                "valor": r["plagdet"],
                "ic95_inf": float(inf),
                "ic95_sup": float(sup),
                "precision": r["precision"],
                "recall": r["recall"],
                "granularidad": r["granularidad"],
                "notas": json.dumps(c),
            }
        )
        extra = "" if acepta is None else f" dif {info['diferencia']:+.4f} aceptado={acepta}"
        print(
            f"[{paso} {nombre}] plagdet {r['plagdet']:.4f} P {r['precision']:.3f} "
            f"R {r['recall']:.3f} G {r['granularidad']:.3f}{extra} "
            f"({time.time() - inicio:.0f} s)",
            flush=True,
        )
        pd.DataFrame(pasos).to_csv(corrida.dir / "pasos.csv", index=False)
        return r, acepta

    # Enmienda 1: cada tamaño base se compara ya con el posprocesado (E0 y E1 fusionados)
    bases = {t: probar("E0+E1", f"base {t}", {"base": t, "posproceso": True})[0] for t in TAMANOS}
    base = max(bases, key=lambda t: bases[t]["plagdet"])
    config, actual = {"base": base, "posproceso": True}, bases[base]
    for paso, cambio in ESTILO_PASOS:
        candidata = {**config, cambio: True}
        r, acepta = probar(paso, cambio, candidata, actual)
        if acepta:
            config, actual = candidata, r
    con_palabras = {**config, "palabras": True}
    probar("E6", "palabras", con_palabras, actual)

    corrida.registrar(filas)
    corrida.guardar_json("diseno.json", {"solo_estilo": config, "estilo_palabras": con_palabras})
    texto = [
        "# Desarrollo en PAN-PC-10",
        _tabla_md(pd.DataFrame(pasos).fillna("")),
        f"Diseño congelado: `{json.dumps(config)}` y la versión con palabras.",
    ]
    (corrida.dir / "reporte.md").write_text("\n\n".join(texto) + "\n", encoding="utf-8")
    return corrida.dir


def _final_supervisado(dev: Desarrollo, nuevos: list[dict], c: dict, p: Parametros):
    """Entrena y elige en PAN-PC-10; aplica sin cambios a los documentos nuevos."""
    grupos = tuple(g for g in GRUPOS if c.get(g))
    base = c["base"]
    probs = dev.probabilidades(base, grupos)
    posprocesos = POSPROCESOS if c.get("posproceso") else SIN_POSPROCESO
    rejilla, mats = matrices(dev.docs, probs, base, posprocesos, p.procesos)
    if c.get("compuerta"):
        p_doc, compuertas = compuerta_cv(probs, dev.docs, dev.pesos, dev.pliegue), COMPUERTAS
    else:
        p_doc, compuertas = np.ones(len(dev.docs)), (0.0,)
    todos = np.arange(len(dev.docs))
    valor, a, j, g = elegir(mats, dev.sin_nada, p_doc, compuertas, todos, dev.pesos)
    modelo = entrenar(dev.docs, dev.pesos, base, grupos, p.semilla)
    nuevas = predecir(modelo, nuevos, base, grupos)
    if c.get("compuerta"):
        segundo = entrenar_compuerta(probs, dev.docs, dev.pesos)
        p_nuevos = aplicar_compuerta(segundo, nuevas)
    else:
        segundo, p_nuevos = None, np.ones(len(nuevos))
    ancho, hueco, minimo = posprocesos[a]
    umbral = float(rejilla[j])
    dets = [
        posprocesar(d["ventanas"][base]["tramos"], suavizar(s, ancho) > umbral, hueco, minimo)
        if q >= g
        else []
        for d, s, q in zip(nuevos, nuevas, p_nuevos)
    ]
    eleccion = {
        **c,
        "suavizado": ancho,
        "hueco": hueco,
        "minimo": minimo,
        "umbral": umbral,
        "compuerta_umbral": g,
        "plagdet_pan10": valor,
    }
    return dets, eleccion, {"ventanas": modelo, "compuerta": segundo}


def _propuesta_pan10(desarrollo: list[dict], nuevos: list[dict], pesos, procesos: int):
    """`propuesta` de 05_pan_pc11_evaluacion.md con variante y umbral elegidos solo en PAN-PC-10."""
    casos = [d["casos"] for d in desarrollo]
    todos = np.arange(len(desarrollo))
    variantes = rejilla_no_supervisada()["propuesta"]
    mats = Parallel(n_jobs=procesos)(
        delayed(matriz_conteos)(funcion(desarrollo, *args), casos, regla)
        for _, (funcion, *args), regla in variantes
    )
    mejor = None
    for (nombre, (funcion, *args), regla), (rejilla, m) in zip(variantes, mats):
        j, valor = mejor_umbral(m * pesos[None, :, None], todos)
        if mejor is None or valor > mejor[0]:
            mejor = (valor, nombre, funcion, args, regla, float(rejilla[j]))
    valor, nombre, funcion, args, regla, umbral = mejor
    dets = aplicar(funcion(nuevos, *args), regla, umbral)
    return dets, {"variante": nombre, "umbral": umbral, "plagdet_pan10": valor}


def evaluar_final(
    p: Parametros, desde: str, prueba: int = 0, verificar: str = "", raiz=DIR_EXPERIMENTOS
) -> Path:
    registro = leer_registro(raiz)
    hecho = registro[registro.run_id.astype(str).str.endswith("-pan10-final")]
    if not prueba and not verificar and len(hecho):
        raise SystemExit(f"La evaluación final ya se hizo ({hecho.run_id.iloc[0]}).")
    carpeta = (RAIZ / "data" / "pruebas" if prueba else raiz) / desde
    diseno = json.loads((carpeta / "diseno.json").read_text())
    corrida = Corrida(
        "verificacion" if verificar else "prueba" if prueba else "pan10-final",
        "ambos",
        "pan-pc-11",
        {**p.__dict__, "prueba": prueba, "desde": desde, "diseno": diseno},
        RAIZ / "data" / "pruebas" if prueba or verificar else raiz,
    )
    dev = Desarrollo(preparar("pan10", p.procesos, prueba), p)
    nuevos = preparar("pan11", p.procesos, prueba)
    casos = [d["casos"] for d in nuevos]

    sistemas, elecciones = {}, {}
    for nombre, c in diseno.items():
        dets, elecciones[nombre], modelos = _final_supervisado(dev, nuevos, c, p)
        joblib.dump(modelos, corrida.dir / f"modelo_{nombre}.joblib")
        sistemas[nombre] = ("supervisado", dets)
        print(f"  {nombre}: {elecciones[nombre]}", flush=True)
    dets, elecciones["propuesta_pan10"] = _propuesta_pan10(dev.docs, nuevos, dev.pesos, p.procesos)
    sistemas["propuesta_pan10"] = ("no_supervisado", dets)
    sistemas["oberreuter_replica"] = ("no_supervisado", replica_oberreuter(nuevos))
    elecciones["oberreuter_replica"] = OBERREUTER
    sistemas["stamatatos_2009"] = ("no_supervisado", detector_stamatatos(nuevos))

    unos = np.ones(len(nuevos))
    filas, todas, bolsa, valores = [], [], {}, {}
    for nombre, (paradigma, dets) in sistemas.items():
        c = conteos(casos, dets)
        m = {k: float(v) for k, v in medidas_de_conteos(c.sum(axis=0)).items()}
        bolsa[nombre] = _bootstrap(c, unos, p.replicas_bootstrap, p.semilla)
        valores[nombre] = m["plagdet"]
        inf, sup = np.quantile(bolsa[nombre], [0.025, 0.975])
        filas.append(
            {
                "paradigma": paradigma,
                "particion": "PAN-PC-11 (ajustado solo en PAN-PC-10)",
                "nivel": "intrinseco",
                "metodo": nombre,
                "metrica": "plagdet",
                "valor": m["plagdet"],
                "ic95_inf": float(inf),
                "ic95_sup": float(sup),
                "precision": m["precision"],
                "recall": m["recall"],
                "granularidad": m["granularidad"],
                "notas": json.dumps(elecciones.get(nombre, "parámetros del artículo")),
            }
        )
        todas += [
            {"sistema": nombre, "documento": d["id"], "inicio": a, "fin": b}
            for d, tramos in zip(nuevos, dets)
            for a, b in tramos
        ]
    contrastes = []
    for a, b in (("estilo_palabras", "solo_estilo"), ("solo_estilo", "oberreuter_replica")):
        inf, sup = np.quantile(bolsa[a] - bolsa[b], [0.025, 0.975])
        contrastes.append(
            {
                "contraste": f"{a} − {b}",
                "diferencia": valores[a] - valores[b],
                "ic95_inf": float(inf),
                "ic95_sup": float(sup),
            }
        )

    corrida.registrar(filas)
    corrida.guardar_json("elecciones.json", elecciones)
    pd.DataFrame(contrastes).to_csv(corrida.dir / "contrastes.csv", index=False)
    pd.DataFrame(todas).to_parquet(corrida.dir / "detecciones.parquet", index=False)
    r = pd.DataFrame(filas).sort_values("valor", ascending=False)
    publicados = pd.DataFrame(
        PUBLICADOS,
        columns=["sistema", "paradigma", "plagdet", "precision", "recall", "granularidad"],
    )
    columnas = [
        "metodo",
        "paradigma",
        "valor",
        "ic95_inf",
        "ic95_sup",
        "precision",
        "recall",
        "granularidad",
    ]
    texto = [
        "# PAN-PC-11 ajustando solo en PAN-PC-10",
        f"{len(nuevos)} documentos. Reglas en `04_pan_pc10_desarrollo.md`. Métrica de "
        "implementación propia.",
        _tabla_md(r[columnas]),
        "## Cifras publicadas",
        _tabla_md(publicados),
        "## Contrastes (IC 95 %)",
        _tabla_md(pd.DataFrame(contrastes)),
    ]
    (corrida.dir / "reporte.md").write_text("\n\n".join(texto) + "\n", encoding="utf-8")
    if verificar:
        claves = ["particion", "metodo"]
        u = registro[registro.run_id == verificar].merge(
            pd.DataFrame(filas), on=claves, suffixes=("_a", "_b")
        )
        if len(u) != len(filas) or not np.allclose(u.valor_a, u.valor_b, atol=1e-9):
            raise SystemExit(f"NO reproduce {verificar}: revisa {corrida.dir}")
        print(f"Reproducido: {len(u)} resultados idénticos a {verificar}")
    return corrida.dir
