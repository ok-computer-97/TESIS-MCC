"""Controles de la enmienda 5 de 03_metodo_evaluado_y_enmiendas.md (C2, C3, C4, C5 y C6), todos
exploratorios.

Reutiliza los rasgos ya calculados y el procedimiento de `es_propuesta.evaluar_cv`, con tres
puntos abiertos: qué columnas entran, cómo se pesan las ventanas y qué posprocesados se prueban.
Con las opciones por defecto reproduce el punto de partida M0 de `es-propuesta-mejoras`.
"""

import csv
import hashlib
import json
import time
from multiprocessing import get_context
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from .config import DIR_CACHE, Parametros
from .es_construccion import VARIANTES
from .es_experimento import detectar
from .es_propuesta import (
    DIR_CORPUS,
    MAX_VENTANAS,
    crear_clasificador,
    preparar,
    ruta_receta,
)
from .pan10_experimento import _bootstrap
from .pan10_sistemas import (
    POSPROCESOS,
    conteos_elegidos,
    elegir,
    matrices,
    pesos_documento,
    posprocesar,
    replica_oberreuter,
)
from .pan11_datos import leer_documento
from .pan11_medidas import conteos_documento, medidas_de_conteos, unir
from .pan11_rasgos import NOMBRES
from .pan11_sistemas import conteos, detector_stamatatos, etiquetas_ventana, z
from .registro import DIR_EXPERIMENTOS, RAIZ, Corrida, huella
from .reportes import _tabla_md

MEJORAS = "20261129-121922-es-propuesta-mejoras"
FINAL = "20261129-151648-es-propuesta-final"
SEMILLAS = (42, 43, 44)
CONFIG = {"base": 400, "multi": False, "clases": True}
EXTRAS = ("clases", "estilo", "palabras")
# C3: columnas retiradas en cada ablación (vistas de `x` y bloques extra)
ABLACIONES = {
    "completo": set(),
    "sin_ngramas_pos": {"pos", "pos3"},
    "sin_etiquetador": {"pos", "pos3", "funcsec", "mascara"},
    "sin_superficie": {"car", "punt", "func", "estilo", "clases", "palabras"},
}
HUECOS, MINIMOS = (0, 2000, 10000), (0, 1500, 4000)


# ---------------------------------------------------------------- rasgos y pesos


def matriz(d: dict, fuera: set = frozenset(), clave: str = "ventanas") -> np.ndarray:
    """Como `es_propuesta.rasgos` con CONFIG y todos los grupos, sin las columnas de `fuera`."""
    v = d[clave][400] if clave == "ventanas" else d[clave]
    columnas = [i for i, n in enumerate(NOMBRES) if n.split("_")[0] not in fuera]
    x = np.ascontiguousarray(v["x"][:, columnas], dtype=np.float32)
    salida = [x, z(x), np.full((len(x), 1), np.log1p(len(x)), dtype=np.float32)]
    for nombre in EXTRAS:
        if nombre not in fuera:
            y = v[nombre].astype(np.float32)
            salida += [y, z(y)]
    return np.hstack(salida)


def pesos_ventana(docs: list[dict], esquema: str, clave: str = "ventanas") -> np.ndarray:
    """Peso de cada ventana. `actual`: el del documento repetido; `normalizado`: dividido por
    el número de ventanas del documento y multiplicado por la media de ventanas."""
    n = np.array([len(_ventanas(d, clave)["tramos"]) for d in docs])
    pesos = pesos_documento(docs)
    if esquema == "normalizado":
        pesos = pesos * n.mean() / np.maximum(n, 1)
    elif esquema != "actual":
        raise ValueError(esquema)
    return np.repeat(pesos, n)


def _ventanas(d: dict, clave: str) -> dict:
    return d[clave][400] if clave == "ventanas" else d[clave]


def _etiquetas(d: dict, clave: str) -> np.ndarray:
    if clave == "ventanas":
        return etiquetas_ventana(d, 400)
    return etiquetas_ventana({**d, "ventanas": {400: d[clave]}}, 400)


