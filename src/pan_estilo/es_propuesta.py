"""Propuesta reformulada para tesis en español (reglas en 03_metodo_evaluado_y_enmiendas.md).

Comandos: construir los documentos, desarrollar con validación cruzada por grupos, evaluar una vez
en tesis nuevas y analizar un PDF.
"""

import hashlib
import json
import time
from multiprocessing import get_context
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from .config import DIR_CACHE, Parametros
from .es_construccion import (
    ANFITRIONAS,
    BASE,
    VARIANTES,
    Tesis,
    _huella_parrafo,
    cargar_tesis,
    construir,
    en_ingles,
    resumen,
)
from .es_experimento import CONGELADOS, _grupos, detectar, medir, por_longitud_de_caso
from .es_limpieza import filtrar_parrafo, parrafos_limpios
from .es_rasgos import activar, rasgos_documento
from .pan10_experimento import MEJORA_MINIMA, _bootstrap
from .pan10_sistemas import (
    POSPROCESOS,
    conteos_elegidos,
    elegir,
    matrices,
    pesos_documento,
    posprocesar,
    predecir,
    replica_oberreuter,
    suavizar,
    vacios,
)
from .pan11_datos import DocumentoPlagio, leer_documento
from .pan11_medidas import medidas_de_conteos
from .pan11_rasgos import NOMBRES, TAMANOS
from .pan11_sistemas import (
    aplicar,
    detector_stamatatos,
    etiquetas_ventana,
    marcar_al_azar,
    marcar_todo,
    rejilla_no_supervisada,
    sistema_oraciones,
    sistema_oraciones_unidas,
    z,
)
from .registro import DIR_EXPERIMENTOS, RAIZ, Corrida, huella, leer_registro
from .reportes import _tabla_md
from .supervisado import crear_modelo

DIR_CORPUS = BASE / "corpus_v2"
GRUPOS_CV = 5
ANTERIOR = "20261129-095030-es-final"
VISTAS_DE = {
    "gramatical": ("pos", "pos3"),
    "funcionales": ("func", "funcsec", "mascara"),
    "caracteres": ("car",),
    "puntuacion": ("punt",),
    "oraciones": ("long",),
}
GRUPOS = (*VISTAS_DE, "estilometria", "palabras")
P0 = {"base": 400, "multi": False, "clases": False}
DESARROLLO = "20261129-113106-es-propuesta-desarrollo"
MAX_VENTANAS = 1_000_000
VECINDAD = 4  # posiciones; con paso de un cuarto de ventana no hay solapamiento
AJUSTES = {
    "lento": dict(max_iter=600, learning_rate=0.03),
    "pequeno": dict(max_leaf_nodes=15),
    "regular": dict(min_samples_leaf=200, l2_regularization=1.0),
    "grande": dict(max_leaf_nodes=63, min_samples_leaf=100),
}


def ruta_receta(nombre: str) -> Path:
    return RAIZ / "referencias" / f"es_receta_{nombre}.json"


# ---------------------------------------------------------------- documentos


def partes_desarrollo(tesis: list[Tesis], semilla: int, n: int = GRUPOS_CV) -> dict:
    """n grupos disjuntos proporcionales por área; en cada uno todas hospedan y donan."""
    orden = np.random.default_rng(semilla).permutation(len(tesis))
    lista = [t for t, _ in sorted(zip(tesis, orden), key=lambda x: (x[0].area, x[1]))]
    return {f"grupo{k}": (lista[k::n], lista[k::n]) for k in range(n)}


def parte_prueba(tesis: list[Tesis], semilla: int, anfitrionas: int = ANFITRIONAS) -> dict:
    if len(tesis) <= anfitrionas:
        raise ValueError(f"{len(tesis)} tesis nuevas no dejan donantes")
    orden = np.random.default_rng(semilla).permutation(len(tesis))
    lista = [t for t, _ in sorted(zip(tesis, orden), key=lambda x: (x[0].area, x[1]))]
    hosts = set(np.linspace(0, len(lista) - 1, anfitrionas).round().astype(int).tolist())
    return {
        "prueba_nueva": (
            [t for i, t in enumerate(lista) if i in hosts],
            [t for i, t in enumerate(lista) if i not in hosts],
        )
    }


def sin_texto_visto(
    nuevas: list[Tesis], vistas: list[Tesis], limite: float = 0.2
) -> tuple[list[Tesis], int]:
    """Quita las tesis nuevas que comparten más de `limite` de sus párrafos con las vistas."""
    conocidos = {_huella_parrafo(p) for t in vistas for p in t.parrafos}
    salida = [
        t
        for t in nuevas
        if sum(_huella_parrafo(p) in conocidos for p in t.parrafos) <= limite * len(t.parrafos)
    ]
    return salida, len(nuevas) - len(salida)


