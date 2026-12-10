"""Experimento PAN-PC-11 (reglas y enmienda en 05_pan_pc11_evaluacion.md): validación cruzada por
autor."""

import time
from multiprocessing import get_context
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from .config import DIR_CACHE, Parametros
from .pan11_datos import cargar_corpus
from .pan11_medidas import medidas_de_conteos
from .pan11_rasgos import TAMANOS, limitar_hilos, rasgos_documento
from .pan11_sistemas import (
    aplicar,
    conteos,
    detector_stamatatos,
    marcar_al_azar,
    marcar_todo,
    matriz,
    matriz_conteos,
    mejor_umbral,
    predecir,
    rejilla_no_supervisada,
)
from .registro import DIR_EXPERIMENTOS, RAIZ, Corrida, huella, leer_registro
from .reportes import _tabla_md
from .supervisado import crear_modelo

NOMBRE = "pan11"
PLIEGUES = 10
MODELOS = ("lr_ventanas", "gbm_ventanas")
# Cifras publicadas (plagdet, precisión, cobertura, granularidad) sobre PAN-PC-11
PUBLICADOS = [
    ("Oberreuter et al. (ganador 2011)", "no supervisado", 0.33, 0.31, 0.34, 1.00),
    ("Stamatatos 2009 (base)", "no supervisado", 0.19, 0.14, 0.41, 1.21),
    ("Kestemont et al.", "no supervisado", 0.17, 0.11, 0.43, 1.03),
    ("Akiva", "no supervisado", 0.08, 0.07, 0.13, 1.05),
    ("Rao et al.", "no supervisado", 0.07, 0.08, 0.11, 1.48),
    ("Bensalem et al. 2014, cuadro 2", "supervisado", 0.28, 0.22, 0.50, 1.13),
]


def preparar(procesos: int, max_docs: int = 0) -> list[dict]:
    """Rasgos del corpus, con caché invalidada si cambia el código que los calcula."""
    src = RAIZ / "src" / "pan_estilo"
    sha = huella([src / n for n in ("pan11_rasgos.py", "pan11_datos.py", "analisis_v2.py")])
    ruta = DIR_CACHE / f"pan11-{max_docs}-{sha}.joblib"
    if ruta.exists():
        return joblib.load(ruta)
    docs = cargar_corpus(max_docs)
    print(f"  Calculando rasgos: {len(docs)} documentos", flush=True)
    orden = sorted(docs, key=lambda d: -d.ruta.stat().st_size)  # los grandes primero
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


def pliegues_por_autor(docs: list[dict], semilla: int, n: int = PLIEGUES) -> np.ndarray:
    """Pliegue de cada documento; un autor entero cae en un solo pliegue y quedan equilibrados."""
    autores = [d["autor"] or d["id"] for d in docs]
    nombres, grupo, tamanos = np.unique(autores, return_inverse=True, return_counts=True)
    orden = np.random.default_rng(semilla).permutation(len(nombres))
    orden = orden[np.argsort(-tamanos[orden], kind="stable")]  # primero los autores grandes
    carga = np.zeros(n)
    asignado = np.zeros(len(nombres), dtype=int)
    for g in orden:
        asignado[g] = int(np.argmin(carga))
        carga[asignado[g]] += tamanos[g]
    return asignado[grupo]


def no_supervisados(docs: list[dict], pliegue: np.ndarray, procesos: int):
    """familia -> (detecciones fuera de muestra, elecciones por pliegue)."""
    casos = [d["casos"] for d in docs]
    salida = {}
    for familia, variantes in rejilla_no_supervisada().items():
        # Cada proceso recibe solo tramos y puntuaciones de su variante, no todos los rasgos
        matrices = Parallel(n_jobs=procesos)(
            delayed(matriz_conteos)(funcion(docs, *args), casos, regla)
            for _, (funcion, *args), regla in variantes
        )
        dets: list = [None] * len(docs)
        elecciones = []
        for k in range(int(pliegue.max()) + 1):
            ajuste, prueba = np.flatnonzero(pliegue != k), np.flatnonzero(pliegue == k)
            candidatos = [(*mejor_umbral(m, ajuste)[::-1], v) for v, (_, m) in enumerate(matrices)]
            valor, j, v = max(candidatos, key=lambda c: c[0])
            nombre, (funcion, *args), regla = variantes[v]
            umbral = float(matrices[v][0][j])
            elegidos = [docs[i] for i in prueba]
            # `aplicar` recibe el sistema de los documentos de prueba (cálculo por documento)
            for i, d in zip(prueba, aplicar(funcion(elegidos, *args), regla, umbral)):
                dets[i] = d
            elecciones.append(
                {
                    "familia": familia,
                    "pliegue": k,
                    "variante": nombre,
                    "umbral": umbral,
                    "plagdet_ajuste": valor,
                }
            )
        salida[familia] = (dets, elecciones)
        frecuente = pd.Series([e["variante"] for e in elecciones]).mode()[0]
        print(f"  {familia}: {frecuente}", flush=True)
    return salida


