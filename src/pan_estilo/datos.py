"""Lectura del formato oficial: `problem-X.txt` y `truth-problem-X.json`."""

import json
import random
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Documento:
    id: str
    oraciones: list[str]  # una por línea; el corpus ya viene segmentado
    cambios: list[int] | None  # un valor por par consecutivo (None si no hay verdad)
    autores: int | None


def leer_documento(ruta_txt: Path) -> Documento:
    """Lee un problema. NO se vuelve a segmentar: la línea es la unidad de evaluación."""
    id_doc = ruta_txt.stem.removeprefix("problem-")
    with ruta_txt.open("r", encoding="utf-8", newline="") as f:
        oraciones = f.read().split("\n")

    ruta_verdad = ruta_txt.with_name(f"truth-problem-{id_doc}.json")
    cambios = autores = None
    if ruta_verdad.exists():
        verdad = json.loads(ruta_verdad.read_text(encoding="utf-8"))
        cambios, autores = verdad["changes"], verdad["authors"]
        if len(oraciones) != len(cambios) + 1:
            raise ValueError(
                f"{ruta_txt}: {len(oraciones)} líneas para {len(cambios)} pares etiquetados"
            )
    return Documento(id_doc, oraciones, cambios, autores)


def cargar_particion(
    directorio: Path, max_docs: int = 0, semilla: int = 42, saltar: int = 0
) -> list[Documento]:
    """Carga una muestra reproducible de documentos de un directorio.

    Con la misma semilla, `saltar` permite obtener muestras disjuntas (entrenar / ajustar).
    """
    rutas = sorted(directorio.glob("problem-*.txt"), key=lambda r: int(r.stem.split("-")[1]))
    if not rutas:
        raise FileNotFoundError(
            f"No hay problemas en {directorio}. Ejecuta `pan-estilo descargar`."
        )
    if max_docs or saltar:
        random.Random(semilla).shuffle(rutas)
        rutas = rutas[saltar : saltar + max_docs if max_docs else None]
    return [leer_documento(r) for r in rutas]
