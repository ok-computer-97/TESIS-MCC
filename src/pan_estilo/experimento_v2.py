"""Selección en ajuste, diagnóstico en desarrollo y evaluación única en reserva."""

import json
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

from .analisis_v2 import analizar_documentos
from .config import DIR_DATOS, DIR_SALIDAS, Parametros
from .datos import cargar_particion
from .decision import ajustar_umbral, z_por_documento
from .evaluacion import bootstrap_f1, conteos_por_documento, metricas
from .metodos import calcular_puntuaciones, matriz_supervisada
from .pipeline import _verdad, cronometro
from .prediccion import escribir_soluciones
from .propuesta import CONJUNTOS_VISTAS, VENTANAS, variantes
from .propuesta_v2 import NUEVAS, columnas_de, distancias_v2, fusionar, variantes_v2
from .reportes import _tabla_md

INICIOS = {"ajuste": 3000, "desarrollo": 5000, "reserva": 7000}
TAMANOS = {"ajuste": 2000, "desarrollo": 2000, "reserva": 2250}
VISTAS = ("car", "pos", "func", "punt", "long", "lev", *NUEVAS)


def _cargar(nivel: str, nombre: str, p: Parametros, prueba: int):
    """En modo prueba, la 'reserva' es otro trozo de desarrollo: la real no se toca."""
    inicio, n = INICIOS[nombre], TAMANOS[nombre]
    if prueba:
        inicio, n = (INICIOS["desarrollo"] + prueba if nombre == "reserva" else inicio), prueba
    docs = cargar_particion(DIR_DATOS / nivel / "train", n, p.semilla, saltar=inicio)
    analisis = analizar_documentos(docs, f"{nivel}-{nombre}", p.procesos)
    return docs, analisis


def _ganadora_v1(nivel: str) -> tuple[str, str]:
    """Variante y regla que v1 eligió en ajuste."""
    tabla = pd.read_csv(DIR_SALIDAS / "propuesta" / "todas_las_variantes.csv")
    t = tabla[(tabla.nivel == nivel) & (tabla.familia == "fronteras")]
    fila = t.loc[t.f1_ajuste.idxmax()]
    return fila.variante, fila.regla


def _puntuaciones_comparadores(docs, analisis, originales, nombre_v1, ids):
    """v1 sin cambios y las dos líneas base."""
    pos = analisis.upos.tolist()
    largos = np.cumsum([len(d.oraciones) for d in docs])
    pos_docs = [pos[f - len(d.oraciones) : f] for f, d in zip(largos, docs)]
    base = calcular_puntuaciones(docs, pos_docs)
    v1 = next(x for n, _, x in variantes(originales, ids) if n == nombre_v1)
    return {"v1": v1, "char_3gramas": base["char_3gramas"], "longitud": base["longitud"]}, base


def diagnostico(tabla: pd.DataFrame, y: np.ndarray) -> pd.DataFrame:
    """¿Cada señal separa cambio de no cambio, y aporta algo distinto de la longitud?"""
    filas = []
    for vista in VISTAS:
        for w in VENTANAS:
            x = tabla[f"{vista}_w{w}"].to_numpy()
            ok = ~np.isnan(x)
            fila = {"senal": vista, "ventana": w, "fraccion_sin_dato": float(1 - ok.mean())}
            fila["auc"] = float(roc_auc_score(y[ok], x[ok]))
            for ref in ("long", "car"):
                otra = tabla[f"{ref}_w{w}"].to_numpy()
                comun = ok & ~np.isnan(otra)
                fila[f"spearman_{ref}"] = float(spearmanr(x[comun], otra[comun]).statistic)
            filas.append(fila)
    return pd.DataFrame(filas)


