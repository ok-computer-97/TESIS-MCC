"""Selección de tesis (ES.md) y descarga secuencial de su PDF por la API pública de DSpace."""

import gzip
import json
import re
import time
import urllib.parse
from collections import defaultdict

import numpy as np

from .es_cosecha import DESTINO, REPOSITORIOS, _pedir

DIR_PDF = DESTINO.parent / "pdf"
PAUSA = 3.0
MAX_BYTES = 40_000_000
_CERRADO = ("restrictedAccess", "closedAccess", "embargoedAccess", "c_16ec", "c_14cb", "c_f1cf")


def anio(r: dict) -> int:
    """Año más antiguo de las fechas (las otras son de carga en el repositorio)."""
    anios = [int(d[:4]) for d in r["date"] if re.match(r"(19|20)\d\d", d)]
    return min(anios, default=9999)


def area(r: dict) -> str:
    """Área OCDE a dos niveles (p. ej. 5.03); 'sin' si no consta."""
    for s in r["subject"]:
        if m := re.search(r"ocde/ford#(\d\.\d\d)", s):
            return m.group(1)
    return "sin"


def cumple(r: dict) -> bool:
    return (
        any(re.search(r"(bachelor|master)Thesis", t) for t in r["type"])
        and any(i in ("spa", "es") for i in r["language"])
        and len(set(r["creator"])) == 1
        and any("creativecommons.org/licenses" in x for x in r["rights"])
        and not any(c in x for x in r["rights"] for c in _CERRADO)
        and anio(r) <= 2021
    )


def candidatas(semilla: int = 42) -> list[dict]:
    """Candidatas en orden de descarga: alterna estratos (repositorio, área); un autor una vez."""
    estratos = defaultdict(list)
    vistos = set()
    for repositorio in REPOSITORIOS:
        with gzip.open(DESTINO / f"{repositorio}.jsonl.gz", "rt", encoding="utf-8") as f:
            registros = sorted((json.loads(x) for x in f), key=lambda r: r["oai"])
        for r in filter(cumple, registros):
            autor = " ".join(sorted(re.findall(r"\w+", r["creator"][0].lower())))
            if autor not in vistos:
                vistos.add(autor)
                estratos[(repositorio, area(r))].append({**r, "repositorio": repositorio})
    azar = np.random.default_rng(semilla)
    colas = [[v[i] for i in azar.permutation(len(v))] for _, v in sorted(estratos.items())]
    salida = []
    while any(colas):  # una por estrato en cada vuelta
        salida += [c.pop() for c in colas if c]
    return salida


def clave(r: dict) -> str:
    return r["repositorio"] + "_" + r["oai"].rsplit("/", 1)[-1]


def _json(url: str) -> dict:
    time.sleep(PAUSA / 3)
    return json.loads(_pedir(url, intentos=2))


def url_pdf(r: dict) -> tuple[str, int] | None:
    """(URL, bytes) del PDF más grande del paquete ORIGINAL."""
    api = REPOSITORIOS[r["repositorio"]].replace("/oai/request", "/api")
    handle = next(i for i in r["identifier"] if "hdl.handle.net/" in i).split("handle.net/")[1]
    item = _json(f"{api}/pid/find?id={urllib.parse.quote('hdl:' + handle, safe=':/')}")
    paquetes = _json(item["_links"]["bundles"]["href"])["_embedded"]["bundles"]
    original = next((p for p in paquetes if p["name"] == "ORIGINAL"), None)
    if original is None:
        return None
    archivos = _json(original["_links"]["bitstreams"]["href"])["_embedded"]["bitstreams"]
    pdfs = [a for a in archivos if a["name"].lower().endswith(".pdf")]
    if not pdfs:
        return None
    mayor = max(pdfs, key=lambda a: a["sizeBytes"])
    return mayor["_links"]["content"]["href"], mayor["sizeBytes"]


def descargar_pdf(r: dict) -> str:
    """Descarga si falta. Devuelve 'ok' o el motivo del descarte."""
    ruta = DIR_PDF / f"{clave(r)}.pdf"
    if ruta.exists():
        return "ok"
    try:
        encontrado = url_pdf(r)
        if encontrado is None:
            return "sin PDF"
        url, tamano = encontrado
        if tamano > MAX_BYTES:
            return "demasiado grande"
        time.sleep(PAUSA)
        contenido = _pedir(url, intentos=2)
    except (OSError, KeyError, StopIteration, ValueError) as e:
        return f"error: {type(e).__name__}"
    if not contenido.startswith(b"%PDF"):
        return "no es PDF"
    DIR_PDF.mkdir(parents=True, exist_ok=True)
    ruta.write_bytes(contenido)
    return "ok"
