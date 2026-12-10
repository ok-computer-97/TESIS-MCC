"""Documentos en español con fragmentos de otras tesis insertados (reglas en
02_corpus_tesis_espanol.md)."""

import csv
import hashlib
import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import quoteattr

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from spacy.lang.en.stop_words import STOP_WORDS as VACIAS_EN
from spacy.lang.es.stop_words import STOP_WORDS as VACIAS_ES

from .config import RAIZ
from .es_cosecha import DESTINO
from .es_limpieza import filtrar_parrafo

BASE = DESTINO.parent
DIR_CORPUS = BASE / "corpus"
RUTA_RECETA = RAIZ / "referencias" / "es_receta.json"
PARTES = ("adaptacion", "prueba")
VARIANTES = ("mismo_tema", "otro_tema")
ANFITRIONAS = 300  # por parte
PALABRAS_DOC = (3000, 15000)
CATEGORIAS = {"corto": (50, 150), "medio": (150, 1150), "largo": (1150, 3000)}
PROPORCIONES = (0.35, 0.38, 0.27)
MAX_CASOS = 5
HOLGURA = 50  # palabras que un caso corto puede exceder su objetivo, sumadas en el documento
_FIN_ORACION = re.compile(r"(?:(?<=[.?!])|(?<=[.?!][\"”»)]))\s+(?=[A-ZÁÉÍÓÚÑ¿¡\"“«(\[])")


@dataclass(frozen=True)
class Tesis:
    clave: str
    area: str  # OCDE a dos niveles
    licencia: str
    parrafos: list[str]

    @property
    def palabras(self) -> int:
        return sum(len(p.split()) for p in self.parrafos)


def en_ingles(p: str) -> bool:
    w = re.findall(r"[a-záéíóúñü]+", p.lower())
    ingles = sum(t in VACIAS_EN - VACIAS_ES for t in w)
    return ingles > 0.15 * len(w) and ingles > sum(t in VACIAS_ES - VACIAS_EN for t in w)


def _huella_parrafo(p: str) -> str:
    return re.sub(r"\W+", "", p.lower())


def depurar(crudas: dict[str, list[str]]) -> tuple[dict[str, list[str]], Counter]:
    """Enmienda 1 de 02_corpus_tesis_espanol.md sobre los párrafos ya extraídos de cada tesis."""
    cuenta, sin_ingles, tesis_en_ingles = Counter(), {}, set()
    for clave, parrafos in crudas.items():
        validos = [q for q in map(filtrar_parrafo, parrafos) if q]
        espanol = [q for q in validos if not en_ingles(q)]
        cuenta["parrafos"] += len(parrafos)
        cuenta["formato"] += len(parrafos) - len(validos)
        cuenta["ingles"] += len(validos) - len(espanol)
        if len(espanol) < 0.5 * len(validos):
            tesis_en_ingles.add(clave)
        sin_ingles[clave] = espanol
    veces = Counter(_huella_parrafo(p) for v in sin_ingles.values() for p in v)
    salida = {}
    for clave, parrafos in sin_ingles.items():
        unicos = [p for p in parrafos if veces[_huella_parrafo(p)] == 1]
        cuenta["repetidos"] += len(parrafos) - len(unicos)
        if clave in tesis_en_ingles:
            cuenta["tesis_en_ingles"] += 1
        elif sum(len(p.split()) for p in unicos) < PALABRAS_DOC[0]:
            cuenta["tesis_cortas"] += 1
        else:
            salida[clave] = unicos
    return salida, cuenta


def descargadas(registro: Path) -> dict[str, dict]:
    with registro.open(encoding="utf-8") as f:
        return {x["clave"]: x for x in csv.DictReader(f) if x["estado"] == "ok"}


def cargar_tesis(
    base: Path = BASE, registro: str = "descargas.csv", excluir: str = ""
) -> tuple[list[Tesis], Counter]:
    """Tesis de un registro de descargas, sin las que figuren en el registro `excluir`.

    La depuración de repetidos actúa solo entre las tesis cargadas.
    """
    filas = descargadas(base / registro)
    if excluir:
        filas = {k: v for k, v in filas.items() if k not in descargadas(base / excluir)}
    crudas = {
        k: json.loads((base / "texto" / f"{k}.json").read_text(encoding="utf-8"))
        for k in sorted(filas)
    }
    limpias, cuenta = depurar(crudas)
    cuenta["tesis_sin_area"] = sum(x["area"] == "sin" for x in filas.values())
    tesis = [
        Tesis(k, filas[k]["area"], filas[k]["licencia"], p)
        for k, p in limpias.items()
        if filas[k]["area"] != "sin"
    ]
    return tesis, cuenta


