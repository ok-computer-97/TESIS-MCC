"""Evaluación única en el conjunto en español (reglas en 02_corpus_tesis_espanol.md y sus
enmiendas)."""

import hashlib
import json
import time
from multiprocessing import get_context
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from .config import DIR_CACHE, Parametros
from .es_construccion import DIR_CORPUS, PARTES, RUTA_RECETA, VARIANTES
from .es_rasgos import MODELO, activar, rasgos_documento
from .pan10_experimento import Desarrollo, _bootstrap, _final_supervisado, _propuesta_pan10
from .pan10_sistemas import (
    POSPROCESOS,
    elegir,
    matrices,
    pesos_documento,
    posprocesar,
    predecir,
    replica_oberreuter,
    suavizar,
    vacios,
)
from .pan11_datos import leer_documento
from .pan11_medidas import conteos_documento, medidas_de_conteos
from .pan11_sistemas import (
    aplicar,
    conteos,
    detector_stamatatos,
    marcar_al_azar,
    marcar_todo,
    matriz_conteos,
    mejor_umbral,
    rejilla_no_supervisada,
    sistema_oraciones_unidas,
)
from .registro import DIR_EXPERIMENTOS, RAIZ, Corrida, huella, leer_registro
from .reportes import _tabla_md

CONGELADOS = "20261128-223713-pan10-final"
MODELOS = ("estilo_palabras", "solo_estilo")
PRINCIPAL = "estilo_palabras (congelado)"
REFERENCIAS_CONTRASTE = ("stamatatos_2009", "marcar_todo")
CATEGORIAS = ("corto", "medio", "largo")


def verificar_corpus(receta: dict) -> None:
    """Los textos en disco son exactamente los de la receta versionada."""
    for d in receta["documentos"]:
        for variante, v in d["variantes"].items():
            ruta = DIR_CORPUS / d["parte"] / variante / f"{d['id']}.txt"
            if hashlib.sha256(ruta.read_bytes()).hexdigest() != v["sha256"]:
                raise SystemExit(f"{ruta} no coincide con {RUTA_RECETA.name}")


