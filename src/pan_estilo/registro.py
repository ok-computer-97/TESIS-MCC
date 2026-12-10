"""Seguimiento de experimentos (no supervisados y supervisados) sin servicios externos.

Cada corrida crea `experimentos/<run_id>/` con:
  config.json     parámetros, versiones, comando y huellas
  codigo.tar.gz   copia exacta del código, dependencias y reglas usadas
  (artefactos)    modelos, predicciones y tablas de la corrida
y añade una fila por sistema evaluado a `experimentos/registro.csv`.
"""

import hashlib
import json
import platform
import subprocess
import sys
import tarfile
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

import pandas as pd

from .config import RAIZ

DIR_EXPERIMENTOS = RAIZ / "experimentos"
COLUMNAS = [
    "run_id",
    "fecha",
    "paradigma",
    "dataset",
    "particion",
    "nivel",
    "metodo",
    "metrica",
    "valor",
    "ic95_inf",
    "ic95_sup",
    "precision",
    "recall",
    "granularidad",
    "semilla",
    "sha_codigo",
    "sha_lock",
    "notas",
]
PAQUETES = (
    "numpy",
    "scipy",
    "pandas",
    "scikit-learn",
    "spacy",
    "en-core-web-sm",
    "es-core-news-lg",
    "rapidfuzz",
    "torch",
    "transformers",
)


def archivos_de_codigo() -> list[Path]:
    """Todo lo necesario para repetir una corrida (sin datos ni resultados)."""
    patrones = (
        "src/**/*.py",
        "tests/*.py",
        "referencias/*",
        "*.md",
        "docs/*.md",
        "pyproject.toml",
        "uv.lock",
        ".python-version",
    )
    return sorted({r for p in patrones for r in RAIZ.glob(p) if r.is_file()})


def huella(rutas: list[Path]) -> str:
    h = hashlib.sha256()
    for r in rutas:
        h.update(str(r.relative_to(RAIZ)).encode() + b"\0" + r.read_bytes() + b"\0")
    return h.hexdigest()[:16]


def estado_git(raiz: Path = RAIZ) -> dict:
    """Commit actual y si había cambios sin confirmar; vacío si no hay repositorio."""

    def git(*args):
        return subprocess.run(
            ["git", "-C", str(raiz), *args], capture_output=True, text=True, check=True
        ).stdout.strip()

    try:
        return {"commit": git("rev-parse", "HEAD"), "sucio": bool(git("status", "--porcelain"))}
    except (OSError, subprocess.CalledProcessError):
        return {}


class Corrida:
    def __init__(
        self,
        nombre: str,
        paradigma: str,
        dataset: str,
        config: dict,
        raiz: Path = DIR_EXPERIMENTOS,
    ):
        inicio = datetime.now()
        self.run_id = f"{inicio:%Y%m%d-%H%M%S}-{nombre}"
        self.paradigma, self.dataset, self.raiz = paradigma, dataset, raiz
        self.fecha = inicio.isoformat(timespec="seconds")
        self.semilla = config.get("semilla")
        estado = estado_git()  # antes de crear archivos, para no marcarse a sí misma
        self.dir = raiz / self.run_id
        self.dir.mkdir(parents=True, exist_ok=False)
        archivos = archivos_de_codigo()
        # Solo el código Python y las dependencias definen la huella de ejecución
        self.sha_codigo = huella([r for r in archivos if r.suffix == ".py" and "src" in r.parts])
        self.sha_lock = huella([RAIZ / "uv.lock"])
        with tarfile.open(self.dir / "codigo.tar.gz", "w:gz") as tar:
            for r in archivos:
                tar.add(r, arcname=str(r.relative_to(RAIZ)))
        self.guardar_json(
            "config.json",
            {
                "run_id": self.run_id,
                "paradigma": paradigma,
                "dataset": dataset,
                "comando": " ".join(["pan-estilo", *sys.argv[1:]]),
                "config": config,
                "sha_codigo": self.sha_codigo,
                "sha_lock": self.sha_lock,
                "git": estado,
                "python": platform.python_version(),
                "plataforma": platform.platform(),
                "versiones": {p: version(p) for p in PAQUETES},
            },
        )

    def guardar_json(self, nombre: str, contenido) -> None:
        (self.dir / nombre).write_text(
            json.dumps(contenido, indent=2, ensure_ascii=False, default=str), encoding="utf-8"
        )

    def registrar(self, filas: list[dict]) -> None:
        """Añade resultados al registro común. Se llama una sola vez, al terminar."""
        comun = {
            "run_id": self.run_id,
            "fecha": self.fecha,
            "dataset": self.dataset,
            "paradigma": self.paradigma,
            "semilla": self.semilla,
            "sha_codigo": self.sha_codigo,
            "sha_lock": self.sha_lock,
        }
        tabla = pd.DataFrame([{**comun, **f} for f in filas])
        tabla.reindex(columns=COLUMNAS).to_csv(self.dir / "resultados.csv", index=False)
        anexar(tabla, self.raiz / "registro.csv")


