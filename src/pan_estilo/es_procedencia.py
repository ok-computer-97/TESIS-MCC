"""Control de procedencia C7b (enmienda 5 de PROPUESTA_ES.md): tesis de autores con dos tesis.

Descarga las dos tesis de hasta 150 autores con las reglas de ES.md. El registro va aparte
(`descargas_control.csv`) para no alterar `descargas.csv`, del que dependen las particiones ya
usadas. Los nombres de autor solo se usan aquí para emparejar; no se guardan.
"""

import csv
import gzip
import hashlib
import json
import re
from collections import defaultdict

import numpy as np

from .es_cosecha import DESTINO, REPOSITORIOS
from .es_descarga import anio, area, clave, cumple, descargar_pdf, preparar_texto

REGISTRO = DESTINO.parent / "descargas_control.csv"
AUTORES = 150
CAMPOS = ["clave", "pareja", "repositorio", "area", "anio", "licencia", "oai", "estado", "palabras"]


def _autor(r: dict) -> str:
    return " ".join(sorted(re.findall(r"\w+", r["creator"][0].lower())))


def parejas(semilla: int = 42, n: int = AUTORES) -> list[list[dict]]:
    """Autores con dos o más tesis elegibles, sin los vistos en desarrollo; sorteo de `n`."""
    por_autor = defaultdict(list)
    for repositorio in REPOSITORIOS:
        with gzip.open(DESTINO / f"{repositorio}.jsonl.gz", "rt", encoding="utf-8") as f:
            for x in f:
                r = json.loads(x)
                if cumple(r):
                    por_autor[_autor(r)].append({**r, "repositorio": repositorio})
    with (DESTINO.parent / "descargas_v1.csv").open(encoding="utf-8") as f:
        desarrollo = {x["clave"] for x in csv.DictReader(f)}
    candidatos = [
        sorted(v, key=lambda r: r["oai"])
        for _, v in sorted(por_autor.items())
        if len(v) >= 2 and not any(clave(r) in desarrollo for r in v)
    ]
    orden = np.random.default_rng(semilla).permutation(len(candidatos))
    return [candidatos[i][:2] for i in orden[:n]]


def descargar_parejas() -> None:
    hechas = {}
    if REGISTRO.exists():
        with REGISTRO.open(encoding="utf-8") as f:
            hechas = {x["clave"]: x for x in csv.DictReader(f)}
    hechas = {k: v for k, v in hechas.items() if not v["estado"].startswith("error")}
    lista = parejas()
    print(f"{len(lista)} autores sorteados", flush=True)
    with REGISTRO.open("w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, CAMPOS)
        escritor.writeheader()
        escritor.writerows(hechas.values())
        for k, par in enumerate(lista):
            # Identificador de pareja sin el nombre del autor
            pareja = hashlib.sha256("|".join(clave(r) for r in par).encode()).hexdigest()[:12]
            for r in par:
                if clave(r) in hechas:
                    continue
                estado, palabras = descargar_pdf(r), 0
                if estado == "ok":
                    estado, palabras = preparar_texto(r)
                licencia = next(x for x in r["rights"] if "creativecommons.org/licenses" in x)
                escritor.writerow(
                    {"clave": clave(r), "pareja": pareja, "repositorio": r["repositorio"],
                     "area": area(r), "anio": anio(r), "licencia": licencia, "oai": r["oai"],
                     "estado": estado, "palabras": palabras}
                )  # fmt: skip
                f.flush()
            if (k + 1) % 10 == 0:
                print(f"  {k + 1}/{len(lista)} autores", flush=True)
    print("Listo", flush=True)


if __name__ == "__main__":
    descargar_parejas()