def supervisado(docs: list[dict], pliegue: np.ndarray, semilla: int, procesos: int):
    """Modelo, ventana y umbral se eligen dentro de cada partición de entrenamiento."""
    casos = [d["casos"] for d in docs]
    datos = {}
    for tam in TAMANOS:
        x, y = matriz(docs, tam)
        n = [len(d["ventanas"][tam]["tramos"]) for d in docs]
        datos[tam] = (x, y, np.repeat(np.arange(len(docs)), n))
    dets: list = [None] * len(docs)
    elecciones = []
    for k in range(int(pliegue.max()) + 1):
        inicio = time.time()
        resto = np.random.default_rng(semilla + k).permutation(np.flatnonzero(pliegue != k))
        corte = len(resto) * 4 // 5
        ent, sel = resto[:corte], np.sort(resto[corte:])
        mejor = None
        for tam in TAMANOS:
            x, y, doc = datos[tam]
            filas = np.isin(doc, ent)
            docs_sel = [docs[i] for i in sel]
            for nombre in MODELOS:
                modelo = crear_modelo(nombre, semilla).fit(x[filas], y[filas])
                sistema = predecir(modelo, docs_sel, tam)
                rejilla, m = matriz_conteos(sistema, [casos[i] for i in sel], "global")
                j, valor = mejor_umbral(m, np.arange(len(sel)))
                if mejor is None or valor > mejor[0]:
                    mejor = (valor, nombre, tam, modelo, float(rejilla[j]))
        valor, nombre, tam, modelo, umbral = mejor
        prueba = np.flatnonzero(pliegue == k)
        sistema = predecir(modelo, [docs[i] for i in prueba], tam)
        for i, d in zip(prueba, aplicar(sistema, "global", umbral)):
            dets[i] = d
        elecciones.append(
            {
                "familia": "supervisado",
                "pliegue": k,
                "variante": f"{nombre}|{tam}",
                "umbral": umbral,
                "plagdet_ajuste": valor,
            }
        )
        print(f"  pliegue {k}: {nombre} {tam} ({time.time() - inicio:.0f} s)", flush=True)
    return dets, elecciones


def _replicas(c: np.ndarray, replicas: int, semilla: int) -> np.ndarray:
    """plagdet por réplica, remuestreando documentos (misma semilla = bootstrap pareado)."""
    n = len(c)
    pesos = np.random.default_rng(semilla).multinomial(n, np.full(n, 1 / n), size=replicas)
    return medidas_de_conteos(pesos @ c)["plagdet"]


