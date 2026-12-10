"""C1 de la enmienda 5 (03_metodo_evaluado_y_enmiendas.md): cotejo de plagdet con el evaluador
oficial de PAN.

El script oficial (pan-webis-de/pan-code,
sepln09/pan09-plagiarism-detection-performance-measures.py, commit c7d74d0, licencia MIT) se
adaptó a Python 3 solo en la sintaxis de `print` y de `except` (diferencia en
data/raw/pan_oficial/adaptacion_py3.diff); sus pruebas unitarias pasan. Se ejecuta
como programa aparte, con las mismas anotaciones y detecciones que la implementación propia.

    uv run python scripts/evaluador_oficial.py
"""

import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from xml.sax.saxutils import quoteattr

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from pan_estilo.pan11_datos import leer_documento  # noqa: E402
from pan_estilo.pan11_medidas import evaluar  # noqa: E402
from pan_estilo.registro import Corrida  # noqa: E402

OFICIAL = RAIZ / "data" / "raw" / "pan_oficial" / "pan09_py3.py"
PAN11 = RAIZ / "data/raw/pan-pc-11/corpus/pan-plagiarism-corpus-2011/intrinsic-detection-corpus"
PAN11_CORRIDA = RAIZ / "experimentos" / "20261128-105216-pan11"
ES_CORRIDA = RAIZ / "experimentos" / "20261129-151648-es-propuesta-final"
ES_CORPUS = RAIZ / "data" / "es" / "corpus_v2" / "prueba_nueva" / "prueba_nueva"
TOLERANCIA = 1e-6
MEDIDAS = ("plagdet", "recall", "precision", "granularidad")


def escribir_detecciones(carpeta: Path, dets: dict[str, list[tuple[int, int]]]) -> None:
    """Un XML por documento con detecciones, en el formato de PAN."""
    carpeta.mkdir(parents=True)
    for doc, tramos in dets.items():
        lineas = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f"<document reference={quoteattr(doc + '.txt')}>",
        ]
        lineas += [
            f'<feature name="detected-plagiarism" this_offset="{a}" this_length="{b - a}"/>'
            for a, b in tramos
        ]
        (carpeta / f"{doc}.xml").write_text("\n".join([*lineas, "</document>"]) + "\n", "utf-8")


def oficial(casos: Path, detecciones: Path, micro: bool = False) -> dict[str, float]:
    orden = [sys.executable, "-I", str(OFICIAL), "-p", str(casos), "-d", str(detecciones)]
    salida = subprocess.run(
        orden + (["--micro"] if micro else []), capture_output=True, text=True, check=True
    ).stdout
    valores = dict(
        re.findall(r"^(Plagdet Score|Recall|Precision|Granularity) (\S+)$", salida, re.M)
    )
    nombres = dict(zip(("Plagdet Score", "Recall", "Precision", "Granularity"), MEDIDAS))
    return {nombres[k]: float(v) for k, v in valores.items()}


def casos_oficiales(carpeta: Path) -> int:
    """Casos que lee el script oficial (usa un conjunto: los duplicados exactos cuentan una vez)."""
    codigo = (
        "import sys; sys.path.insert(0, sys.argv[1]); import pan09_py3 as m; "
        "print(len(m.extract_annotations_from_files(sys.argv[2], 'plagiarism')))"
    )
    r = subprocess.run(
        [sys.executable, "-I", "-c", codigo, str(OFICIAL.parent), str(carpeta)],
        capture_output=True,
        text=True,
        check=True,
    )
    return int(r.stdout.strip())


def cotejar(nombre, carpeta_casos, docs, dets_por_sistema, tmp, filas) -> None:
    casos = [d.casos for d in docs]
    n_propio = sum(len(c) for c in casos)
    n_oficial = casos_oficiales(carpeta_casos)
    print(f"[{nombre}] casos: propios {n_propio}, oficial {n_oficial}", flush=True)
    for sistema, dets in dets_por_sistema.items():
        lista = [dets.get(d.id, []) for d in docs]
        destino = tmp / nombre / re.sub(r"\W+", "_", sistema)
        escribir_detecciones(destino, {d.id: dets[d.id] for d in docs if d.id in dets})
        inicio = time.time()
        propio = evaluar(casos, lista)
        of = oficial(carpeta_casos, destino)
        micro = oficial(carpeta_casos, destino, micro=True)
        fila = {
            "conjunto": nombre,
            "sistema": sistema,
            "documentos": len(docs),
            "casos_propios": n_propio,
            "casos_oficial": n_oficial,
            "detecciones": sum(len(x) for x in lista),
            "detecciones_duplicadas": sum(len(x) - len(set(x)) for x in lista),
            "segundos_oficial": round(time.time() - inicio, 1),
        }
        for m in MEDIDAS:
            fila |= {
                f"{m}_propio": propio[m],
                f"{m}_oficial": of[m],
                f"{m}_dif": propio[m] - of[m],
                f"{m}_oficial_micro": micro[m],
            }
        fila["dentro_tolerancia"] = all(abs(fila[f"{m}_dif"]) <= TOLERANCIA for m in MEDIDAS)
        filas.append(fila)
        print(
            f"  {sistema}: plagdet propio {propio['plagdet']:.6f} oficial {of['plagdet']:.6f}"
            f" ({fila['segundos_oficial']} s)",
            flush=True,
        )