def entrenar(docs, semilla: int, fuera=frozenset(), esquema="actual", clave="ventanas"):
    x = np.vstack([matriz(d, fuera, clave) for d in docs])
    y = np.concatenate([_etiquetas(d, clave) for d in docs])
    w = pesos_ventana(docs, esquema, clave)
    if len(y) > MAX_VENTANAS:
        raise ValueError("más ventanas que el máximo: no previsto en estos controles")
    return crear_clasificador("actual", semilla).fit(x, y, sample_weight=w)


def probabilidades(modelo, docs, fuera=frozenset(), clave="ventanas") -> list[np.ndarray]:
    return [
        modelo.predict_proba(matriz(d, fuera, clave))[:, 1].astype(np.float32)
        if len(_ventanas(d, clave)["tramos"])
        else np.zeros(0, dtype=np.float32)
        for d in docs
    ]


# ---------------------------------------------------------------- CV de desarrollo


def probabilidades_cv(docs, semilla: int, fuera=frozenset(), esquema="actual", clave="ventanas"):
    """Como `es_propuesta.evaluar_cv`: el grupo k se predice con un modelo de los demás."""
    pliegue = np.array([d["grupo"] for d in docs])
    probs: list = [None] * len(docs)
    for k in np.unique(pliegue):
        ent = [d for d in docs if d["grupo"] != k]
        modelo = entrenar(ent, semilla + int(k), fuera, esquema, clave)
        prueba = np.flatnonzero(pliegue == k)
        for i, s in zip(prueba, probabilidades(modelo, [docs[i] for i in prueba], fuera, clave)):
            probs[i] = s
    return probs


def elegir_cv(docs, probs, posprocesos, p: Parametros, clave="ventanas") -> dict:
    """Umbral y posprocesado de cada grupo elegidos en los otros; elección final con todos."""
    pliegue = np.array([d["grupo"] for d in docs])
    base_docs = [{**d, "ventanas": {400: _ventanas(d, clave)}} for d in docs]
    rejilla, mats = matrices(base_docs, probs, 400, posprocesos, p.procesos)
    pesos = pesos_documento(docs)
    nada = np.array([conteos_documento(d["casos"], []) for d in docs], dtype=np.float32)
    unos = np.ones(len(docs))
    salida, dets = np.zeros((len(docs), 6)), [[] for _ in docs]
    for k in np.unique(pliegue):
        ajuste, prueba = np.flatnonzero(pliegue != k), np.flatnonzero(pliegue == k)
        e = elegir(mats, nada, unos, (0.0,), ajuste, pesos)
        salida[prueba] = conteos_elegidos(mats, nada, unos, e, prueba)
        ancho, hueco, minimo = posprocesos[e[1]]
        for i in prueba:
            dets[i] = detectar(
                [base_docs[i]],
                [probs[i]],
                {
                    "base": 400,
                    "suavizado": ancho,
                    "hueco": hueco,
                    "minimo": minimo,
                    "umbral": float(rejilla[e[2]]),
                },
            )[0]
    todos = elegir(mats, nada, unos, (0.0,), np.arange(len(docs)), pesos)
    ancho, hueco, minimo = posprocesos[todos[1]]
    eleccion = {
        "base": 400,
        "suavizado": ancho,
        "hueco": hueco,
        "minimo": minimo,
        "umbral": float(rejilla[todos[2]]),
    }
    m = {k: float(v) for k, v in medidas_de_conteos((salida * pesos[:, None]).sum(0)).items()}
    bolsa = _bootstrap(salida, pesos, p.replicas_bootstrap, p.semilla)
    return {"bolsa": bolsa, "dets": dets, "eleccion": eleccion, "conteos": salida, **m}


# ---------------------------------------------------------------- medidas


