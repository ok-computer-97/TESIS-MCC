"""Recolecta metadatos (OAI-PMH, oai_dc) de los repositorios de 02_corpus_tesis_espanol.md. No
descarga documentos.

    uv run python -m pan_estilo.es_cosecha
Los metadatos incluyen nombres de autores: quedan en data/, fuera de git.
"""

import gzip
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from .config import RAIZ

REPOSITORIOS = {
    "uni": "https://repositorio.uni.edu.pe/server/oai/request",
    "pucp_tesis": "https://tesis.pucp.edu.pe/server/oai/request",
}
DESTINO = RAIZ / "data" / "es" / "metadatos"
AGENTE = "corpus-research-client/0.1"
PAUSA = 1.0
CAMPOS = ("title", "creator", "subject", "type", "language", "rights", "date", "identifier")
_NS = {"o": "http://www.openarchives.org/OAI/2.0/", "d": "http://purl.org/dc/elements/1.1/"}


def _pedir(url: str, intentos: int = 4) -> bytes:
    for i in range(intentos):
        try:
            peticion = urllib.request.Request(url, headers={"User-Agent": AGENTE})
            with urllib.request.urlopen(peticion, timeout=90) as r:  # noqa: S310 (https fijo)
                return r.read()
        except OSError:
            if i == intentos - 1:
                raise
            time.sleep(15 * (i + 1))


def leer_pagina(xml: bytes) -> tuple[list[dict], str]:
    """(registros no borrados, token de continuación)."""
    raiz = ET.fromstring(xml)
    registros = []
    for r in raiz.findall(".//o:record", _NS):
        cabecera = r.find("o:header", _NS)
        if cabecera.get("status") == "deleted":
            continue
        datos = {c: [e.text or "" for e in r.findall(f".//d:{c}", _NS)] for c in CAMPOS}
        registros.append({"oai": cabecera.findtext("o:identifier", namespaces=_NS), **datos})
    return registros, (raiz.findtext(".//o:resumptionToken", namespaces=_NS) or "")


def cosechar(nombre: str, base: str) -> int:
    ruta = DESTINO / f"{nombre}.jsonl.gz"
    if ruta.exists():
        print(f"{nombre}: ya existe {ruta}")
        return 0
    DESTINO.mkdir(parents=True, exist_ok=True)
    parcial = ruta.with_suffix(".parcial")
    consulta = {"verb": "ListRecords", "metadataPrefix": "oai_dc"}
    total = paginas = 0
    with gzip.open(parcial, "wt", encoding="utf-8") as f:
        while True:
            registros, token = leer_pagina(_pedir(f"{base}?{urllib.parse.urlencode(consulta)}"))
            for r in registros:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            total, paginas = total + len(registros), paginas + 1
            if paginas % 50 == 0:
                print(f"  {nombre}: {total} registros", flush=True)
            if not token:
                break
            consulta = {"verb": "ListRecords", "resumptionToken": token}
            time.sleep(PAUSA)
    parcial.rename(ruta)
    print(f"{nombre}: {total} registros -> {ruta}", flush=True)
    return total


if __name__ == "__main__":
    for nombre, base in REPOSITORIOS.items():
        cosechar(nombre, base)