def agrupar(tabla: pd.DataFrame, filtro=None) -> dict[str, dict[str, list]]:
    salida: dict = {}
    if filtro is not None:
        tabla = tabla[filtro]
    for (s, doc), g in tabla.groupby(["sistema", "documento"]):
        salida.setdefault(s, {})[doc] = list(zip(g.inicio.astype(int), g.fin.astype(int)))
    return salida


def casos_limite(tmp: Path, solo: str = "") -> tuple[Path, list, dict]:
    """Documentos escritos a mano para los bordes de la medida."""
    casos = {
        "limite-a": [(100, 200)],  # detección exacta
        "limite-b": [(100, 200)],  # dos detecciones solapadas
        "limite-c": [(100, 200)],  # dos detecciones contiguas
        "limite-d": [(100, 200), (300, 400)],  # una detección sobre dos casos
        "limite-e": [],  # sin casos, con una detección (falso positivo)
        "limite-f": [(0, 50)],  # caso sin ninguna detección
        "limite-g": [],  # documento vacío: sin casos ni detecciones
    }
    dets = {
        "limite-a": [(100, 200)],
        "limite-b": [(90, 160), (150, 210)],
        "limite-c": [(100, 150), (150, 200)],
        "limite-d": [(150, 350)],
        "limite-e": [(10, 20)],
        "limite-f": [],
        "limite-g": [],
    }
    if solo:
        casos, dets = {solo: casos[solo]}, {solo: dets[solo]}
    carpeta = tmp / f"limite_casos{solo}"
    carpeta.mkdir(parents=True)
    for doc, tramos in casos.items():
        lineas = ['<?xml version="1.0" encoding="UTF-8"?>', f'<document reference="{doc}.txt">']
        lineas += [
            f'<feature name="plagiarism" this_offset="{a}" this_length="{b - a}"/>'
            for a, b in tramos
        ]
        (carpeta / f"{doc}.xml").write_text("\n".join([*lineas, "</document>"]) + "\n", "utf-8")
    docs = [leer_documento(r) for r in sorted(carpeta.glob("*.xml"))]
    return carpeta, docs, {k: v for k, v in dets.items() if v}


def main() -> None:
    corrida = Corrida(
        "cotejo-evaluador-oficial",
        "ambos",
        "pan-pc-11+es-tesis",
        {"oficial": str(OFICIAL.relative_to(RAIZ)), "tolerancia": TOLERANCIA},
    )
    filas: list = []
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        carpeta, docs, dets = casos_limite(tmp)
        cotejar("casos_limite", carpeta, docs, {"a_mano": dets}, tmp, filas)
        for letra in "abcdefg":
            carpeta, docs, dets = casos_limite(tmp, f"limite-{letra}")
            cotejar(f"limite-{letra}", carpeta, docs, {"a_mano": dets}, tmp, filas)

        carpeta = PAN11 / "suspicious-document"
        docs = sorted((leer_documento(r) for r in carpeta.glob("*/*.xml")), key=lambda d: d.id)
        tabla = pd.read_parquet(PAN11_CORRIDA / "detecciones.parquet")
        cotejar("pan-pc-11", carpeta, docs, agrupar(tabla), tmp, filas)

        tabla = pd.read_parquet(ES_CORRIDA / "detecciones.parquet")
        for variante in ("mismo_tema", "otro_tema"):
            carpeta = ES_CORPUS / variante
            docs = [leer_documento(r) for r in sorted(carpeta.glob("*.xml"))]
            cotejar(
                f"es-{variante}",
                carpeta,
                docs,
                agrupar(tabla, tabla.variante == variante),
                tmp,
                filas,
            )

    t = pd.DataFrame(filas)
    t.to_csv(corrida.dir / "cotejo.csv", index=False)
    # Contra lo registrado en las corridas originales
    registrados = []
    for nombre, ruta in (("pan-pc-11", PAN11_CORRIDA), ("es", ES_CORRIDA)):
        r = pd.read_csv(ruta / "resultados.csv")
        registrados.append(r.assign(conjunto_original=nombre))
    corrida.guardar_json(
        "resumen.json",
        {
            "filas": len(t),
            "dentro_tolerancia": int(t.dentro_tolerancia.sum()),
            "max_dif_abs": {m: float(np.abs(t[f"{m}_dif"]).max()) for m in MEDIDAS},
        },
    )
    pd.concat(registrados).to_csv(corrida.dir / "resultados_registrados.csv", index=False)
    print(json.dumps(json.loads((corrida.dir / "resumen.json").read_text()), indent=1))
    print(corrida.dir)


if __name__ == "__main__":
    main()