def localizacion(docs: list[dict], dets: list) -> dict:
    """Exceso de caracteres, error de frontera, segmentos falsos y triaje documental (C4)."""
    exceso, marcados, errores_i, errores_f, falsos, largos_falsos = [], [], [], [], [], []
    con = np.array([bool(d["casos"]) for d in docs])
    marcado = np.array([bool(x) for x in dets])
    for d, det in zip(docs, dets, strict=True):
        union = unir([tuple(t) for t in det])
        total = sum(b - a for a, b in union)
        dentro = sum(max(0, min(b, f) - max(a, i)) for a, b in union for i, f in unir(d["casos"]))
        exceso.append(total - dentro)
        marcados.append(total)
        n_falsos = 0
        for a, b in det:
            if not any(a < f and b > i for i, f in d["casos"]):
                n_falsos += 1
                largos_falsos.append(b - a)
        falsos.append(n_falsos)
        for i, f in d["casos"]:
            toca = [(a, b) for a, b in det if a < f and b > i]
            if toca:
                errores_i.append(abs(min(a for a, _ in toca) - i))
                errores_f.append(abs(max(b for _, b in toca) - f))
    tp, fn = (marcado & con).sum(), (~marcado & con).sum()
    fp, tn = (marcado & ~con).sum(), (~marcado & ~con).sum()

    def q(v, x):
        return float(np.quantile(v, x)) if len(v) else float("nan")

    return {
        "exceso_caracteres_total": int(np.sum(exceso)),
        "exceso_por_documento": float(np.mean(exceso)),
        "fraccion_marcada_fuera": float(np.sum(exceso) / max(np.sum(marcados), 1)),
        "error_inicio_mediana": q(errores_i, 0.5),
        "error_inicio_p90": q(errores_i, 0.9),
        "error_fin_mediana": q(errores_f, 0.5),
        "error_fin_p90": q(errores_f, 0.9),
        "segmentos_falsos_por_documento": float(np.mean(falsos)),
        "largo_segmento_falso_mediana": q(largos_falsos, 0.5),
        "triaje_sensibilidad": float(tp / max(tp + fn, 1)),
        "triaje_especificidad": float(tn / max(tn + fp, 1)),
        "triaje_precision": float(tp / max(tp + fp, 1)),
    }


def medir(docs, dets, p: Parametros) -> tuple[dict, np.ndarray]:
    c = conteos([d["casos"] for d in docs], dets)
    m = {k: float(v) for k, v in medidas_de_conteos(c.sum(axis=0)).items()}
    bolsa = _bootstrap(c, np.ones(len(docs)), p.replicas_bootstrap, p.semilla)
    inf, sup = np.quantile(bolsa, [0.025, 0.975])
    return {**m, "ic95_inf": float(inf), "ic95_sup": float(sup)}, bolsa


def diferencia(a: np.ndarray, b: np.ndarray, va: float, vb: float) -> dict:
    inf, sup = np.quantile(a - b, [0.025, 0.975])
    return {"diferencia": va - vb, "dif_inf": float(inf), "dif_sup": float(sup)}


def posprocesar_tramos(dets: list, hueco: int, minimo: int) -> list:
    """Unión de huecos y mínimo aplicados a detecciones ya hechas (posprocesado común)."""
    if not dets:
        return []
    t = np.array(sorted(dets))
    return posprocesar(t, np.ones(len(t), dtype=bool), hueco, minimo)


# ---------------------------------------------------------------- datos


def datos(p: Parametros) -> tuple[list[dict], dict[str, list[dict]]]:
    desarrollo = preparar("desarrollo", "mismo_tema", p.procesos)
    prueba = {v: preparar("prueba_nueva", v, p.procesos) for v in VARIANTES}
    return desarrollo, prueba


def eleccion_registrada() -> dict:
    return json.loads((DIR_EXPERIMENTOS / MEJORAS / "elecciones.json").read_text())


def _corrida(nombre: str, p: Parametros, extra: dict | None = None) -> Corrida:
    return Corrida(
        nombre,
        "supervisado",
        "es-tesis",
        {**p.__dict__, "enmienda": "5", "exploratorio": True, **(extra or {})},
    )


