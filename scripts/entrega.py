"""C8 de la enmienda 5 (03_metodo_evaluado_y_enmiendas.md): manifiestos, predicciones por documento
y huellas.

Todo se escribe en data/entrega/ (fuera de git); una copia de los dos manifiestos se versiona
en manifiestos/. Sin nombres de personas ni texto de las tesis; los manifiestos
llevan el identificador OAI de cada tesis, que remite a su registro público en el repositorio.

    uv run python scripts/entrega.py
"""

import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from pan_estilo.pan11_datos import leer_documento  # noqa: E402
from pan_estilo.pan11_medidas import conteos_documento  # noqa: E402

DATOS = RAIZ / "data" / "es"
SALIDA = RAIZ / "data" / "entrega"
FINAL = RAIZ / "experimentos" / "20261129-151648-es-propuesta-final"
MODELOS = [
    "experimentos/20261129-113106-es-propuesta-desarrollo/modelo_propuesta.joblib",
    "experimentos/20261129-113106-es-propuesta-desarrollo/modelo_propuesta_sin_gramatical.joblib",
    "experimentos/20261129-095030-es-final/modelo_estilo_palabras_reentrenado_mismo_tema.joblib",
    "experimentos/20261129-095030-es-final/modelo_estilo_palabras_reentrenado_otro_tema.joblib",
    "experimentos/20261128-223713-pan10-final/modelo_estilo_palabras.joblib",
]
RECETAS = [
    "desarrollo",
    "desarrollo_s43",
    "prueba_nueva",
    "control_mismo_documento",
    "control_mismo_autor",
]


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with ruta.open("rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def receta(nombre: str) -> dict:
    return json.loads((RAIZ / "referencias" / f"es_receta_{nombre}.json").read_text("utf-8"))


def manifiesto_tesis() -> pd.DataFrame:
    def leer(nombre):
        with (DATOS / nombre).open(encoding="utf-8") as f:
            return list(csv.DictReader(f))

    # Tesis usadas en el desarrollo: las de su receta (algunas claves de descargas_v1.csv fallaron
    # en la primera descarga y se obtuvieron en la segunda, para la prueba final).
    desarrollo = set(receta("desarrollo")["licencias"])
    prueba = receta("prueba_nueva")
    anfitrionas = {d["anfitriona"] for d in prueba["documentos"]}
    usadas_prueba = set(prueba["licencias"])
    control = {x["clave"]: x["pareja"] for x in leer("descargas_control.csv")}
    filas = {}
    for origen in ("descargas.csv", "descargas_control.csv"):
        for x in leer(origen):
            k = x["clave"]
            if k in desarrollo:
                particion = "desarrollo"
            elif k in anfitrionas:
                particion = "prueba_nueva (anfitriona)"
            elif k in usadas_prueba:
                particion = "prueba_nueva (donante)"
            elif k in control:
                particion = "control mismo autor"
            else:
                particion = "no usada"
            texto = DATOS / "texto" / f"{k}.json"
            filas.setdefault(
                k,
                {
                    "clave": k,
                    "repositorio": x["repositorio"],
                    "area": x["area"],
                    "anio": x["anio"],
                    "licencia": x["licencia"],
                    "oai": x["oai"],
                    "estado_descarga": x["estado"],
                    "palabras_limpias": x["palabras"],
                    "particion": particion,
                    "pareja_control": control.get(k, ""),
                    "sha256_texto_limpio": sha256(texto) if texto.exists() else "",
                },
            )
            if (
                k in control
                and particion != "control mismo autor"
                and "control mismo autor" not in filas[k]["particion"]
            ):
                filas[k]["particion"] += "; control mismo autor"
                filas[k]["pareja_control"] = control[k]
    return pd.DataFrame(filas.values()).sort_values("clave")


def manifiesto_documentos() -> pd.DataFrame:
    filas = []
    for nombre in RECETAS:
        r = receta(nombre)
        for d in r["documentos"]:
            variantes = d.get("variantes") or {"mismo_documento": d}
            for variante, v in variantes.items():
                filas.append(
                    {
                        "conjunto": nombre,
                        "documento": d["id"],
                        "parte": d.get("parte", ""),
                        "anfitriona": d["anfitriona"],
                        "area": d.get("area", ""),
                        "tramo_parrafos": json.dumps(d.get("tramo", "")),
                        "variante": variante,
                        "sha256_documento": v["sha256"],
                        "casos": len(v["casos"]),
                        "casos_detalle": json.dumps(
                            [
                                {
                                    k: c.get(k)
                                    for k in (
                                        "inicio",
                                        "longitud",
                                        "categoria",
                                        "palabras",
                                        "donante",
                                        "reserva",
                                    )
                                }
                                for c in v["casos"]
                            ]
                        ),
                    }
                )
    return pd.DataFrame(filas)


def predicciones() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Detecciones de la prueba final y conteos por documento (permiten rehacer los cuadros)."""
    det = pd.read_parquet(FINAL / "detecciones.parquet")
    conteos = []
    for variante in ("mismo_tema", "otro_tema"):
        carpeta = DATOS / "corpus_v2" / "prueba_nueva" / "prueba_nueva" / variante
        docs = [leer_documento(r) for r in sorted(carpeta.glob("*.xml"))]
        t = det[det.variante == variante]
        for sistema, g in t.groupby("sistema"):
            por_doc = {k: list(zip(x.inicio, x.fin)) for k, x in g.groupby("documento")}
            for d in docs:
                c = conteos_documento(d.casos, por_doc.get(d.id, []))
                conteos.append(
                    {
                        "variante": variante,
                        "sistema": sistema,
                        "documento": d.id,
                        **dict(
                            zip(
                                (
                                    "suma_cobertura",
                                    "casos",
                                    "suma_precision",
                                    "detecciones",
                                    "suma_granularidad",
                                    "casos_detectados",
                                ),
                                c.tolist(),
                            )
                        ),
                    }
                )
    return det, pd.DataFrame(conteos)


def main() -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)
    tesis = manifiesto_tesis()
    tesis.to_csv(SALIDA / "manifiesto_tesis.csv", index=False)
    manifiesto_documentos().to_csv(SALIDA / "manifiesto_documentos.csv", index=False)
    det, conteos = predicciones()
    det.to_csv(SALIDA / "predicciones_prueba_final.csv", index=False)
    conteos.to_csv(SALIDA / "conteos_por_documento_prueba_final.csv", index=False)
    huellas = {
        **{m: sha256(RAIZ / m) for m in MODELOS if (RAIZ / m).exists()},
        **{
            f"referencias/es_receta_{n}.json": sha256(RAIZ / "referencias" / f"es_receta_{n}.json")
            for n in RECETAS
        },
        "uv.lock": sha256(RAIZ / "uv.lock"),
    }
    for r in sorted(SALIDA.glob("*.csv")):
        huellas[f"data/entrega/{r.name}"] = sha256(r)
    (SALIDA / "huellas.json").write_text(json.dumps(huellas, indent=1), encoding="utf-8")
    print(tesis.particion.value_counts().to_string())
    print(f"{len(det)} detecciones; {len(conteos)} filas de conteos")
    print(np.unique(list(huellas)).size, "huellas en", SALIDA / "huellas.json")


if __name__ == "__main__":
    main()