def ejecutar_nivel(nivel, p, destino: Path, tiempos: list, prueba: int):
    nombre_v1, regla_v1 = _ganadora_v1(nivel)
    base_v1, escala_v1, *_ = nombre_v1.split("|")
    if base_v1 not in ("car+pos+func+punt", "todas") or escala_v1 not in ("w1", "multi"):
        raise RuntimeError(f"La ganadora v1 ({nombre_v1}) queda fuera de la rejilla v2")
    assert base_v1 in CONJUNTOS_VISTAS

    # 1) AJUSTE: elegir variante v2 y umbrales
    with cronometro(tiempos, nivel, "ajuste"):
        docs, analisis = _cargar(nivel, "ajuste", p, prueba)
        y, ids = _verdad(docs)
        originales, corregidas = distancias_v2(docs, analisis)
        rejilla = {}
        for nombre, x in variantes_v2(corregidas):
            umbral, _, curva = ajustar_umbral(x, y, "global")
            rejilla[nombre] = (umbral, float(curva.max()))
        ganadora = max(rejilla, key=lambda n: rejilla[n][1])
        comparadores, _ = _puntuaciones_comparadores(docs, analisis, originales, nombre_v1, ids)
        reglas = {"v1": regla_v1, "char_3gramas": "global", "longitud": "documento"}
        if nivel == "easy":
            reglas["longitud"] = "global"
        umbrales = {}
        for nombre, x in comparadores.items():
            v = z_por_documento(x, ids) if reglas[nombre] == "documento" else x
            umbrales[nombre] = ajustar_umbral(v, y, reglas[nombre])[0]

    # 2) DESARROLLO: diagnóstico de cada señal (no selecciona nada)
    with cronometro(tiempos, nivel, "diagnóstico"):
        docs, analisis = _cargar(nivel, "desarrollo", p, prueba)
        y, _ = _verdad(docs)
        diag = diagnostico(distancias_v2(docs, analisis)[1], y)
        diag.insert(0, "nivel", nivel)

    # 3) RESERVA: todo congelado
    with cronometro(tiempos, nivel, "reserva"):
        docs, analisis = _cargar(nivel, "reserva", p, prueba)
        y, ids = _verdad(docs)
        originales, corregidas = distancias_v2(docs, analisis)
        comparadores, base = _puntuaciones_comparadores(docs, analisis, originales, nombre_v1, ids)
        preds = {
            n: (z_por_documento(x, ids) if reglas[n] == "documento" else x) > umbrales[n]
            for n, x in comparadores.items()
        }
        preds["predict_0"] = np.zeros(len(y), dtype=bool)

        paquete = joblib.load(DIR_SALIDAS / "modelos" / f"{nivel}.joblib")
        prob = paquete["modelo"].predict_proba(matriz_supervisada(docs, base))[:, 1]
        preds["supervisado"] = (
            prob > paquete["umbrales"][("supervisado_combinado", "global")]["umbral"]
        )

        for nombre, x in variantes_v2(corregidas):
            preds[f"rejilla:{nombre}"] = x > rejilla[nombre][0]
        preds["v2"] = preds[f"rejilla:{ganadora}"]

        conteos = {n: conteos_por_documento(y, v.astype(np.int64), ids) for n, v in preds.items()}
        replicas = {n: bootstrap_f1(c, p.replicas_bootstrap, p.semilla) for n, c in conteos.items()}

    def f1(n):
        return float(metricas(conteos[n].sum(axis=0))["f1_macro"])

    def diferencia(a, b):
        d = replicas[a] - replicas[b]
        inf, sup = np.quantile(d, [0.025, 0.975])
        return f"{f1(a) - f1(b):+.3f} [{inf:+.3f}, {sup:+.3f}]"

    resumen = []
    for sistema in ("v2", "v1", "char_3gramas", "longitud", "predict_0", "supervisado"):
        m = metricas(conteos[sistema].sum(axis=0))
        resumen.append(
            {
                "nivel": nivel,
                "sistema": sistema,
                "variante": {"v2": ganadora, "v1": nombre_v1}.get(sistema, sistema),
                "f1_macro": f1(sistema),
                "precision_cambio": float(m["precision_cambio"]),
                "recall_cambio": float(m["recall_cambio"]),
                "v2_menos_sistema": diferencia("v2", sistema),
            }
        )

    # Ablación: misma base y ventana que v1; el umbral de cada paso se fijó en ajuste
    pasos = [("v1", "v1", None)] + [
        (etiqueta, f"rejilla:{base_v1}|{extra}|{escala_v1}", "v1")
        for etiqueta, extra in (
            ("v1 corregida", "ninguno"),
            ("+ funcsec", "funcsec"),
            ("+ mascara", "mascara"),
            ("+ pos3", "pos3"),
            ("+ las tres", "los_tres"),
        )
    ]
    corregida = pasos[1][1]
    ablacion = [
        {
            "nivel": nivel,
            "paso": etiqueta,
            "f1_macro": f1(clave),
            "vs_v1": diferencia(clave, "v1"),
            "vs_v1_corregida": diferencia(clave, corregida),
        }
        for etiqueta, clave, _ in pasos
    ]
    grid = pd.DataFrame(
        [
            {
                "nivel": nivel,
                "variante": n,
                "umbral": u,
                "f1_ajuste": a,
                "f1_reserva": f1(f"rejilla:{n}"),
            }
            for n, (u, a) in rejilla.items()
        ]
    )
    base_col, extra_col, escala_col = ganadora.split("|")
    assert np.array_equal(
        preds["v2"],
        fusionar(corregidas, columnas_de(base_col, extra_col, escala_col)) > rejilla[ganadora][0],
    )
    escribir_soluciones(docs, preds["v2"], destino / "soluciones" / nivel)
    return pd.DataFrame(resumen), pd.DataFrame(ablacion), grid, diag