def _guardar(corrida: Corrida, tablas: dict, titulo: str, notas: list[str]) -> Path:
    texto = [
        f"# {titulo}",
        "Enmienda 5 de `03_metodo_evaluado_y_enmiendas.md`. **Análisis exploratorio**, "
        "posterior a la prueba final; no cambia el veredicto registrado.",
        *notas,
    ]
    for nombre, t in tablas.items():
        t = pd.DataFrame(t)
        t.to_csv(corrida.dir / f"{nombre}.csv", index=False)
        texto += [f"## {nombre}", _tabla_md(t.round(4))]
    (corrida.dir / "reporte.md").write_text("\n\n".join(texto) + "\n", encoding="utf-8")
    print(f"Listo: {corrida.dir / 'reporte.md'}", flush=True)
    return corrida.dir


# ---------------------------------------------------------------- C2 y C3


def variantes_modelo(p: Parametros, nombre: str, variantes: dict[str, dict]) -> Path:
    """Variantes del modelo frente al completo actual: CV con semillas y prueba secundaria.

    `variantes`: {nombre: {"fuera": set, "esquema": str}}; la primera es la referencia.
    """
    corrida = _corrida(
        nombre,
        p,
        {
            "variantes": {
                k: {"fuera": sorted(v["fuera"]), "esquema": v["esquema"]}
                for k, v in variantes.items()
            }
        },
    )
    desarrollo, prueba = datos(p)
    ref = next(iter(variantes))
    cv, finales, filas_cv, filas_prueba = {}, {}, [], []
    for semilla in SEMILLAS:
        for v, opc in variantes.items():
            inicio = time.time()
            probs = probabilidades_cv(desarrollo, semilla, opc["fuera"], opc["esquema"])
            r = elegir_cv(desarrollo, probs, POSPROCESOS, p)
            cv[(v, semilla)] = r
            fila = {
                "semilla": semilla,
                "variante": v,
                "plagdet": r["plagdet"],
                "precision": r["precision"],
                "recall": r["recall"],
                "granularidad": r["granularidad"],
                "eleccion": json.dumps(r["eleccion"]),
            }
            if v != ref:
                b = cv[(ref, semilla)]
                fila |= diferencia(r["bolsa"], b["bolsa"], r["plagdet"], b["plagdet"])
            filas_cv.append(fila)
            print(
                f"[{nombre} cv s{semilla} {v}] {r['plagdet']:.4f} ({time.time() - inicio:.0f} s)",
                flush=True,
            )
    # Prueba (lectura secundaria): modelo con todo el desarrollo y la elección de la semilla 42
    for v, opc in variantes.items():
        modelo = entrenar(desarrollo, 42, opc["fuera"], opc["esquema"])
        e = cv[(v, 42)]["eleccion"]
        for variante, docs in prueba.items():
            dets = detectar(docs, probabilidades(modelo, docs, opc["fuera"]), e)
            m, bolsa = medir(docs, dets, p)
            finales[(v, variante)] = (m, bolsa)
            fila = {"variante_prueba": variante, "variante": v, **m}
            if v != ref:
                mb, bb = finales[(ref, variante)]
                fila |= diferencia(bolsa, bb, m["plagdet"], mb["plagdet"])
            filas_prueba.append(fila)
    t = pd.DataFrame(filas_cv)
    media = t.groupby("variante", sort=False)[["plagdet", "diferencia"]].mean().reset_index()
    return _guardar(
        corrida,
        {"desarrollo_cv": filas_cv, "desarrollo_media_semillas": media, "prueba": filas_prueba},
        nombre,
        [],
    )


def pesos(p: Parametros) -> Path:
    return variantes_modelo(
        p,
        "es-control-pesos",
        {
            "actual": {"fuera": set(), "esquema": "actual"},
            "normalizado": {"fuera": set(), "esquema": "normalizado"},
        },
    )