def ejecutar_pan11(p: Parametros, prueba: int = 0, verificar: str = "", raiz=DIR_EXPERIMENTOS):
    registro = leer_registro(raiz)
    hecho = registro[registro.run_id.astype(str).str.endswith(f"-{NOMBRE}")]
    if not prueba and not verificar and len(hecho):
        raise SystemExit(
            f"PAN-PC-11 ya se evaluó ({hecho.run_id.iloc[0]}). Usa --verificar <run_id> para "
            "reproducirlo; cambiar el método requiere otras reglas y declararlo."
        )
    tiempos = {}

    def medir(nombre, funcion, *args):
        inicio = time.time()
        resultado = funcion(*args)
        tiempos[nombre] = round(time.time() - inicio, 1)
        print(f"[{nombre}] {tiempos[nombre]} s", flush=True)
        return resultado

    sufijo = "verificacion" if verificar else "prueba" if prueba else NOMBRE
    corrida = Corrida(
        sufijo,
        "ambos",
        "pan-pc-11",
        {**p.__dict__, "prueba": prueba, "pliegues": PLIEGUES},
        RAIZ / "data" / "pruebas" if prueba or verificar else raiz,
    )
    docs = medir("rasgos", preparar, p.procesos, prueba)
    casos = [d["casos"] for d in docs]
    pliegue = pliegues_por_autor(docs, p.semilla)

    dets = {
        "stamatatos_2009": ("no_supervisado", "parámetros del artículo", detector_stamatatos(docs)),
        "marcar_todo": ("no_supervisado", "trivial", marcar_todo(docs)),
        "marcar_al_azar": ("no_supervisado", "trivial 6 %", marcar_al_azar(docs, p.semilla)),
    }
    elecciones = []
    for familia, (d, e) in medir(
        "no supervisados", no_supervisados, docs, pliegue, p.procesos
    ).items():
        frecuente = pd.Series([x["variante"] for x in e]).mode()[0]
        dets[familia] = ("no_supervisado", frecuente, d)
        elecciones += e
    d, e = medir("supervisado", supervisado, docs, pliegue, p.semilla, p.procesos)
    dets["supervisado"] = ("supervisado", pd.Series([x["variante"] for x in e]).mode()[0], d)
    elecciones += e

    filas, todas, bolsa = [], [], {}
    for sistema, (paradigma, variante, d) in dets.items():
        c = conteos(casos, d)
        bolsa[sistema] = (c, _replicas(c, p.replicas_bootstrap, p.semilla))
        m = {k: float(v) for k, v in medidas_de_conteos(c.sum(axis=0)).items()}
        inf, sup = np.quantile(bolsa[sistema][1], [0.025, 0.975])
        filas.append(
            {
                "paradigma": paradigma,
                "particion": "PAN-PC-11 (CV 10 por autor)",
                "nivel": "intrinseco",
                "metodo": sistema,
                "metrica": "plagdet",
                "valor": m["plagdet"],
                "ic95_inf": float(inf),
                "ic95_sup": float(sup),
                "precision": m["precision"],
                "recall": m["recall"],
                "granularidad": m["granularidad"],
                "notas": variante,
            }
        )
        todas += [
            {"sistema": sistema, "documento": doc["id"], "pliegue": int(k), "inicio": a, "fin": b}
            for doc, k, tramos in zip(docs, pliegue, d)
            for a, b in tramos
        ]

    contrastes = []
    for a, b in (
        ("propuesta", "stamatatos_2009"),
        ("supervisado", "propuesta"),
        ("tesis_corregida", "tesis_publicada"),
    ):
        dif = bolsa[a][1] - bolsa[b][1]
        inf, sup = np.quantile(dif, [0.025, 0.975])
        puntual = (
            medidas_de_conteos(bolsa[a][0].sum(0))["plagdet"]
            - medidas_de_conteos(bolsa[b][0].sum(0))["plagdet"]
        )
        contrastes.append(
            {
                "contraste": f"{a} − {b}",
                "diferencia": float(puntual),
                "ic95_inf": float(inf),
                "ic95_sup": float(sup),
            }
        )

    corrida.registrar(filas)
    corrida.guardar_json("tiempos.json", tiempos)
    pd.DataFrame(elecciones).to_csv(corrida.dir / "elecciones_por_pliegue.csv", index=False)
    pd.DataFrame(contrastes).to_csv(corrida.dir / "contrastes.csv", index=False)
    pd.DataFrame(todas).to_parquet(corrida.dir / "detecciones.parquet", index=False)
    _reporte(corrida.dir, pd.DataFrame(filas), pd.DataFrame(contrastes), docs)
    if verificar:
        _comparar(registro, verificar, pd.DataFrame(filas), corrida.dir)
    return corrida.dir


def _reporte(destino: Path, r: pd.DataFrame, contrastes: pd.DataFrame, docs: list) -> None:
    publicados = pd.DataFrame(
        PUBLICADOS,
        columns=["sistema", "paradigma", "plagdet", "precision", "recall", "granularidad"],
    )
    t = r.sort_values("valor", ascending=False)
    columnas = [
        "metodo",
        "paradigma",
        "notas",
        "valor",
        "ic95_inf",
        "ic95_sup",
        "precision",
        "recall",
        "granularidad",
    ]
    texto = [
        "# PAN-PC-11: detección intrínseca",
        f"{len(docs)} documentos, {sum(len(d['casos']) for d in docs)} casos. Reglas y enmienda "
        "en `05_pan_pc11_evaluacion.md`. La métrica es una implementación propia de las "
        "definiciones publicadas "
        "(no es el script oficial).",
        "## Resultados de este proyecto (valor = plagdet)",
        "`notas` = variante elegida con más frecuencia entre los pliegues.",
        _tabla_md(t[columnas].assign(notas=t.notas.str.replace("|", " · "))),
        "## Cifras publicadas",
        _tabla_md(publicados),
        "## Contrastes (diferencia de plagdet, IC 95 %)",
        _tabla_md(contrastes),
    ]
    (destino / "reporte.md").write_text("\n\n".join(texto) + "\n", encoding="utf-8")


def _comparar(registro, run_id: str, ahora: pd.DataFrame, destino: Path) -> None:
    claves = ["particion", "metodo"]
    union = registro[registro.run_id == run_id].merge(ahora, on=claves, suffixes=("_a", "_b"))
    if len(union) != len(ahora) or not np.allclose(union.valor_a, union.valor_b, atol=1e-9):
        raise SystemExit(f"NO reproduce {run_id}: revisa {destino}")
    print(f"Reproducido: {len(union)} resultados idénticos a {run_id}")