def repartir(
    tesis: list[Tesis], azar: np.random.Generator, anfitrionas: int = ANFITRIONAS
) -> dict[str, tuple[list[Tesis], list[Tesis]]]:
    """Por parte: (anfitrionas, donantes), proporcionales por área."""
    orden = azar.permutation(len(tesis))
    lista = sorted(zip(tesis, orden), key=lambda x: (x[0].area, x[1]))
    partes = {}
    for i, parte in enumerate(PARTES):
        grupo = [t for t, _ in lista[i::2]]
        if len(grupo) <= anfitrionas:
            raise ValueError(f"{parte}: {len(grupo)} tesis no dejan donantes")
        elegidas = set(np.linspace(0, len(grupo) - 1, anfitrionas).round().astype(int).tolist())
        partes[parte] = (
            [t for j, t in enumerate(grupo) if j in elegidas],
            [t for j, t in enumerate(grupo) if j not in elegidas],
        )
    return partes


def tramo(t: Tesis, azar: np.random.Generator) -> tuple[int, int]:
    """Párrafos [a, b) de la anfitriona que forman el documento."""
    largos = [len(p.split()) for p in t.parrafos]
    objetivo = int(azar.integers(PALABRAS_DOC[0], PALABRAS_DOC[1] + 1))
    resto = np.cumsum(largos[::-1])[::-1]
    posibles = np.flatnonzero(resto >= objetivo)
    if not len(posibles):
        return 0, len(largos)
    a = b = int(azar.choice(posibles))
    total = 0
    while b < len(largos) and total < objetivo:
        if total >= PALABRAS_DOC[0] and total + largos[b] > PALABRAS_DOC[1]:
            break
        total += largos[b]
        b += 1
    return a, b


def sortear_casos(palabras: int, parrafos: int, azar: np.random.Generator) -> list[dict]:
    """Posición (frontera entre párrafos), categoría y longitud objetivo de cada caso."""
    nombres = list(CATEGORIAS)
    while True:
        n = int(azar.integers(1, min(MAX_CASOS, parrafos + 1) + 1))
        categorias = [nombres[i] for i in azar.choice(len(nombres), n, p=PROPORCIONES)]
        objetivos = [int(azar.integers(CATEGORIAS[c][0], CATEGORIAS[c][1] + 1)) for c in categorias]
        if sum(objetivos) <= 2 * palabras / 3 - HOLGURA:
            break
    posiciones = sorted(azar.choice(parrafos + 1, n, replace=False).tolist())
    return [
        {"posicion": p, "categoria": c, "objetivo": o}
        for p, c, o in zip(posiciones, categorias, objetivos)
    ]


class Donante:
    """Oraciones de una tesis y cuáles ya se usaron."""

    def __init__(self, tesis: Tesis):
        self.tesis = tesis
        self.oraciones = [
            (i, o) for i, p in enumerate(tesis.parrafos) for o in _FIN_ORACION.split(p)
        ]
        self.largos = [len(o.split()) for _, o in self.oraciones]
        self.usadas = np.zeros(len(self.oraciones), dtype=bool)

    def pasaje(
        self, categoria: str, objetivo: int, azar: np.random.Generator
    ) -> tuple[int, int] | None:
        """Oraciones libres consecutivas [a, b) con la longitud pedida; None si no hay."""
        minimo = CATEGORIAS[categoria][0]
        inferior = max(minimo, math.ceil(0.8 * objetivo))
        superior = max(objetivo, math.ceil(1.2 * minimo))
        for a in azar.permutation(len(self.oraciones)).tolist():
            total, b = 0, a
            while (
                b < len(self.oraciones)
                and not self.usadas[b]
                and total + self.largos[b] <= superior
                and total < objetivo
            ):
                total += self.largos[b]
                b += 1
            if total >= inferior:
                self.usadas[a:b] = True
                return a, b
        return None

    def texto(self, a: int, b: int) -> str:
        parrafos: dict[int, list[str]] = {}
        for i, o in self.oraciones[a:b]:
            parrafos.setdefault(i, []).append(o)
        return "\n\n".join(" ".join(v) for v in parrafos.values())