def ablaciones(p: Parametros) -> Path:
    return variantes_modelo(
        p,
        "es-control-ablaciones",
        {k: {"fuera": v, "esquema": "actual"} for k, v in ABLACIONES.items()},
    )


# ---------------------------------------------------------------- C4


def _referencias_crudas(docs) -> dict[str, list]:
    """Salida propia, sin unir huecos ni mínimo, de las referencias sin entrenamiento."""
    return {
        "oberreuter_replica": replica_oberreuter(docs),
        "stamatatos_2009": detector_stamatatos(docs),
    }


def posproceso(p: Parametros) -> Path:
    corrida = _corrida("es-control-posproceso", p)
    desarrollo, prueba = datos(p)
    registrada = eleccion_registrada()
    modelos = {"propuesta": set(), "propuesta_sin_gramatical": {"pos", "pos3"}}
    # Probabilidades de CV (semilla 42), las mismas para todas las condiciones
    probs_cv = {n: probabilidades_cv(desarrollo, 42, f) for n, f in modelos.items()}
    finales = {n: entrenar(desarrollo, 42, f) for n, f in modelos.items()}
    probs_prueba = {
        (n, v): probabilidades(finales[n], docs, modelos[n])
        for n in modelos
        for v, docs in prueba.items()
    }

    # Par común: mayor plagdet medio de los cuatro métodos en desarrollo
    crudas_dev = _referencias_crudas(desarrollo)
    pesos_dev = pesos_documento(desarrollo)
    rejilla_comun, filas_eleccion = [], []
    for h in HUECOS:
        for mn in MINIMOS:
            valores = {}
            for n in modelos:
                valores[n] = elegir_cv(desarrollo, probs_cv[n], [(1, h, mn)], p)["plagdet"]
            for n, dets in crudas_dev.items():
                c = conteos(
                    [d["casos"] for d in desarrollo], [posprocesar_tramos(x, h, mn) for x in dets]
                )
                valores[n] = float(medidas_de_conteos((c * pesos_dev[:, None]).sum(0))["plagdet"])
            media = float(np.mean(list(valores.values())))
            rejilla_comun.append((media, h, mn))
            filas_eleccion.append({"hueco": h, "minimo": mn, **valores, "media": media})
    _, h_comun, m_comun = max(rejilla_comun)
    print(
        f"Posprocesado común elegido en desarrollo: hueco {h_comun}, mínimo {m_comun}", flush=True
    )

    condiciones = {
        "nativa": None,
        "sin_posproceso": [(1, 0, 0)],
        "comun": [(1, h_comun, m_comun)],
    }
    filas, filas_loc, bolsas = [], [], {}
    for cond, pp in condiciones.items():
        elecciones = {}
        for n in modelos:
            elecciones[n] = (
                registrada[n]
                if pp is None
                else elegir_cv(desarrollo, probs_cv[n], pp, p)["eleccion"]
            )
        for variante, docs in prueba.items():
            sistemas = {
                n: detectar(docs, probs_prueba[(n, variante)], elecciones[n]) for n in modelos
            }
            crudas = _referencias_crudas(docs)
            for n, dets in crudas.items():
                sistemas[n] = (
                    dets
                    if cond != "comun"
                    else [posprocesar_tramos(x, h_comun, m_comun) for x in dets]
                )
            for n, dets in sistemas.items():
                m, bolsa = medir(docs, dets, p)
                bolsas[(cond, variante, n)] = (m, bolsa)
                filas.append(
                    {
                        "condicion": cond,
                        "variante": variante,
                        "metodo": n,
                        **m,
                        "eleccion": json.dumps(elecciones.get(n, {})),
                    }
                )
                filas_loc.append(
                    {
                        "condicion": cond,
                        "variante": variante,
                        "metodo": n,
                        **localizacion(docs, dets),
                    }
                )
    contrastes = []
    for variante in prueba:
        for cond in condiciones:
            for b in ("oberreuter_replica", "stamatatos_2009", "propuesta_sin_gramatical"):
                ma, ba = bolsas[(cond, variante, "propuesta")]
                mb, bb = bolsas[(cond, variante, b)]
                contrastes.append(
                    {
                        "variante": variante,
                        "condicion": cond,
                        "contraste": f"propuesta − {b}",
                        **diferencia(ba, bb, ma["plagdet"], mb["plagdet"]),
                    }
                )

    # Sensibilidad en prueba: rejilla completa, umbral de la propuesta fijo (el de la CV sin pp)
    sensibilidad = []
    umbral_crudo = elegir_cv(desarrollo, probs_cv["propuesta"], [(1, 0, 0)], p)["eleccion"]
    for variante, docs in prueba.items():
        crudas = {
            "propuesta": detectar(docs, probs_prueba[("propuesta", variante)], umbral_crudo),
            **_referencias_crudas(docs),
        }
        for h in HUECOS:
            for mn in MINIMOS:
                for n, dets in crudas.items():
                    m, _ = medir(docs, [posprocesar_tramos(x, h, mn) for x in dets], p)
                    sensibilidad.append(
                        {"variante": variante, "metodo": n, "hueco": h, "minimo": mn, **m}
                    )
    return _guardar(
        corrida,
        {
            "eleccion_comun_desarrollo": filas_eleccion,
            "resultados": filas,
            "localizacion": filas_loc,
            "contrastes": contrastes,
            "sensibilidad_prueba": sensibilidad,
        },
        "Posprocesamiento y localización (C4)",
        [
            f"Posprocesado común elegido en desarrollo: hueco {h_comun}, "
            f"mínimo {m_comun} caracteres."
        ],
    )