def construir_v2(nombre: str, semilla: int = 42) -> dict:
    """`desarrollo` usa las tesis de la primera descarga; `prueba_nueva`, solo las posteriores."""
    destino = DIR_CORPUS / nombre
    if destino.exists():
        raise SystemExit(f"{destino} ya existe: bórralo a propósito para reconstruir")
    desfase = 0
    if nombre.startswith("desarrollo"):
        tesis, cuenta = cargar_tesis(registro="descargas_v1.csv")
        partes = partes_desarrollo(tesis, 42)  # los mismos grupos en todas las construcciones
        if nombre == "desarrollo_s43":  # otras inserciones, en la otra mitad de anfitrionas
            semilla, desfase = 43, 1
    else:
        tesis, cuenta = cargar_tesis(excluir="descargas_v1.csv")
        vistas, _ = cargar_tesis(registro="descargas_v1.csv")
        tesis, cuenta["tesis_con_texto_de_desarrollo"] = sin_texto_visto(tesis, vistas)
        partes = parte_prueba(tesis, semilla)
    receta = construir(tesis, destino, semilla, partes=partes, desfase=desfase)
    receta["depuracion"] = {**cuenta, "tesis_utiles": len(tesis)}
    ruta_receta(nombre).write_text(
        json.dumps(receta, indent=1, ensure_ascii=False), encoding="utf-8"
    )
    return {"depuracion": receta["depuracion"], **resumen(receta)}


# ---------------------------------------------------------------- rasgos


def _extraer(docs: list[DocumentoPlagio], procesos: int) -> list[dict]:
    with get_context("spawn").Pool(procesos, initializer=activar) as pool:
        return sorted(pool.imap_unordered(rasgos_documento, docs), key=lambda r: r["id"])