def ensamblar(
    parrafos: list[str], insertos: list[tuple[int, str]]
) -> tuple[str, list[tuple[int, int]]]:
    """Une anfitriona y pasajes; devuelve el texto y (inicio, longitud) de cada pasaje."""
    bloques, es_caso = [], []
    pendientes = dict(insertos)
    for i in range(len(parrafos) + 1):
        if i in pendientes:
            bloques.append(pendientes[i])
            es_caso.append(True)
        if i < len(parrafos):
            bloques.append(parrafos[i])
            es_caso.append(False)
    desfases, inicio = [], 0
    for b, caso in zip(bloques, es_caso):
        if caso:
            desfases.append((inicio, len(b)))
        inicio += len(b) + 2
    return "\n\n".join(bloques), desfases


def ordenar_donantes(
    anfitriona: Tesis,
    donantes: list[Tesis],
    similitud: np.ndarray,
    variante: str,
    caso: int,
    azar: np.random.Generator,
) -> list[tuple[int, bool]]:
    """Índices de donantes a probar, en orden, y si son de reserva (solo área de un nivel)."""
    nivel1 = anfitriona.area[0]
    if variante == "otro_tema":
        otras = [i for i, d in enumerate(donantes) if d.area[0] != nivel1]
        return [(i, False) for i in azar.permutation(otras).tolist()]
    por_parecido = np.argsort(-similitud, kind="stable").tolist()
    misma = [i for i in por_parecido if donantes[i].area == anfitriona.area]
    if misma:
        k = caso % len(misma)
        misma = misma[k:] + misma[:k]
    reserva = [
        i
        for i in por_parecido
        if donantes[i].area[0] == nivel1 and donantes[i].area != anfitriona.area
    ]
    return [(i, False) for i in misma] + [(i, True) for i in reserva]


def _xml(nombre: str, anfitriona: str, casos: list[dict]) -> str:
    lineas = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f"<document reference={quoteattr(nombre + '.txt')}>",
        f'<feature name="about" authors={quoteattr(anfitriona)} lang="es"/>',
    ]
    lineas += [
        f'<feature name="plagiarism" type="artificial" this_offset="{c["inicio"]}" '
        f'this_length="{c["longitud"]}" source_reference={quoteattr(c["donante"])}/>'
        for c in casos
    ]
    return "\n".join(lineas + ["</document>"]) + "\n"