# ---------------------------------------------------------------- C5


def subgrupos(p: Parametros) -> Path:
    corrida = _corrida("es-control-subgrupos", p)
    receta = json.loads(ruta_receta("prueba_nueva").read_text(encoding="utf-8"))
    info = {d["id"]: d for d in receta["documentos"]}
    tabla = pd.read_parquet(DIR_EXPERIMENTOS / FINAL / "detecciones.parquet")
    metodos = ("propuesta", "oberreuter_replica", "stamatatos_2009", "marcar_todo")
    with (DIR_CORPUS.parent / "descargas.csv").open(encoding="utf-8") as f:
        areas = {x["clave"]: x["area"] for x in csv.DictReader(f)}
    filas, emparejamiento = [], []
    for variante in VARIANTES:
        docs = [
            {"id": r.stem, "casos": leer_documento(r).casos}
            for r in sorted((DIR_CORPUS / "prueba_nueva" / "prueba_nueva" / variante).glob("*.xml"))
        ]
        largos = np.array([info[d["id"]]["palabras"] for d in docs])
        tercio = np.searchsorted(np.quantile(largos, [1 / 3, 2 / 3]), largos)
        grupos = {
            "area": [f"área {info[d['id']]['area'][0]}" for d in docs],
            "repositorio": [info[d["id"]]["anfitriona"].split("_")[0] for d in docs],
            "longitud_documento": [("cortos", "medios", "largos")[t] for t in tercio],
        }
        t = tabla[tabla.variante == variante]
        for metodo in metodos:
            s = t[t.sistema == metodo]
            por_doc = {doc: list(zip(g.inicio, g.fin)) for doc, g in s.groupby("documento")}
            dets = [por_doc.get(d["id"], []) for d in docs]
            c = conteos([d["casos"] for d in docs], dets)
            for criterio, etiquetas in grupos.items():
                etiquetas = np.array(etiquetas)
                for g in sorted(set(etiquetas)):
                    sel = etiquetas == g
                    m = medidas_de_conteos(c[sel].sum(axis=0))
                    bolsa = _bootstrap(c[sel], np.ones(sel.sum()), p.replicas_bootstrap, p.semilla)
                    inf, sup = np.quantile(bolsa, [0.025, 0.975])
                    filas.append(
                        {
                            "variante": variante,
                            "metodo": metodo,
                            "criterio": criterio,
                            "grupo": g,
                            "documentos": int(sel.sum()),
                            "con_insercion": int(
                                sum(bool(d["casos"]) for d, x in zip(docs, sel) if x)
                            ),
                            "plagdet": float(m["plagdet"]),
                            "ic95_inf": float(inf),
                            "ic95_sup": float(sup),
                            "precision": float(m["precision"]),
                            "recall": float(m["recall"]),
                        }
                    )
        pares = [
            (d["area"], c) for d in receta["documentos"] for c in d["variantes"][variante]["casos"]
        ]
        emparejamiento.append(
            {
                "variante": variante,
                "casos": len(pares),
                "misma_area_dos_niveles": int(sum(areas[c["donante"]] == a for a, c in pares)),
                "misma_area_un_nivel": int(sum(areas[c["donante"]][0] == a[0] for a, c in pares)),
                "reserva_area_un_nivel": int(sum(c["reserva"] for _, c in pares)),
            }
        )
    return _guardar(
        corrida,
        {"subgrupos": filas, "emparejamiento": emparejamiento},
        "Resultados por subgrupo (C5)",
        ["Con las detecciones registradas de la prueba final; no se recalcula nada."],
    )