def ejecutar_v2(niveles: list[str], p: Parametros, destino: Path, prueba: int) -> None:
    if not prueba and (destino / "resumen_reserva.csv").exists():
        raise SystemExit(
            "La reserva ya se evaluó. Se usa una sola vez; si de verdad quieres repetirla, "
            f"borra {destino} y déjalo documentado."
        )
    destino.mkdir(parents=True, exist_ok=True)
    tiempos: list = []
    partes = [ejecutar_nivel(n, p, destino, tiempos, prueba) for n in niveles]
    resumen, ablacion, grid, diag = (pd.concat(t, ignore_index=True) for t in zip(*partes))
    diag.to_csv(destino / "diagnostico_senales.csv", index=False)
    grid.to_csv(destino / "rejilla.csv", index=False)
    ablacion.to_csv(destino / "ablacion.csv", index=False)
    pd.DataFrame(tiempos).to_csv(destino / "tiempos.csv", index=False)
    resumen.to_csv(destino / "resumen_reserva.csv", index=False)
    (destino / "run_info.json").write_text(
        json.dumps(
            {
                "fecha": datetime.now().isoformat(timespec="seconds"),
                "parametros": p.__dict__,
                "particiones": INICIOS,
                "tamanos": TAMANOS,
                "modo_prueba": prueba,
            },
            indent=2,
        )
    )
    texto = [
        "# Propuesta v2: resultados en reserva",
        "Variante y umbral elegidos en ajuste. Ver `07_pan26_propuesta_orden_palabras.md`.",
        "## Resumen (v2_menos_sistema: diferencia de F1 macro e IC 95 %)",
        _tabla_md(resumen.assign(variante=resumen.variante.str.replace("|", " · "))),
        "## Ablación (qué aporta cada cambio)",
        _tabla_md(ablacion),
        "## Diagnóstico de señales en desarrollo (hard, ventana 1 y 3)",
        "AUC 0.5 = no separa. `spearman_long` y `spearman_car`: parecido con la longitud y con "
        "los 3-gramas de caracteres.",
        _tabla_md(diag[(diag.nivel == diag.nivel.iloc[-1]) & diag.ventana.isin([1, 3])]),
    ]
    (destino / "reporte.md").write_text("\n\n".join(texto) + "\n", encoding="utf-8")