def preparar(nombre: str, variante: str, procesos: int, max_docs: int = 0) -> list[dict]:
    """Rasgos de todos los grupos de un conjunto, con el índice de grupo en cada documento."""
    receta = json.loads(ruta_receta(nombre).read_text(encoding="utf-8"))
    rutas, grupo = [], {}
    for d in receta["documentos"]:
        ruta = DIR_CORPUS / nombre / d["parte"] / variante / f"{d['id']}.txt"
        if hashlib.sha256(ruta.read_bytes()).hexdigest() != d["variantes"][variante]["sha256"]:
            raise SystemExit(f"{ruta} no coincide con la receta")
        rutas.append(ruta.with_suffix(".xml"))
        grupo[d["id"]] = int(d["parte"][-1]) if d["parte"].startswith("grupo") else 0
    src = RAIZ / "src" / "pan_estilo"
    archivos = [
        "analisis_v2.py",
        "es_rasgos.py",
        "pan10_rasgos.py",
        "pan11_datos.py",
        "pan11_rasgos.py",
    ]
    sha = huella([*(src / n for n in archivos), ruta_receta(nombre), RAIZ / "uv.lock"])
    cache = DIR_CACHE / f"es2-{nombre}-{variante}-{max_docs}-{sha}.joblib"
    if cache.exists():
        return joblib.load(cache)
    if max_docs:
        rutas = rutas[:: max(len(rutas) // max_docs, 1)][:max_docs]
    print(f"  Rasgos de {nombre}/{variante}: {len(rutas)}", flush=True)
    inicio = time.time()
    salida = _extraer([leer_documento(r) for r in rutas], procesos)
    for r in salida:
        r["grupo"] = grupo[r["id"]]
    DIR_CACHE.mkdir(parents=True, exist_ok=True)
    joblib.dump(salida, cache)
    print(f"  rasgos: {time.time() - inicio:.0f} s", flush=True)
    return salida


def rasgos(d: dict, c: dict, grupos: tuple[str, ...]) -> np.ndarray:
    """Matriz de ventanas con los grupos de rasgos pedidos (orden de `pan10_sistemas.rasgos`)."""
    vistas = {v for g in grupos for v in VISTAS_DE.get(g, ())}
    columnas = [i for i, n in enumerate(NOMBRES) if n.split("_")[0] in vistas]
    base = c["base"]
    v = d["ventanas"][base]
    x = np.ascontiguousarray(v["x"][:, columnas], dtype=np.float32)
    salida = [x, z(x), np.full((len(x), 1), np.log1p(len(x)), dtype=np.float32)]
    if c["multi"]:
        centros = v["tramos"].mean(axis=1)
        for tam in TAMANOS:
            if tam == base:
                continue
            otro = d["ventanas"][tam]
            cs = otro["tramos"].mean(axis=1)
            i = np.clip(np.searchsorted(cs, centros), 1, max(len(cs) - 1, 1))
            siguiente = cs[np.minimum(i, len(cs) - 1)]
            i = i - (np.abs(centros - cs[i - 1]) <= np.abs(siguiente - centros))
            i = np.clip(i, 0, len(cs) - 1)
            y = np.ascontiguousarray(otro["x"][:, columnas], dtype=np.float32)
            salida += [y[i], z(y)[i]]
    extra = []
    if "estilometria" in grupos:
        extra += (["clases"] if c["clases"] else []) + ["estilo"]
    if "palabras" in grupos:
        extra.append("palabras")
    for nombre in extra:
        y = v[nombre].astype(np.float32)
        salida += [y, z(y)]
    if c.get("beto"):  # distancia de BETO ya calculada (es_beto.anadir_rasgo)
        y = v["beto"][:, None]
        salida += [y, z(y)]
    x = np.hstack(salida)
    if c.get("vecinas"):
        x = np.hstack([x, *(diferencia_con_vecina(x, s) for s in (-VECINDAD, VECINDAD))])
    return x


def diferencia_con_vecina(x: np.ndarray, salto: int) -> np.ndarray:
    """x[i] - x[i + salto]; NaN donde no hay vecina (el clasificador lo admite)."""
    d = np.full_like(x, np.nan)
    if len(x) > abs(salto):
        if salto > 0:
            d[:-salto] = x[:-salto] - x[salto:]
        else:
            d[-salto:] = x[-salto:] - x[:salto]
    return d


def crear_clasificador(ajuste: str, semilla: int):
    modelo = crear_modelo("gbm_ventanas", semilla)
    return modelo.set_params(**AJUSTES[ajuste]) if ajuste != "actual" else modelo


def entrenar(docs: list[dict], c: dict, grupos: tuple, semilla: int):
    pesos = pesos_documento(docs)
    x = np.vstack([rasgos(d, c, grupos) for d in docs])
    y = np.concatenate([etiquetas_ventana(d, c["base"]) for d in docs])
    w = np.repeat(pesos, [len(d["ventanas"][c["base"]]["tramos"]) for d in docs])
    if len(y) > MAX_VENTANAS:
        filas = np.random.default_rng(semilla).choice(len(y), MAX_VENTANAS, replace=False)
        x, y, w = x[filas], y[filas], w[filas]
    return crear_clasificador(c.get("clf", "actual"), semilla).fit(x, y, sample_weight=w)


def probabilidades(modelo, docs: list[dict], c: dict, grupos: tuple) -> list[np.ndarray]:
    return [
        modelo.predict_proba(rasgos(d, c, grupos))[:, 1].astype(np.float32)
        if len(d["ventanas"][c["base"]]["tramos"])
        else np.zeros(0, dtype=np.float32)
        for d in docs
    ]


# ---------------------------------------------------------------- desarrollo


def _detectar_uno(d: dict, p: np.ndarray, base: int, posproceso: tuple, umbral: float) -> list:
    ancho, hueco, minimo = posproceso
    marcadas = suavizar(p, ancho) > umbral
    return posprocesar(d["ventanas"][base]["tramos"], marcadas, hueco, minimo)


def entrenamiento_pliegue(docs: list[dict], extras: list[dict], k: int) -> list[dict]:
    """Documentos de los demás grupos; ningún autor del grupo k entra en entrenamiento."""
    return [d for d in (*docs, *extras) if d["grupo"] != k]


def evaluar_cv(
    docs: list[dict], c: dict, grupos: tuple, p: Parametros, extras: list[dict] | None = None
) -> dict:
    """Modelo, umbral y posprocesado de cada grupo salen de los otros grupos.

    `extras` solo se usa para entrenar; se evalúan siempre los documentos de `docs`.
    """
    pliegue = np.array([d["grupo"] for d in docs])
    probs: list = [None] * len(docs)
    for k in np.unique(pliegue):
        modelo = entrenar(
            entrenamiento_pliegue(docs, extras or [], k), c, grupos, p.semilla + int(k)
        )
        prueba = np.flatnonzero(pliegue == k)
        for i, s in zip(prueba, probabilidades(modelo, [docs[i] for i in prueba], c, grupos)):
            probs[i] = s
    rejilla, mats = matrices(docs, probs, c["base"], POSPROCESOS, p.procesos)
    pesos, nada, unos = pesos_documento(docs), vacios(docs), np.ones(len(docs))
    salida, dets = np.zeros((len(docs), 6)), [[] for _ in docs]
    for k in np.unique(pliegue):
        ajuste, prueba = np.flatnonzero(pliegue != k), np.flatnonzero(pliegue == k)
        e = elegir(mats, nada, unos, (0.0,), ajuste, pesos)
        salida[prueba] = conteos_elegidos(mats, nada, unos, e, prueba)
        for i in prueba:
            dets[i] = _detectar_uno(
                docs[i], probs[i], c["base"], POSPROCESOS[e[1]], float(rejilla[e[2]])
            )
    todos = elegir(mats, nada, unos, (0.0,), np.arange(len(docs)), pesos)
    ancho, hueco, minimo = POSPROCESOS[todos[1]]
    eleccion = {
        **c,
        "grupos": list(grupos),
        "suavizado": ancho,
        "hueco": hueco,
        "minimo": minimo,
        "umbral": float(rejilla[todos[2]]),
    }
    m = {k: float(v) for k, v in medidas_de_conteos((salida * pesos[:, None]).sum(axis=0)).items()}
    bolsa = _bootstrap(salida, pesos, p.replicas_bootstrap, p.semilla)
    return {"bolsa": bolsa, "dets": dets, "eleccion": eleccion, **m}


def desarrollar(p: Parametros, prueba: int = 0, raiz: Path = DIR_EXPERIMENTOS) -> Path:
    corrida = Corrida(
        "prueba" if prueba else "es-propuesta-desarrollo",
        "supervisado",
        "es-tesis",
        {
            **p.__dict__,
            "prueba": prueba,
            "sha256_receta": hashlib.sha256(ruta_receta("desarrollo").read_bytes()).hexdigest(),
        },
        RAIZ / "data" / "pruebas" if prueba else raiz,
    )
    docs = preparar("desarrollo", "mismo_tema", p.procesos, prueba)
    receta = json.loads(ruta_receta("desarrollo").read_text(encoding="utf-8"))
    categoria = {
        d["id"]: [x["categoria"] for x in d["variantes"]["mismo_tema"]["casos"]]
        for d in receta["documentos"]
    }
    categorias = [categoria[d["id"]] for d in docs]
    pasos, filas = [], []

    def probar(tabla: str, nombre: str, c: dict, grupos: tuple, anterior=None):
        inicio = time.time()
        r = evaluar_cv(docs, c, grupos, p)
        inf, sup = np.quantile(r["bolsa"], [0.025, 0.975])
        info = {
            "tabla": tabla,
            "configuracion": nombre,
            "plagdet": r["plagdet"],
            "precision": r["precision"],
            "recall": r["recall"],
            "granularidad": r["granularidad"],
        }
        for k, (cobertura, tocados, _) in por_longitud_de_caso(docs, r["dets"], categorias).items():
            info |= {f"cobertura_{k}": cobertura, f"tocados_{k}": tocados}
        acepta = None
        if anterior is not None:
            dif = np.quantile(r["bolsa"] - anterior["bolsa"], [0.025, 0.975])
            mejora = r["plagdet"] - anterior["plagdet"]
            acepta = bool(mejora >= MEJORA_MINIMA and dif[0] > 0)
            info |= {"diferencia": mejora, "dif_inf": float(dif[0]), "dif_sup": float(dif[1])}
            if tabla == "pasos":
                info["aceptado"] = acepta
        pasos.append(info)
        filas.append(
            {
                "particion": "español desarrollo (CV 5 grupos, mismo_tema)",
                "nivel": "intrinseco",
                "metodo": f"{tabla}: {nombre}",
                "metrica": "plagdet",
                "valor": r["plagdet"],
                "ic95_inf": float(inf),
                "ic95_sup": float(sup),
                "precision": r["precision"],
                "recall": r["recall"],
                "granularidad": r["granularidad"],
                "notas": json.dumps(r["eleccion"]),
            }
        )
        pd.DataFrame(pasos).to_csv(corrida.dir / "pasos.csv", index=False)
        print(
            f"[{tabla} {nombre}] plagdet {r['plagdet']:.4f} ({time.time() - inicio:.0f} s)",
            flush=True,
        )
        return r, acepta

    actual, _ = probar("pasos", "P0 base 400", P0, GRUPOS)
    config = dict(P0)
    otras = {
        t: probar("pasos", f"P1 base {t}", {**P0, "base": t}, GRUPOS, actual) for t in (200, 1000)
    }
    aceptadas = [(r["plagdet"], t, r) for t, (r, ok) in otras.items() if ok]
    if aceptadas:
        _, config["base"], actual = max(aceptadas, key=lambda x: x[0])
    for paso, cambio in (("P2", "multi"), ("P3", "clases")):
        candidata = {**config, cambio: True}
        r, ok = probar("pasos", f"{paso} {cambio}", candidata, GRUPOS, actual)
        if ok:
            config, actual = candidata, r
    elegidas = {"propuesta": actual}
    for g in GRUPOS:
        resto = tuple(x for x in GRUPOS if x != g)
        r, _ = probar("ablacion", f"sin {g}", config, resto, actual)
        if g == "gramatical":
            elegidas["propuesta_sin_gramatical"] = r
        probar("ablacion", f"solo {g}", config, (g,), actual)

    elecciones = {n: r["eleccion"] for n, r in elegidas.items()}
    for nombre, e in elecciones.items():
        modelo = entrenar(docs, e, tuple(e["grupos"]), p.semilla)
        joblib.dump(modelo, corrida.dir / f"modelo_{nombre}.joblib")
    corrida.registrar(filas)
    corrida.guardar_json("elecciones.json", elecciones)
    t = pd.DataFrame(pasos)
    texto = [
        "# Propuesta en español: desarrollo",
        "Reglas en `03_metodo_evaluado_y_enmiendas.md`.",
    ]
    for tabla in ("pasos", "ablacion"):
        parte = t[t.tabla == tabla].drop(columns="tabla").dropna(axis=1, how="all").fillna("")
        texto += [f"## {tabla}", _tabla_md(parte)]
    texto.append(f"Diseño: `{json.dumps(config)}`")
    (corrida.dir / "reporte.md").write_text("\n\n".join(texto) + "\n", encoding="utf-8")
    return corrida.dir


# ---------------------------------------------------------------- mejoras (enmienda 1)


def documentos_extra(c: dict, p: Parametros) -> list[dict]:
    """Documentos adicionales de entrenamiento según las mejoras activas."""
    fuentes = []
    if c.get("otro"):
        fuentes.append(("desarrollo", "otro_tema"))
    if c.get("s43"):
        fuentes.append(("desarrollo_s43", "mismo_tema"))
        if c.get("otro"):
            fuentes.append(("desarrollo_s43", "otro_tema"))
    salida = []
    for nombre, variante in fuentes:
        for d in preparar(nombre, variante, p.procesos):
            # Sin inserciones, `otro_tema` repite exactamente los documentos de `mismo_tema`
            if variante == "mismo_tema" or d["casos"]:
                salida.append({**d, "id": f"{nombre}/{variante}/{d['id']}"})
    return salida


def mejorar(p: Parametros, raiz: Path = DIR_EXPERIMENTOS) -> Path:
    anterior = json.loads((raiz / DESARROLLO / "elecciones.json").read_text())["propuesta"]
    config = {k: anterior[k] for k in ("base", "multi", "clases")}
    corrida = Corrida(
        "es-propuesta-mejoras",
        "supervisado",
        "es-tesis",
        {
            **p.__dict__,
            "desde": DESARROLLO,
            **{
                f"sha256_{n}": hashlib.sha256(ruta_receta(n).read_bytes()).hexdigest()
                for n in ("desarrollo", "desarrollo_s43")
            },
        },
        raiz,
    )
    docs = preparar("desarrollo", "mismo_tema", p.procesos)
    pasos, filas = [], []

    def probar(nombre: str, c: dict, grupos: tuple = GRUPOS, referencia=None):
        inicio = time.time()
        extras = documentos_extra(c, p)
        ventanas = sum(len(d["ventanas"][c["base"]]["tramos"]) for d in (*docs, *extras))
        r = evaluar_cv(docs, c, grupos, p, extras)
        inf, sup = np.quantile(r["bolsa"], [0.025, 0.975])
        info = {
            "paso": nombre,
            "plagdet": r["plagdet"],
            "precision": r["precision"],
            "recall": r["recall"],
            "documentos_extra": len(extras),
            "ventanas_totales": ventanas,
        }
        acepta = None
        if referencia is not None:
            dif = np.quantile(r["bolsa"] - referencia["bolsa"], [0.025, 0.975])
            mejora = r["plagdet"] - referencia["plagdet"]
            acepta = bool(mejora >= MEJORA_MINIMA and dif[0] > 0)
            info |= {
                "diferencia": mejora,
                "dif_inf": float(dif[0]),
                "dif_sup": float(dif[1]),
                "cumple": acepta,
            }
        pasos.append(info)
        filas.append(
            {
                "particion": "español desarrollo, mejoras (CV 5 grupos, mismo_tema)",
                "nivel": "intrinseco",
                "metodo": nombre,
                "metrica": "plagdet",
                "valor": r["plagdet"],
                "ic95_inf": float(inf),
                "ic95_sup": float(sup),
                "precision": r["precision"],
                "recall": r["recall"],
                "granularidad": r["granularidad"],
                "notas": json.dumps(r["eleccion"]),
            }
        )
        pd.DataFrame(pasos).to_csv(corrida.dir / "pasos.csv", index=False)
        print(
            f"[{nombre}] plagdet {r['plagdet']:.4f} cumple={acepta} ventanas {ventanas} "
            f"({time.time() - inicio:.0f} s)",
            flush=True,
        )
        return r, acepta

    actual, _ = probar("M0 punto de partida", config)
    for nombre, cambio in (
        ("M1 otro_tema", "otro"),
        ("M2 semilla 43", "s43"),
        ("M3 vecindad", "vecinas"),
    ):
        candidata = {**config, cambio: True}
        r, ok = probar(nombre, candidata, referencia=actual)
        if ok:
            config, actual = candidata, r
    ajustes = [(probar(f"M4 {a}", {**config, "clf": a}, referencia=actual), a) for a in AJUSTES]
    validos = [(r["plagdet"], a, r) for (r, ok), a in ajustes if ok]
    if validos:
        _, elegido, actual = max(validos, key=lambda x: x[0])
        config = {**config, "clf": elegido}
    sin = tuple(g for g in GRUPOS if g != "gramatical")
    sin_r, _ = probar("final sin gramatical", config, sin)

    elecciones = {"propuesta": actual["eleccion"], "propuesta_sin_gramatical": sin_r["eleccion"]}
    extras = documentos_extra(config, p)
    for nombre, e in elecciones.items():
        modelo = entrenar([*docs, *extras], e, tuple(e["grupos"]), p.semilla)
        joblib.dump(modelo, corrida.dir / f"modelo_{nombre}.joblib")
    corrida.registrar(filas)
    corrida.guardar_json("elecciones.json", elecciones)
    texto = [
        "# Propuesta en español: mejoras sobre el desarrollo",
        "Reglas en la enmienda 1 de `03_metodo_evaluado_y_enmiendas.md`. Cifras de desarrollo, no "
        "de prueba.",
        _tabla_md(pd.DataFrame(pasos).fillna("")),
        f"Diseño final: `{json.dumps(config)}`",
    ]
    (corrida.dir / "reporte.md").write_text("\n\n".join(texto) + "\n", encoding="utf-8")
    return corrida.dir


# ---------------------------------------------------------------- evaluación final


def _propios(desde: Path, docs: list[dict]) -> dict:
    elecciones = json.loads((desde / "elecciones.json").read_text())
    salida = {}
    for nombre, e in elecciones.items():
        modelo = joblib.load(desde / f"modelo_{nombre}.joblib")  # pickle propio
        probs = probabilidades(modelo, docs, e, tuple(e["grupos"]))
        salida[nombre] = ("supervisado", detectar(docs, probs, e))
    return salida


def _referencias(docs: list[dict], variante: str, p: Parametros, raiz: Path) -> dict:
    """Versión anterior y métodos de comparación con las elecciones ya registradas."""
    anterior = raiz / ANTERIOR
    elecciones = json.loads((anterior / "elecciones.json").read_text())[variante]
    original = json.loads((raiz / CONGELADOS / "elecciones.json").read_text())
    grupos = _grupos(original["estilo_palabras"])
    salida = {}
    for etiqueta, ruta, clave in (
        (
            "reentrenado",
            anterior / f"modelo_estilo_palabras_reentrenado_{variante}.joblib",
            "estilo_palabras (reentrenado)",
        ),
        (
            "congelado",
            raiz / CONGELADOS / "modelo_estilo_palabras.joblib",
            "estilo_palabras (congelado)",
        ),
    ):
        e = elecciones[clave]
        modelo = joblib.load(ruta)["ventanas"]  # pickle propio
        dets = detectar(docs, predecir(modelo, docs, e["base"], grupos), e)
        salida[f"estilo_palabras ({etiqueta})"] = ("supervisado", dets)

    rejilla = rejilla_no_supervisada()["propuesta"]
    e = elecciones["propuesta (adaptación)"]
    funcion, *args = next(v for v in rejilla if v[0] == e["variante"])[1]
    regla = e["variante"].rsplit("|", 1)[1]
    salida["propuesta (adaptación)"] = (
        "no_supervisado",
        aplicar(funcion(docs, *args), regla, e["umbral"]),
    )
    for nombre, funcion, version in (
        ("tesis_corregida", sistema_oraciones, "corregida"),
        ("tesis_publicada", sistema_oraciones, "publicada"),
        ("tesis_corregida_unida", sistema_oraciones_unidas, "corregida"),
    ):
        e = elecciones[nombre]
        salida[nombre] = (
            "no_supervisado",
            aplicar(funcion(docs, version), e["variante"], e["umbral"]),
        )
    salida["stamatatos_2009"] = ("no_supervisado", detector_stamatatos(docs))
    salida["oberreuter_replica"] = ("no_supervisado", replica_oberreuter(docs))
    salida["marcar_todo"] = ("no_supervisado", marcar_todo(docs))
    salida["marcar_al_azar"] = ("no_supervisado", marcar_al_azar(docs, p.semilla))
    return salida


def evaluar_final(
    p: Parametros, desde: str, prueba: int = 0, verificar: str = "", raiz: Path = DIR_EXPERIMENTOS
) -> Path:
    registro = leer_registro(raiz)
    hecho = registro[registro.run_id.astype(str).str.endswith("-es-propuesta-final")]
    if not prueba and not verificar and len(hecho):
        raise SystemExit(f"La evaluación final ya se hizo ({hecho.run_id.iloc[0]}).")
    # La comprobación rápida usa documentos de desarrollo, nunca la prueba nueva
    conjunto = "desarrollo" if prueba else "prueba_nueva"
    carpeta = (RAIZ / "data" / "pruebas" if prueba else raiz) / desde
    sellos = {
        r.name: hashlib.sha256(r.read_bytes()).hexdigest()
        for r in sorted(carpeta.glob("modelo_*.joblib"))
    }
    receta = json.loads(ruta_receta(conjunto).read_text(encoding="utf-8"))
    corrida = Corrida(
        "verificacion" if verificar else "prueba" if prueba else "es-propuesta-final",
        "ambos",
        "es-tesis",
        {
            **p.__dict__,
            "prueba": prueba,
            "desde": desde,
            "sha256": sellos,
            "sha256_receta": hashlib.sha256(ruta_receta(conjunto).read_bytes()).hexdigest(),
        },
        RAIZ / "data" / "pruebas" if prueba or verificar else raiz,
    )
    tablas = {k: [] for k in ("resultados", "contrastes", "casos", "documentos", "cribado")}
    registros, detecciones = [], []
    for variante in VARIANTES:
        docs = preparar(conjunto, variante, p.procesos, prueba)
        categoria = {
            d["id"]: [x["categoria"] for x in d["variantes"][variante]["casos"]]
            for d in receta["documentos"]
        }
        sistemas = {**_propios(carpeta, docs), **_referencias(docs, variante, p, raiz)}
        filas, longitud, documento, cribado, bolsa = medir(
            docs, sistemas, [categoria[d["id"]] for d in docs], p
        )
        valores = {f["metodo"]: f["valor"] for f in filas}
        contrastes = []
        for b in (
            "stamatatos_2009",
            "marcar_todo",
            "estilo_palabras (reentrenado)",
            "propuesta_sin_gramatical",
        ):
            dif = bolsa["propuesta"] - bolsa[b]
            inf, sup = np.quantile(dif, [0.025, 0.975])
            contrastes.append(
                {
                    "contraste": f"propuesta − {b}",
                    "diferencia": valores["propuesta"] - valores[b],
                    "ic95_inf": float(inf),
                    "ic95_sup": float(sup),
                    "sobre_0": bool(inf > 0),
                }
            )
        for clave, tabla in (
            ("resultados", filas),
            ("contrastes", contrastes),
            ("casos", longitud),
            ("documentos", documento),
            ("cribado", cribado),
        ):
            tablas[clave] += [{"variante": variante, **f} for f in tabla]
        particion = f"comprobación {variante}" if prueba else f"español {variante} (prueba nueva)"
        registros += [
            {**f, "particion": particion, "nivel": "intrinseco", "metrica": "plagdet"}
            for f in filas
        ]
        detecciones += [
            {"variante": variante, "sistema": s, "documento": d["id"], "inicio": a, "fin": b}
            for s, (_, dets) in sistemas.items()
            for d, tramos in zip(docs, dets)
            for a, b in tramos
        ]
    corrida.registrar(registros)
    for nombre, tabla in tablas.items():
        pd.DataFrame(tabla).to_csv(corrida.dir / f"{nombre}.csv", index=False)
    pd.DataFrame(detecciones).to_parquet(corrida.dir / "detecciones.parquet", index=False)
    principal = [
        f
        for f in tablas["contrastes"]
        if f["variante"] == "mismo_tema" and "sin_gramatical" not in f["contraste"]
    ]
    veredicto = "SÍ" if all(f["sobre_0"] for f in principal) else "NO"
    texto = [
        "# Propuesta en español: evaluación en tesis nuevas",
        "Reglas en `03_metodo_evaluado_y_enmiendas.md`. Inserciones artificiales, no plagio real. "
        "Métrica de "
        "implementación propia.",
        f"**Criterio principal** (mismo_tema, tres contrastes): **{veredicto}**.",
    ]
    r = pd.DataFrame(tablas["resultados"])
    for variante in VARIANTES:
        t = r[r.variante == variante].sort_values("valor", ascending=False)
        texto += [f"## {variante}", _tabla_md(t.drop(columns="variante"))]
    for nombre, titulo in (
        ("contrastes", "Contrastes (IC 95 %)"),
        ("casos", "Por longitud de caso"),
        ("documentos", "Por longitud de documento"),
        ("cribado", "Como cribado de documentos"),
    ):
        texto += [f"## {titulo}", _tabla_md(pd.DataFrame(tablas[nombre]))]
    (corrida.dir / "reporte.md").write_text("\n\n".join(texto) + "\n", encoding="utf-8")
    if verificar:
        claves = ["particion", "metodo"]
        u = registro[registro.run_id == verificar].merge(
            pd.DataFrame(registros), on=claves, suffixes=("_a", "_b")
        )
        if len(u) != len(registros) or not np.allclose(u.valor_a, u.valor_b, atol=1e-9):
            raise SystemExit(f"NO reproduce {verificar}: revisa {corrida.dir}")
        print(f"Reproducido: {len(u)} resultados idénticos a {verificar}")
    return corrida.dir


# ---------------------------------------------------------------- uso sobre un PDF


def analizar_pdf(pdf: Path, desde: str, raiz: Path = DIR_EXPERIMENTOS) -> Path:
    """Marca los fragmentos sospechosos de un PDF. Todo queda en local, en data/es/analisis/."""
    parrafos = [q for p in parrafos_limpios(pdf) if (q := filtrar_parrafo(p)) and not en_ingles(q)]
    if sum(len(p.split()) for p in parrafos) < 3000:
        raise SystemExit("Menos de 3 000 palabras de prosa en español: el modelo no es aplicable")
    destino = BASE / "analisis" / pdf.stem
    destino.mkdir(parents=True, exist_ok=True)
    ruta = destino / "texto.txt"
    ruta.write_bytes("\n\n".join(parrafos).encode("utf-8"))
    docs = _extraer([DocumentoPlagio(pdf.stem, ruta, [], pdf.stem)], 1)
    e = json.loads((raiz / desde / "elecciones.json").read_text())["propuesta"]
    modelo = joblib.load(raiz / desde / "modelo_propuesta.joblib")  # pickle propio
    probs = probabilidades(modelo, docs, e, tuple(e["grupos"]))
    tramos = detectar(docs, probs, e)[0]
    inicios = np.cumsum([0] + [len(p) + 2 for p in parrafos[:-1]])
    filas = []
    for a, b in tramos:
        primero = int(np.searchsorted(inicios, a, side="right"))
        ultimo = int(np.searchsorted(inicios, b - 1, side="right"))
        ventanas = docs[0]["ventanas"][e["base"]]["tramos"]
        dentro = (ventanas[:, 0] < b) & (ventanas[:, 1] > a)
        filas.append(
            {
                "parrafo_inicial": primero,
                "parrafo_final": ultimo,
                "caracter_inicial": a,
                "caracter_final": b,
                "puntuacion_maxima": round(float(probs[0][dentro].max()), 3),
            }
        )
    informe = [
        f"# Fragmentos para revisar: {pdf.name}",
        "Señala posibles cambios de estilo; **no prueba plagio**. Requiere revisión humana.",
        f"Párrafos numerados desde 1 según `texto.txt` (separados por línea en blanco): "
        f"{len(parrafos)}.",
        _tabla_md(pd.DataFrame(filas)) if filas else "No se marcó ningún fragmento.",
    ]
    (destino / "informe.md").write_text("\n\n".join(informe) + "\n", encoding="utf-8")
    return destino / "informe.md"