# ---------------------------------------------------------------- C6


def preparar_sin_ventana(nombre: str, variante: str, procesos: int) -> list[dict]:
    """Rasgos de 400 palabras con el perfil actual y sin la ventana, con caché propia."""
    from .es_rasgos import activar
    from .rasgos_sin_ventana import rasgos_ambos

    receta = json.loads(ruta_receta(nombre).read_text(encoding="utf-8"))
    src = RAIZ / "src" / "pan_estilo"
    archivos = [
        "analisis_v2.py",
        "es_rasgos.py",
        "pan10_rasgos.py",
        "pan11_datos.py",
        "pan11_rasgos.py",
        "rasgos_sin_ventana.py",
    ]
    sha = huella([*(src / n for n in archivos), ruta_receta(nombre), RAIZ / "uv.lock"])
    cache = DIR_CACHE / f"lwo-{nombre}-{variante}-{sha}.joblib"
    if cache.exists():
        return joblib.load(cache)
    rutas, grupo = [], {}
    for d in receta["documentos"]:
        ruta = DIR_CORPUS / nombre / d["parte"] / variante / f"{d['id']}.txt"
        if hashlib.sha256(ruta.read_bytes()).hexdigest() != d["variantes"][variante]["sha256"]:
            raise SystemExit(f"{ruta} no coincide con la receta")
        rutas.append(ruta.with_suffix(".xml"))
        grupo[d["id"]] = int(d["parte"][-1]) if d["parte"].startswith("grupo") else 0
    inicio = time.time()
    with get_context("spawn").Pool(procesos, initializer=activar) as pool:
        salida = sorted(
            pool.imap_unordered(rasgos_ambos, [leer_documento(r) for r in rutas]),
            key=lambda r: r["id"],
        )
    for r in salida:
        r["grupo"] = grupo[r["id"]]
    print(
        f"  rasgos con y sin ventana de {nombre}/{variante}: {time.time() - inicio:.0f} s",
        flush=True,
    )
    joblib.dump(salida, cache)
    return salida


