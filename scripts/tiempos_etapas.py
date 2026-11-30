"""Tiempo por etapa, memoria máxima y número de segmentos al analizar PDF de tesis (OBS-008).

Elige PDF locales de distinto tamaño (cuantiles del tamaño de archivo, sin azar) y analiza cada
uno en un proceso nuevo, para que la memoria máxima sea la de ese documento. Las etapas son las de
`es-analizar`, más el alineamiento de la variante por oración. La carga de modelos se mide aparte.

Uso: uv run python scripts/tiempos_etapas.py [n_pdf]
"""

import csv
import json
import resource
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DIR_PDF = RAIZ / "data" / "es" / "pdf"
DESARROLLO = RAIZ / "experimentos" / "20261129-113106-es-propuesta-desarrollo"


def medir(pdf: Path) -> dict:
    import joblib

    from pan_estilo import pan10_rasgos, pan11_rasgos
    from pan_estilo.es_experimento import detectar
    from pan_estilo.es_propuesta import en_ingles, filtrar_parrafo, parrafos_limpios, probabilidades
    from pan_estilo.es_rasgos import activar

    t = {}
    inicio = time.perf_counter()
    activar()
    pan11_rasgos._modelo()
    e = json.loads((DESARROLLO / "elecciones.json").read_text())["propuesta"]
    modelo = joblib.load(DESARROLLO / "modelo_propuesta.joblib")
    t["carga_modelos_s"] = time.perf_counter() - inicio

    inicio = time.perf_counter()
    parrafos = [q for p in parrafos_limpios(pdf) if (q := filtrar_parrafo(p)) and not en_ingles(q)]
    texto = "\n\n".join(parrafos)
    t["extraccion_limpieza_s"] = time.perf_counter() - inicio

    inicio = time.perf_counter()
    oraciones, tokens = pan11_rasgos.analizar(texto)
    t["pos_s"] = time.perf_counter() - inicio

    inicio = time.perf_counter()
    ventanas = pan11_rasgos._ventanas(texto, oraciones, tokens)
    for tam, extra in pan10_rasgos.rasgos_nuevos(texto).items():
        ventanas[tam].update(extra)
    t["rasgos_s"] = time.perf_counter() - inicio

    inicio = time.perf_counter()
    d = {"ventanas": ventanas}
    probs = probabilidades(modelo, [d], e, tuple(e["grupos"]))
    tramos = detectar([d], probs, e)[0]
    t["clasificacion_deteccion_s"] = time.perf_counter() - inicio

    inicio = time.perf_counter()
    upos = [o[2] for o in oraciones]
    pan11_rasgos._mediana_a_referencias(upos)
    t["alineamiento_oraciones_s"] = time.perf_counter() - inicio

    n = len(oraciones)
    referencias = min(n, pan11_rasgos.MAX_REFERENCIAS)
    return {
        "pdf_kb": round(pdf.stat().st_size / 1024),
        "palabras": len(texto.split()),
        "oraciones": n,
        "ventanas": len(ventanas[e["base"]]["tramos"]),
        "tramos_senalados": len(tramos),
        "pares_alineados": n * referencias,
        "pares_matriz_completa": n * (n + 1) // 2,
        **{k: round(v, 3) for k, v in t.items()},
        "total_sin_carga_s": round(sum(v for k, v in t.items() if k != "carga_modelos_s"), 3),
        "memoria_max_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20),
    }


def principal(n: int) -> None:
    pdfs = sorted(DIR_PDF.glob("*.pdf"), key=lambda p: (p.stat().st_size, p.name))
    elegidos = [pdfs[round(i * (len(pdfs) - 1) / (n - 1))] for i in range(n)]
    destino = RAIZ / "experimentos" / f"{datetime.now():%Y%m%d-%H%M%S}-es-tiempos-etapas"
    destino.mkdir(parents=True)
    filas = []
    for pdf in elegidos:
        salida = subprocess.run(
            [sys.executable, __file__, "--uno", str(pdf)], capture_output=True, text=True
        )
        if salida.returncode:
            print(f"{pdf.name}: no aplicable ({salida.stderr.strip().splitlines()[-1]})")
            continue
        fila = json.loads(salida.stdout.strip().splitlines()[-1])
        filas.append({"documento": f"pdf_{len(filas) + 1:02d}", **fila})
        print(filas[-1], flush=True)
    with (destino / "tiempos.csv").open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)
    equipo = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True,
                            text=True).stdout.strip()  # fmt: skip
    config = {"n_pdf": n, "regla": "cuantiles del tamaño de archivo", "equipo": equipo,
              "modelo": str(DESARROLLO.name)}  # fmt: skip
    (destino / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2))
    print("Resultados en", destino)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--uno":
        print(json.dumps(medir(Path(sys.argv[2]))))
    else:
        principal(int(sys.argv[1]) if len(sys.argv) > 1 else 15)
