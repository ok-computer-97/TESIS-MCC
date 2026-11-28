"""Descarga y verificación del dataset PAN26 Multi-Author Writing Style Analysis."""

import hashlib
import urllib.request
import zipfile
from pathlib import Path

from .config import DIR_DATOS, DIR_RAW, MD5_DATASET, URL_DATASET


def _md5(ruta: Path) -> str:
    resumen = hashlib.md5()
    with ruta.open("rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            resumen.update(bloque)
    return resumen.hexdigest()


def descargar_dataset() -> Path:
    """Descarga (si falta), valida el md5 y descomprime. Es idempotente."""
    DIR_RAW.mkdir(parents=True, exist_ok=True)
    zip_local = DIR_RAW / "mawsa26-pan-zenodo.zip"

    if not zip_local.exists():
        print(f"Descargando {URL_DATASET} ...")
        parcial = zip_local.with_suffix(".part")
        urllib.request.urlretrieve(URL_DATASET, parcial)  # noqa: S310 (URL fija https)
        parcial.rename(zip_local)

    if (obtenido := _md5(zip_local)) != MD5_DATASET:
        raise RuntimeError(f"md5 incorrecto: {obtenido} (esperado {MD5_DATASET})")

    if not DIR_DATOS.exists():
        print("Descomprimiendo ...")
        with zipfile.ZipFile(zip_local) as z:
            z.extractall(DIR_RAW)
    print(f"Dataset listo en {DIR_DATOS}")
    return DIR_DATOS