def sin_ventana(p: Parametros) -> Path:
    corrida = _corrida("es-control-sin-ventana", p)
    desarrollo = preparar_sin_ventana("desarrollo", "mismo_tema", p.procesos)
    prueba = {v: preparar_sin_ventana("prueba_nueva", v, p.procesos) for v in VARIANTES}
    tiempos = pd.DataFrame(
        [
            {"conjunto": n, **d["tiempos"]}
            for n, docs in (
                ("desarrollo", desarrollo),
                *((f"prueba {v}", x) for v, x in prueba.items()),
            )
            for d in docs
        ]
    )
    filas_cv, filas_prueba, acuerdo, cv, finales = [], [], [], {}, {}
    for semilla in SEMILLAS:
        for clave in ("actual", "sin_ventana"):
            inicio = time.time()
            r = elegir_cv(
                desarrollo,
                probabilidades_cv(desarrollo, semilla, clave=clave),
                POSPROCESOS,
                p,
                clave,
            )
            cv[(clave, semilla)] = r
            fila = {
                "semilla": semilla,
                "perfil": clave,
                "plagdet": r["plagdet"],
                "precision": r["precision"],
                "recall": r["recall"],
                "eleccion": json.dumps(r["eleccion"]),
            }
            if clave == "sin_ventana":
                b = cv[("actual", semilla)]
                fila |= diferencia(r["bolsa"], b["bolsa"], r["plagdet"], b["plagdet"])
            filas_cv.append(fila)
            print(
                f"[sin ventana cv s{semilla} {clave}] {r['plagdet']:.4f} "
                f"({time.time() - inicio:.0f} s)",
                flush=True,
            )
    for clave in ("actual", "sin_ventana"):
        inicio = time.time()
        modelo = entrenar(desarrollo, 42, clave=clave)
        e = cv[(clave, 42)]["eleccion"]
        for variante, docs in prueba.items():
            base = [{**d, "ventanas": {400: d[clave]}} for d in docs]
            dets = detectar(base, probabilidades(modelo, docs, clave=clave), e)
            m, bolsa = medir(docs, dets, p)
            finales[(clave, variante)] = (m, bolsa, dets)
            fila = {
                "variante_prueba": variante,
                "perfil": clave,
                **m,
                "segundos_entrenar_y_predecir": round(time.time() - inicio, 1),
            }
            if clave == "sin_ventana":
                mb, bb, _ = finales[("actual", variante)]
                fila |= diferencia(bolsa, bb, m["plagdet"], mb["plagdet"])
            filas_prueba.append(fila)
    for variante in prueba:
        a, b = finales[("actual", variante)][2], finales[("sin_ventana", variante)][2]
        jac = []
        for x, y in zip(a, b):
            ux, uy = unir(list(x)), unir(list(y))
            inter = sum(max(0, min(q, s) - max(o, r)) for o, q in ux for r, s in uy)
            union = sum(q - o for o, q in ux) + sum(s - r for r, s in uy) - inter
            if union:
                jac.append(inter / union)
        acuerdo.append(
            {
                "variante": variante,
                "documentos_con_alguna_marca": len(jac),
                "jaccard_caracteres_media": float(np.mean(jac)),
                "jaccard_caracteres_mediana": float(np.median(jac)),
                "mismos_documentos_marcados": float(
                    np.mean([bool(x) == bool(y) for x, y in zip(a, b)])
                ),
            }
        )
    resumen_t = (
        tiempos.groupby("conjunto")[["spacy", "actual", "sin_ventana"]]
        .agg(["sum", "mean"])
        .round(3)
    )
    resumen_t.columns = [f"{a}_{b}" for a, b in resumen_t.columns]
    return _guardar(
        corrida,
        {
            "desarrollo_cv": filas_cv,
            "prueba": filas_prueba,
            "acuerdo_detecciones": acuerdo,
            "tiempos_segundos": resumen_t.reset_index(),
        },
        "Perfil del documento sin la ventana (C6)",
        [
            "Tiempos de extracción por documento en un proceso: spaCy es común a "
            "ambos perfiles; `actual` y `sin_ventana` son solo los rasgos de la "
            "ventana de 400 palabras."
        ],
    )


COMANDOS = {
    "pesos": pesos,
    "ablaciones": ablaciones,
    "posproceso": posproceso,
    "subgrupos": subgrupos,
    "sin_ventana": sin_ventana,
}

if __name__ == "__main__":
    import sys

    COMANDOS[sys.argv[1]](Parametros())