def anexar(tabla: pd.DataFrame, ruta: Path) -> None:
    desconocidas = set(tabla.columns) - set(COLUMNAS)
    if desconocidas:
        raise ValueError(f"Columnas fuera del esquema del registro: {desconocidas}")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tabla.reindex(columns=COLUMNAS).to_csv(ruta, mode="a", header=not ruta.exists(), index=False)


def leer_registro(raiz: Path = DIR_EXPERIMENTOS) -> pd.DataFrame:
    ruta = raiz / "registro.csv"
    if not ruta.exists():
        return pd.DataFrame(columns=COLUMNAS)
    return pd.read_csv(ruta)


def importar_anteriores(salidas: Path, raiz: Path = DIR_EXPERIMENTOS) -> int:
    """Copia al registro las tres corridas hechas antes de existir el seguimiento."""
    if (leer_registro(raiz).run_id.astype(str).str.startswith("retro-")).any():
        return 0
    nota = "importada; el código no se capturó al ejecutarla"
    filas = []

    t = pd.read_csv(salidas / "metricas.csv")
    for f in t.itertuples():
        sup = f.metodo == "supervisado_combinado"
        filas.append(
            dict(
                run_id="retro-evaluar",
                paradigma="supervisado" if sup else "no_supervisado",
                particion="validation",
                nivel=f.nivel,
                metodo=f"{f.metodo}|{f.regla}",
                valor=f.f1_macro,
                ic95_inf=f.ic95_inf,
                ic95_sup=f.ic95_sup,
                precision=f.precision_cambio,
                recall=f.recall_cambio,
            )
        )
    t = pd.read_csv(salidas / "propuesta" / "resumen.csv")
    for f in t[t.sistema.str.startswith("propuesta")].itertuples():
        inf, sup = (float(x) for x in f.ic95.strip("[]").split(","))
        filas.append(
            dict(
                run_id="retro-propuesta",
                paradigma="no_supervisado",
                particion="validation",
                nivel=f.nivel,
                metodo=f"{f.sistema}: {f.variante}|{f.regla}",
                valor=f.f1_macro,
                ic95_inf=inf,
                ic95_sup=sup,
            )
        )
    t = pd.read_csv(salidas / "propuesta_v2" / "resumen_reserva.csv")
    for f in t.itertuples():
        sup = f.sistema == "supervisado"
        filas.append(
            dict(
                run_id="retro-propuesta-v2",
                paradigma="supervisado" if sup else "no_supervisado",
                particion="train[7000:9250]",
                nivel=f.nivel,
                metodo=f"{f.sistema}: {f.variante}",
                valor=f.f1_macro,
                precision=f.precision_cambio,
                recall=f.recall_cambio,
            )
        )
    tabla = pd.DataFrame(filas).assign(dataset="pan26", metrica="f1_macro", semilla=42, notas=nota)
    anexar(tabla, raiz / "registro.csv")
    return len(tabla)
