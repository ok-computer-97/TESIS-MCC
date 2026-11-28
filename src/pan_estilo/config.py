"""Rutas y parámetros centrales del experimento."""

from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
DIR_RAW = RAIZ / "data" / "raw"
DIR_DATOS = DIR_RAW / "mawsa26-pan-zenodo"
DIR_CACHE = RAIZ / "data" / "cache"
DIR_SALIDAS = RAIZ / "outputs"
RUTA_OFICIALES = RAIZ / "referencias" / "resultados_oficiales_pan26.csv"

# Registro de Zenodo del dataset (licencia CC-BY-4.0)
URL_DATASET = "https://zenodo.org/api/records/19068843/files/mawsa26-pan-zenodo.zip/content"
MD5_DATASET = "40008591e57ec4c72139426e55957456"

NIVELES = ("easy", "medium", "hard")
MODELO_SPACY = "en_core_web_sm"


@dataclass(frozen=True)
class Parametros:
    """Parámetros de una ejecución. Se guardan en `run_info.json`."""

    semilla: int = 42
    docs_entrenamiento: int = 3000  # train: entrena el método supervisado
    docs_ajuste: int = 2000  # train (disjunto): elige umbrales y k
    docs_validacion: int = 0  # 0 = toda la validación (2 250 documentos)
    replicas_bootstrap: int = 1000
    procesos: int = 8