def construir(
    tesis: list[Tesis],
    destino: Path = DIR_CORPUS,
    semilla: int = 42,
    anfitrionas: int = ANFITRIONAS,
    partes: dict[str, tuple[list[Tesis], list[Tesis]]] | None = None,
    desfase: int = 0,
) -> dict:
    """Escribe las dos variantes de cada parte y devuelve la receta (sin texto).

    `partes` (nombre -> anfitrionas y donantes) sustituye al reparto en adaptación y prueba.
    """
    azar = np.random.default_rng(semilla)
    if partes is None:
        partes = repartir(tesis, azar, anfitrionas)
    anteriores = 0
    receta = {"semilla": semilla, "documentos": [], "licencias": {}, "reservas": 0}
    for n_parte, (parte, (hospedan, donan)) in enumerate(partes.items()):
        plan = []
        for j, t in enumerate(hospedan):
            a, b = tramo(t, azar)
            palabras = sum(len(p.split()) for p in t.parrafos[a:b])
            casos = sortear_casos(palabras, b - a, azar) if (j + desfase) % 2 == 0 else []
            plan.append((t, a, b, casos))
        vectores = TfidfVectorizer(sublinear_tf=True, stop_words=sorted(VACIAS_ES), min_df=2)
        matriz = vectores.fit_transform(
            [" ".join(t.parrafos[a:b]) for t, a, b, _ in plan]
            + [" ".join(d.parrafos) for d in donan]
        )
        similitudes = (matriz[: len(plan)] @ matriz[len(plan) :].T).toarray()
        # La numeración no revela el área ni si hay inserciones
        numeros = azar.permutation(len(plan)) + anteriores + 1
        anteriores += len(plan)
        registros = {}
        for n_variante, variante in enumerate(VARIANTES):
            sorteo = np.random.default_rng([semilla, n_parte, n_variante])
            donantes = [Donante(d) for d in donan]
            carpeta = destino / parte / variante
            carpeta.mkdir(parents=True, exist_ok=True)
            for j, (t, a, b, casos) in enumerate(plan):
                nombre = f"suspicious-document{numeros[j]:05d}"
                insertos, usados = [], []
                for k, caso in enumerate(casos):
                    orden = ordenar_donantes(t, donan, similitudes[j], variante, k, sorteo)
                    # Una tesis nunca es donante de sí misma
                    orden = [(i, r) for i, r in orden if donan[i].clave != t.clave]
                    for i, es_reserva in orden:  # noqa: B007 (se usa tras el bucle)
                        encontrado = donantes[i].pasaje(caso["categoria"], caso["objetivo"], sorteo)
                        if encontrado:
                            break
                    else:
                        raise RuntimeError(f"Sin donante para {nombre} ({variante})")
                    receta["reservas"] += es_reserva
                    insertos.append((caso["posicion"], donantes[i].texto(*encontrado)))
                    usados.append(
                        {
                            **caso,
                            "donante": donan[i].clave,
                            "oraciones": list(encontrado),
                            "reserva": es_reserva,
                        }
                    )
                    receta["licencias"][donan[i].clave] = donan[i].licencia
                texto, desfases = ensamblar(t.parrafos[a:b], insertos)
                for u, (inicio, longitud), (_, pasaje) in zip(usados, desfases, insertos):
                    u.update(inicio=inicio, longitud=longitud, palabras=len(pasaje.split()))
                (carpeta / f"{nombre}.txt").write_bytes(texto.encode("utf-8"))
                (carpeta / f"{nombre}.xml").write_text(
                    _xml(nombre, t.clave, usados), encoding="utf-8"
                )
                registro = registros.setdefault(
                    j,
                    {
                        "id": nombre,
                        "parte": parte,
                        "anfitriona": t.clave,
                        "area": t.area,
                        "tramo": [a, b],
                        "palabras": sum(len(p.split()) for p in t.parrafos[a:b]),
                        "variantes": {},
                    },
                )
                registro["variantes"][variante] = {
                    "sha256": hashlib.sha256(texto.encode("utf-8")).hexdigest(),
                    "casos": usados,
                }
                receta["licencias"][t.clave] = t.licencia
        receta["documentos"] += sorted(registros.values(), key=lambda r: r["id"])
    return receta


def resumen(receta: dict) -> dict:
    """Cifras efectivas por parte y variante."""
    salida = {}
    for parte in dict.fromkeys(d["parte"] for d in receta["documentos"]):
        docs = [d for d in receta["documentos"] if d["parte"] == parte]
        for variante in VARIANTES:
            casos = [c for d in docs for c in d["variantes"][variante]["casos"]]
            fracciones = [
                sum(c["palabras"] for c in v) / (d["palabras"] + sum(c["palabras"] for c in v))
                for d in docs
                if (v := d["variantes"][variante]["casos"])
            ]
            salida[f"{parte}/{variante}"] = {
                "documentos": len(docs),
                "con_inserciones": len(fracciones),
                "casos": dict(Counter(c["categoria"] for c in casos)),
                "reservas": sum(c["reserva"] for c in casos),
                "donantes_usados": len({c["donante"] for c in casos}),
                "fraccion_media": round(float(np.mean(fracciones)), 3),
                "fraccion_max": round(max(fracciones), 3),
            }
    return salida


def construir_corpus() -> dict:
    """Construye el conjunto completo; no sobrescribe uno existente."""
    if DIR_CORPUS.exists():
        raise SystemExit(f"{DIR_CORPUS} ya existe: bórralo a propósito para reconstruir")
    tesis, cuenta = cargar_tesis()
    receta = construir(tesis)
    receta["depuracion"] = {**cuenta, "tesis_utiles": len(tesis)}
    RUTA_RECETA.write_text(json.dumps(receta, indent=1, ensure_ascii=False), encoding="utf-8")
    return {"depuracion": receta["depuracion"], **resumen(receta)}