def preparar(parte: str, variante: str, procesos: int, max_docs: int = 0) -> list[dict]:
    src = RAIZ / "src" / "pan_estilo"
    archivos = [
        "analisis_v2.py",
        "es_rasgos.py",
        "pan10_rasgos.py",
        "pan11_datos.py",
        "pan11_rasgos.py",
    ]
    sha = huella([*(src / n for n in archivos), RUTA_RECETA, RAIZ / "uv.lock"])
    ruta = DIR_CACHE / f"es-{parte}-{variante}-{max_docs}-{sha}.joblib"
    if ruta.exists():
        return joblib.load(ruta)
    rutas = sorted((DIR_CORPUS / parte / variante).glob("*.xml"))
    if max_docs:
        rutas = rutas[:: max(len(rutas) // max_docs, 1)][:max_docs]
    docs = [leer_documento(r) for r in rutas]
    print(f"  Rasgos en español ({MODELO}) de {parte}/{variante}: {len(docs)}", flush=True)
    inicio = time.time()
    with get_context("spawn").Pool(procesos, initializer=activar) as pool:
        salida = sorted(pool.imap_unordered(rasgos_documento, docs), key=lambda r: r["id"])
    DIR_CACHE.mkdir(parents=True, exist_ok=True)
    joblib.dump(salida, ruta)
    print(f"  rasgos: {time.time() - inicio:.0f} s", flush=True)
    return salida


def detectar(docs: list[dict], probs: list, eleccion: dict) -> list:
    """Suavizado, umbral y posprocesado de una elección (diseños sin compuerta)."""
    base = eleccion["base"]
    return [
        posprocesar(
            d["ventanas"][base]["tramos"],
            suavizar(s, eleccion["suavizado"]) > eleccion["umbral"],
            eleccion["hueco"],
            eleccion["minimo"],
        )
        for d, s in zip(docs, probs)
    ]


def _grupos(c: dict) -> tuple:
    return tuple(g for g in ("multi", "clases", "estilo", "palabras") if c.get(g))


def solo_umbral(modelo, adaptacion, prueba, c: dict, procesos: int):
    """Modelo congelado; umbral y posprocesado elegidos en adaptación."""
    base, grupos = c["base"], _grupos(c)
    probs = predecir(modelo, adaptacion, base, grupos)
    rejilla, mats = matrices(adaptacion, probs, base, POSPROCESOS, procesos)
    todos = np.arange(len(adaptacion))
    valor, a, j, _ = elegir(
        mats,
        vacios(adaptacion),
        np.ones(len(todos)),
        (0.0,),
        todos,
        pesos_documento(adaptacion),
    )
    ancho, hueco, minimo = POSPROCESOS[a]
    e = {
        "base": base,
        "suavizado": ancho,
        "hueco": hueco,
        "minimo": minimo,
        "umbral": float(rejilla[j]),
        "plagdet_adaptacion": valor,
    }
    return detectar(prueba, predecir(modelo, prueba, base, grupos), e), e


def elegir_en_adaptacion(adaptacion, prueba, variantes: list[tuple]):
    """Mejor (variante, umbral) de un método sin entrenamiento, elegido en adaptación."""
    casos = [d["casos"] for d in adaptacion]
    todos = np.arange(len(adaptacion))
    mejor = None
    for nombre, (funcion, *args), regla in variantes:
        rejilla, m = matriz_conteos(funcion(adaptacion, *args), casos, regla)
        j, valor = mejor_umbral(m, todos)
        if mejor is None or valor > mejor[0]:
            mejor = (valor, nombre, funcion, args, regla, float(rejilla[j]))
    valor, nombre, funcion, args, regla, umbral = mejor
    dets = aplicar(funcion(prueba, *args), regla, umbral)
    return dets, {"variante": nombre, "umbral": umbral, "plagdet_adaptacion": valor}


def sistemas_de(
    adaptacion: list[dict],
    prueba: list[dict],
    congelados: Path,
    p: Parametros,
    salida_modelo: str,
) -> tuple[dict, dict]:
    """nombre -> (paradigma, detecciones en prueba), y las elecciones hechas."""
    elecciones = json.loads((congelados / "elecciones.json").read_text())
    sistemas, hechas = {}, {}
    dev = Desarrollo(adaptacion, p)
    for nombre in MODELOS:
        e = elecciones[nombre]
        modelos = joblib.load(congelados / f"modelo_{nombre}.joblib")  # pickle propio
        modelo = modelos["ventanas"]
        probs = predecir(modelo, prueba, e["base"], _grupos(e))
        sistemas[f"{nombre} (congelado)"] = ("supervisado", detectar(prueba, probs, e))
        hechas[f"{nombre} (congelado)"] = e
        dets, hechas[f"{nombre} (solo umbral)"] = solo_umbral(
            modelo, adaptacion, prueba, e, p.procesos
        )
        sistemas[f"{nombre} (solo umbral)"] = ("supervisado", dets)
        diseno = {k: e[k] for k in ("base", "posproceso", "estilo", "palabras") if k in e}
        dets, hechas[f"{nombre} (reentrenado)"], nuevos = _final_supervisado(dev, prueba, diseno, p)
        joblib.dump(nuevos, salida_modelo.format(nombre))
        sistemas[f"{nombre} (reentrenado)"] = ("supervisado", dets)
        print(f"  {nombre} listo", flush=True)

    rejilla = rejilla_no_supervisada()
    e = elecciones["propuesta_pan10"]
    funcion, *args = next(v for v in rejilla["propuesta"] if v[0] == e["variante"])[1]
    regla = e["variante"].rsplit("|", 1)[1]
    sistemas["propuesta (congelada)"] = (
        "no_supervisado",
        aplicar(funcion(prueba, *args), regla, e["umbral"]),
    )
    hechas["propuesta (congelada)"] = e
    dets, hechas["propuesta (adaptación)"] = _propuesta_pan10(
        adaptacion, prueba, pesos_documento(adaptacion), p.procesos
    )
    sistemas["propuesta (adaptación)"] = ("no_supervisado", dets)
    unidas = [
        (regla, (sistema_oraciones_unidas, "corregida"), regla) for regla in ("global", "documento")
    ]
    for nombre, variantes in (
        ("tesis_corregida", rejilla["tesis_corregida"]),
        ("tesis_publicada", rejilla["tesis_publicada"]),
        ("tesis_corregida_unida", unidas),
    ):
        dets, hechas[nombre] = elegir_en_adaptacion(adaptacion, prueba, variantes)
        sistemas[nombre] = ("no_supervisado", dets)
    sistemas["stamatatos_2009"] = ("no_supervisado", detector_stamatatos(prueba))
    sistemas["oberreuter_replica"] = ("no_supervisado", replica_oberreuter(prueba))
    sistemas["marcar_todo"] = ("no_supervisado", marcar_todo(prueba))
    sistemas["marcar_al_azar"] = ("no_supervisado", marcar_al_azar(prueba, p.semilla))
    return sistemas, hechas


def por_longitud_de_caso(docs, dets, categorias: list[list[str]]) -> dict:
    """{categoría: (cobertura media, proporción de casos con alguna detección, n)}."""
    valores = {c: [] for c in CATEGORIAS}
    for d, det, cats in zip(docs, dets, categorias, strict=True):
        for caso, categoria in zip(d["casos"], cats, strict=True):
            c = conteos_documento([caso], det)
            valores[categoria].append((c[0], c[5]))
    return {
        k: (*np.mean(v, axis=0).tolist(), len(v)) if v else (0.0, 0.0, 0)
        for k, v in valores.items()
    }


def medir(docs: list[dict], sistemas: dict, categorias: list, p: Parametros):
    casos = [d["casos"] for d in docs]
    unos = np.ones(len(docs))
    con = np.array([bool(c) for c in casos])
    largos = np.array([d["largo"] for d in docs])
    tercio = np.searchsorted(np.quantile(largos, [1 / 3, 2 / 3]), largos)
    filas, longitud, documento, cribado, bolsa = [], [], [], [], {}
    for nombre, (paradigma, dets) in sistemas.items():
        c = conteos(casos, dets)
        m = {k: float(v) for k, v in medidas_de_conteos(c.sum(axis=0)).items()}
        bolsa[nombre] = _bootstrap(c, unos, p.replicas_bootstrap, p.semilla)
        inf, sup = np.quantile(bolsa[nombre], [0.025, 0.975])
        filas.append(
            {
                "paradigma": paradigma,
                "metodo": nombre,
                "valor": m["plagdet"],
                "ic95_inf": float(inf),
                "ic95_sup": float(sup),
                "precision": m["precision"],
                "recall": m["recall"],
                "granularidad": m["granularidad"],
            }
        )
        for k, (cobertura, tocados, n) in por_longitud_de_caso(docs, dets, categorias).items():
            longitud.append(
                {
                    "metodo": nombre,
                    "caso": k,
                    "casos": n,
                    "cobertura": cobertura,
                    "casos_tocados": tocados,
                }
            )
        for t, etiqueta in enumerate(("cortos", "medios", "largos")):
            parcial = medidas_de_conteos(c[tercio == t].sum(axis=0))
            documento.append(
                {
                    "metodo": nombre,
                    "documentos": etiqueta,
                    **{k: float(v) for k, v in parcial.items()},
                }
            )
        marcado = np.array([bool(x) for x in dets])
        cribado.append(
            {
                "metodo": nombre,
                "con_insercion_marcados": float(marcado[con].mean()),
                "sin_insercion_marcados": float(marcado[~con].mean()),
            }
        )
    return filas, longitud, documento, cribado, bolsa


def contrastar(bolsa: dict, valores: dict) -> list[dict]:
    salida = []
    for a in (f"{m} ({e})" for m in MODELOS for e in ("congelado", "solo umbral", "reentrenado")):
        for b in REFERENCIAS_CONTRASTE:
            inf, sup = np.quantile(bolsa[a] - bolsa[b], [0.025, 0.975])
            salida.append(
                {
                    "contraste": f"{a} − {b}",
                    "diferencia": valores[a] - valores[b],
                    "ic95_inf": float(inf),
                    "ic95_sup": float(sup),
                    "sobre_0": bool(inf > 0),
                }
            )
    return salida


def evaluar_es(
    p: Parametros, prueba: int = 0, verificar: str = "", raiz: Path = DIR_EXPERIMENTOS
) -> Path:
    registro = leer_registro(raiz)
    hecho = registro[registro.run_id.astype(str).str.endswith("-es-final")]
    if not prueba and not verificar and len(hecho):
        raise SystemExit(f"La evaluación en español ya se hizo ({hecho.run_id.iloc[0]}).")
    receta = json.loads(RUTA_RECETA.read_text(encoding="utf-8"))
    verificar_corpus(receta)
    congelados = raiz / CONGELADOS
    sellos = {
        r.name: hashlib.sha256(r.read_bytes()).hexdigest()
        for r in sorted(congelados.glob("modelo_*.joblib"))
    }
    corrida = Corrida(
        "verificacion" if verificar else "prueba" if prueba else "es-final",
        "ambos",
        "es-tesis",
        {
            **p.__dict__,
            "prueba": prueba,
            "modelos_congelados": CONGELADOS,
            "sha256": sellos,
            "modelo_spacy": MODELO,
            "sha256_receta": hashlib.sha256(RUTA_RECETA.read_bytes()).hexdigest(),
        },
        RAIZ / "data" / "pruebas" if prueba or verificar else raiz,
    )
    # La comprobación rápida no toca la parte de prueba
    partes = ("adaptacion", "adaptacion") if prueba else PARTES
    categoria = {
        (d["id"], v): [c["categoria"] for c in x["casos"]]
        for d in receta["documentos"]
        for v, x in d["variantes"].items()
    }
    tablas = {k: [] for k in ("resultados", "contrastes", "casos", "documentos", "cribado")}
    elecciones, detecciones, bolsas, registros = {}, [], {}, []
    for variante in VARIANTES:
        adaptacion = preparar(partes[0], variante, p.procesos, prueba)
        docs = preparar(partes[1], variante, p.procesos, prueba)
        destino = str(corrida.dir / f"modelo_{{}}_reentrenado_{variante}.joblib")
        sistemas, elecciones[variante] = sistemas_de(adaptacion, docs, congelados, p, destino)
        categorias = [categoria[(d["id"], variante)] for d in docs]
        filas, longitud, documento, cribado, bolsa = medir(docs, sistemas, categorias, p)
        bolsas[variante] = bolsa
        valores = {f["metodo"]: f["valor"] for f in filas}
        for clave, tabla in (
            ("resultados", filas),
            ("contrastes", contrastar(bolsa, valores)),
            ("casos", longitud),
            ("documentos", documento),
            ("cribado", cribado),
        ):
            tablas[clave] += [{"variante": variante, **f} for f in tabla]
        registros += [
            {
                **f,
                "particion": f"español {variante} (prueba)"
                if not prueba
                else f"comprobación {variante}",
                "nivel": "intrinseco",
                "metrica": "plagdet",
                "notas": json.dumps(elecciones[variante].get(f["metodo"], "sin elección")),
            }
            for f in filas
        ]
        detecciones += [
            {"variante": variante, "sistema": s, "documento": d["id"], "inicio": a, "fin": b}
            for s, (_, dets) in sistemas.items()
            for d, tramos in zip(docs, dets)
            for a, b in tramos
        ]

    mismo, otro = (bolsas[v] for v in VARIANTES)
    entre = []
    for nombre in mismo:
        inf, sup = np.quantile(otro[nombre] - mismo[nombre], [0.025, 0.975])
        v = {f["variante"]: f["valor"] for f in tablas["resultados"] if f["metodo"] == nombre}
        entre.append(
            {
                "metodo": nombre,
                "otro_menos_mismo": v["otro_tema"] - v["mismo_tema"],
                "ic95_inf": float(inf),
                "ic95_sup": float(sup),
            }
        )
    tablas["entre_variantes"] = entre

    corrida.registrar(registros)
    corrida.guardar_json("elecciones.json", elecciones)
    for nombre, tabla in tablas.items():
        pd.DataFrame(tabla).to_csv(corrida.dir / f"{nombre}.csv", index=False)
    pd.DataFrame(detecciones).to_parquet(corrida.dir / "detecciones.parquet", index=False)
    principal = [
        f
        for f in tablas["contrastes"]
        if f["variante"] == "mismo_tema" and f["contraste"].startswith(PRINCIPAL)
    ]
    veredicto = "SÍ" if all(f["sobre_0"] for f in principal) else "NO"
    texto = [
        "# Evaluación en español (tesis peruanas con fragmentos insertados)",
        "Reglas en `02_corpus_tesis_espanol.md`. Mide inconsistencias de estilo artificiales, no "
        "plagio real. "
        "Métrica de implementación propia.",
        f"**Criterio principal** ({PRINCIPAL}, mismo_tema): generaliza = **{veredicto}**.",
    ]
    r = pd.DataFrame(tablas["resultados"])
    for variante in VARIANTES:
        t = r[r.variante == variante].sort_values("valor", ascending=False)
        texto += [f"## {variante}", _tabla_md(t.drop(columns="variante"))]
    for nombre, titulo in (
        ("contrastes", "Contrastes (IC 95 %)"),
        ("entre_variantes", "Efecto del tema"),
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
