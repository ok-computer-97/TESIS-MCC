"""Control de procedencia C7b (enmienda 5 de 03_metodo_evaluado_y_enmiendas.md): tesis de autores
con dos tesis.

Descarga las dos tesis de hasta 150 autores con las reglas de 02_corpus_tesis_espanol.md. El
registro va aparte
(`descargas_control.csv`) para no alterar `descargas.csv`, del que dependen las particiones ya
usadas. Los nombres de autor solo se usan aquí para emparejar; no se guardan.
"""

import csv
import gzip
import hashlib
import json
import re
from collections import defaultdict
from multiprocessing import get_context
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from .config import DIR_CACHE, Parametros
from .es_construccion import (
    VACIAS_ES,
    Donante,
    Tesis,
    _xml,
    cargar_tesis,
    ensamblar,
    sortear_casos,
    tramo,
)
from .es_cosecha import DESTINO, REPOSITORIOS
from .es_descarga import anio, area, clave, cumple, descargar_pdf, preparar_texto
from .es_experimento import detectar
from .es_propuesta import probabilidades, ruta_receta, sin_texto_visto
from .es_rasgos import activar, rasgos_documento
from .pan11_datos import leer_documento
from .pan11_medidas import conteos_documento, medidas_de_conteos
from .pan11_sistemas import conteos
from .registro import DIR_EXPERIMENTOS, Corrida
from .reportes import _tabla_md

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
                    {
                        "clave": clave(r),
                        "pareja": pareja,
                        "repositorio": r["repositorio"],
                        "area": area(r),
                        "anio": anio(r),
                        "licencia": licencia,
                        "oai": r["oai"],
                        "estado": estado,
                        "palabras": palabras,
                    }
                )
                f.flush()
            if (k + 1) % 10 == 0:
                print(f"  {k + 1}/{len(lista)} autores", flush=True)
    print("Listo", flush=True)


# ---------------------------------------------------------------- construcción de los controles

DIR_CONTROL = DESTINO.parent / "corpus_control"
MEJORAS = "20261129-121922-es-propuesta-mejoras"
FINAL = "20261129-151648-es-propuesta-final"


def _escribir(carpeta: Path, nombre: str, anfitriona: str, texto: str, casos: list[dict]) -> str:
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / f"{nombre}.txt").write_bytes(texto.encode("utf-8"))
    (carpeta / f"{nombre}.xml").write_text(_xml(nombre, anfitriona, casos), encoding="utf-8")
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def tesis_de_prueba() -> tuple[dict[str, Tesis], dict]:
    """Las tesis de la prueba nueva, cargadas igual que en `es_propuesta.construir_v2`."""
    tesis, _ = cargar_tesis(excluir="descargas_v1.csv")
    vistas, _ = cargar_tesis(registro="descargas_v1.csv")
    tesis, _ = sin_texto_visto(tesis, vistas)
    receta = json.loads(ruta_receta("prueba_nueva").read_text(encoding="utf-8"))
    return {t.clave: t for t in tesis}, receta


def reconstruir(t: dict[str, Tesis], d: dict, variante: str) -> tuple[str, list]:
    """Texto de un documento de la prueba a partir de la receta (para verificar las huellas)."""
    a, b = d["tramo"]
    casos = d["variantes"][variante]["casos"]
    insertos = [(c["posicion"], Donante(t[c["donante"]]).texto(*c["oraciones"])) for c in casos]
    return ensamblar(t[d["anfitriona"]].parrafos[a:b], insertos)


def similitud_prueba(t: dict[str, Tesis], receta: dict) -> pd.DataFrame:
    """Similitud TF-IDF anfitriona-donante de cada caso, con el ajuste de `construir` (C5)."""
    hosts = [(d, t[d["anfitriona"]]) for d in receta["documentos"]]
    donantes = sorted(
        {
            c["donante"]
            for d in receta["documentos"]
            for v in d["variantes"].values()
            for c in v["casos"]
        }
        | (set(t) - {d["anfitriona"] for d in receta["documentos"]})
    )
    vec = TfidfVectorizer(sublinear_tf=True, stop_words=sorted(VACIAS_ES), min_df=2)
    m = vec.fit_transform(
        [" ".join(h.parrafos[slice(*d["tramo"])]) for d, h in hosts]
        + [" ".join(t[k].parrafos) for k in donantes]
    )
    fila_donante = {k: len(hosts) + i for i, k in enumerate(donantes)}
    filas = []
    for j, (d, _) in enumerate(hosts):
        for variante, v in d["variantes"].items():
            for c in v["casos"]:
                sim = float((m[j] @ m[fila_donante[c["donante"]]].T).toarray()[0, 0])
                filas.append({"variante": variante, "documento": d["id"], "similitud": sim})
    return pd.DataFrame(filas)


def construir_mismo_documento(semilla: int = 42) -> dict:
    """C7a: mismas anfitrionas, posiciones y longitudes; el pasaje sale de la propia tesis."""
    destino = DIR_CONTROL / "mismo_documento"
    if destino.exists():
        raise SystemExit(f"{destino} ya existe: bórralo a propósito para reconstruir")
    t, receta = tesis_de_prueba()
    for d in receta["documentos"]:  # la carga reproduce exactamente la prueba
        for variante, v in d["variantes"].items():
            texto, _ = reconstruir(t, d, variante)
            if hashlib.sha256(texto.encode("utf-8")).hexdigest() != v["sha256"]:
                raise SystemExit(f"No se reproduce {d['id']} ({variante})")
    salida = {"semilla": semilla, "documentos": [], "excluidos": []}
    for j, d in enumerate(receta["documentos"]):
        casos = d["variantes"]["mismo_tema"]["casos"]
        if not casos:
            continue
        h = t[d["anfitriona"]]
        a, b = d["tramo"]
        # Antes y después del tramo por separado: un pasaje nunca cruza el hueco
        partes = [
            (lado, Donante(Tesis(h.clave, h.area, h.licencia, ps)))
            for lado, ps in (("antes", h.parrafos[:a]), ("despues", h.parrafos[b:]))
            if ps
        ]
        azar = np.random.default_rng([semilla, 7, j])
        insertos, usados = [], []
        for c in casos:
            encontrado = None
            for k in azar.permutation(len(partes)).tolist():
                if encontrado := partes[k][1].pasaje(c["categoria"], c["objetivo"], azar):
                    break
            if not encontrado:
                break
            insertos.append((c["posicion"], partes[k][1].texto(*encontrado)))
            usados.append(
                {k2: c[k2] for k2 in ("posicion", "categoria", "objetivo")}
                | {"donante": h.clave, "parte_fuera": partes[k][0], "oraciones": list(encontrado)}
            )
        if len(usados) < len(casos):
            salida["excluidos"].append(d["id"])
            continue
        texto, desfases = ensamblar(h.parrafos[a:b], insertos)
        for u, (inicio, longitud), (_, pasaje) in zip(usados, desfases, insertos):
            u.update(inicio=inicio, longitud=longitud, palabras=len(pasaje.split()))
        sha = _escribir(destino, d["id"], h.clave, texto, usados)
        salida["documentos"].append(
            {"id": d["id"], "anfitriona": h.clave, "sha256": sha, "casos": usados}
        )
    ruta_receta("control_mismo_documento").write_text(
        json.dumps(salida, indent=1, ensure_ascii=False), encoding="utf-8"
    )
    similitud_prueba(t, receta).to_csv(DIR_CONTROL / "similitud_prueba.csv", index=False)
    return {"documentos": len(salida["documentos"]), "excluidos": len(salida["excluidos"])}


def construir_mismo_autor(semilla: int = 42) -> dict:
    """C7b: anfitriona de un autor con inserciones de su otra tesis o de otro autor."""
    destino = DIR_CONTROL / "mismo_autor"
    if destino.exists():
        raise SystemExit(f"{destino} ya existe: bórralo a propósito para reconstruir")
    with REGISTRO.open(encoding="utf-8") as f:
        pareja_de = {x["clave"]: x["pareja"] for x in csv.DictReader(f)}
    tesis, cuenta = cargar_tesis(registro=REGISTRO.name)
    por_pareja = defaultdict(list)
    for x in tesis:
        por_pareja[pareja_de[x.clave]].append(x)
    completas = {
        k: sorted(v, key=lambda x: x.clave) for k, v in sorted(por_pareja.items()) if len(v) == 2
    }
    todas = [x for v in completas.values() for x in v]
    vec = TfidfVectorizer(sublinear_tf=True, stop_words=sorted(VACIAS_ES), min_df=2)
    m = vec.fit_transform([" ".join(x.parrafos) for x in todas])
    fila = {x.clave: i for i, x in enumerate(todas)}
    azar = np.random.default_rng(semilla)
    salida = {"semilla": semilla, "depuracion": dict(cuenta), "documentos": [], "excluidos": []}
    for n, (pareja, (x0, x1)) in enumerate(completas.items(), start=1):
        anfitriona, propia = (x0, x1) if azar.random() < 0.5 else (x1, x0)
        a, b = tramo(anfitriona, azar)
        palabras = sum(len(p.split()) for p in anfitriona.parrafos[a:b])
        casos = sortear_casos(palabras, b - a, azar)
        # Otro autor: la tesis más parecida a la anfitriona, primero de su misma área
        otras = [x for x in todas if pareja_de[x.clave] != pareja]
        sim = (m[fila[anfitriona.clave]] @ m[[fila[x.clave] for x in otras]].T).toarray()[0]
        orden = sorted(
            range(len(otras)),
            key=lambda i: (
                otras[i].area != anfitriona.area,
                otras[i].area[0] != anfitriona.area[0],
                -sim[i],
            ),
        )
        ajena = otras[orden[0]]
        nombre = f"suspicious-document{n:05d}"
        registro = {
            "id": nombre,
            "pareja": pareja,
            "anfitriona": anfitriona.clave,
            "area": anfitriona.area,
            "tramo": [a, b],
            "palabras": palabras,
            "variantes": {},
        }
        ok = True
        for variante, donante in (
            ("mismo_autor", propia),
            ("otro_autor", ajena),
            ("ninguna", None),
        ):
            sorteo = np.random.default_rng([semilla, n, len(variante)])
            insertos, usados = [], []
            if donante is not None:
                fuente = Donante(donante)
                for c in casos:
                    encontrado = fuente.pasaje(c["categoria"], c["objetivo"], sorteo)
                    if not encontrado:
                        ok = False
                        break
                    insertos.append((c["posicion"], fuente.texto(*encontrado)))
                    usados.append({**c, "donante": donante.clave, "oraciones": list(encontrado)})
            if not ok:
                break
            texto, desfases = ensamblar(anfitriona.parrafos[a:b], insertos)
            for u, (inicio, longitud), (_, pasaje) in zip(usados, desfases, insertos):
                u.update(inicio=inicio, longitud=longitud, palabras=len(pasaje.split()))
            sim_d = (
                float((m[fila[anfitriona.clave]] @ m[fila[donante.clave]].T).toarray()[0, 0])
                if donante is not None
                else None
            )
            registro["variantes"][variante] = {
                "sha256": _escribir(destino / variante, nombre, anfitriona.clave, texto, usados),
                "casos": usados,
                "similitud_donante": sim_d,
                "misma_area": donante is not None and donante.area == anfitriona.area,
            }
        if ok:
            salida["documentos"].append(registro)
        else:
            salida["excluidos"].append(nombre)
            for variante in ("mismo_autor", "otro_autor", "ninguna"):
                for ext in (".txt", ".xml"):
                    (destino / variante / f"{nombre}{ext}").unlink(missing_ok=True)
    ruta_receta("control_mismo_autor").write_text(
        json.dumps(salida, indent=1, ensure_ascii=False), encoding="utf-8"
    )
    return {
        "parejas_completas": len(completas),
        "documentos": len(salida["documentos"]),
        "excluidos": len(salida["excluidos"]),
    }


# ---------------------------------------------------------------- evaluación


def _rasgos(carpeta: Path, procesos: int) -> list[dict]:
    rutas = sorted(carpeta.glob("*.xml"))
    sello = hashlib.sha256(
        b"".join(r.read_bytes() + r.with_suffix(".txt").read_bytes() for r in rutas)
    ).hexdigest()[:16]
    cache = DIR_CACHE / f"control-{carpeta.parent.name}-{carpeta.name}-{sello}.joblib"
    if cache.exists():
        return joblib.load(cache)
    with get_context("spawn").Pool(procesos, initializer=activar) as pool:
        salida = sorted(
            pool.imap_unordered(rasgos_documento, [leer_documento(r) for r in rutas]),
            key=lambda r: r["id"],
        )
    joblib.dump(salida, cache)
    return salida


def _modelo():
    e = json.loads((DIR_EXPERIMENTOS / MEJORAS / "elecciones.json").read_text())["propuesta"]
    return joblib.load(DIR_EXPERIMENTOS / MEJORAS / "modelo_propuesta.joblib"), e  # pickle propio


def _por_caso(docs, dets) -> tuple[np.ndarray, np.ndarray]:
    """Cobertura y si fue tocado, por caso; con el índice de documento de cada caso."""
    filas, doc = [], []
    for i, (d, det) in enumerate(zip(docs, dets, strict=True)):
        for caso in d["casos"]:
            c = conteos_documento([caso], det)
            filas.append((c[0], c[5]))
            doc.append(i)
    return np.array(filas), np.array(doc)


def _resumen(docs, dets, p: Parametros) -> tuple[dict, np.ndarray]:
    c = conteos([d["casos"] for d in docs], dets)
    m = {k: float(v) for k, v in medidas_de_conteos(c.sum(axis=0)).items()}
    casos, _ = _por_caso(docs, dets)
    marcados = np.array([bool(x) for x in dets])
    salida = {
        "documentos": len(docs),
        "casos": int(c[:, 1].sum()),
        **m,
        "cobertura_media_caso": float(casos[:, 0].mean()) if len(casos) else np.nan,
        "casos_tocados": float(casos[:, 1].mean()) if len(casos) else np.nan,
        "documentos_marcados": float(marcados.mean()),
    }
    return salida, c


def _remuestreo(n: int, p: Parametros) -> np.ndarray:
    return np.random.default_rng(p.semilla).multinomial(
        n, np.full(n, 1 / n), size=p.replicas_bootstrap
    )


def _bootstrap_marcados(dets_a, dets_b, p: Parametros) -> dict:
    """Diferencia pareada (a − b) en la proporción de documentos marcados."""
    ma = np.array([bool(x) for x in dets_a], dtype=float)
    mb = np.array([bool(x) for x in dets_b], dtype=float)
    r = _remuestreo(len(ma), p)
    inf, sup = np.quantile((r * (ma - mb)).sum(1) / len(ma), [0.025, 0.975])
    return {
        "documentos_marcados_dif": float(ma.mean() - mb.mean()),
        "documentos_marcados_inf": float(inf),
        "documentos_marcados_sup": float(sup),
    }


def _bootstrap_casos(docs_a, dets_a, docs_b, dets_b, p: Parametros) -> dict:
    """Diferencia pareada (a − b) en casos tocados, cobertura y documentos marcados,
    remuestreando documentos (las mismas réplicas para las tres medidas)."""
    ca, ia = _por_caso(docs_a, dets_a)
    cb, ib = _por_caso(docs_b, dets_b)
    r = _remuestreo(len(docs_a), p)
    salida = {}
    for j, nombre in ((1, "casos_tocados"), (0, "cobertura_media_caso")):
        va = (r[:, ia] * ca[:, j]).sum(1) / r[:, ia].sum(1)
        vb = (r[:, ib] * cb[:, j]).sum(1) / r[:, ib].sum(1)
        inf, sup = np.nanquantile(va - vb, [0.025, 0.975])
        salida |= {
            f"{nombre}_dif": float(ca[:, j].mean() - cb[:, j].mean()),
            f"{nombre}_inf": float(inf),
            f"{nombre}_sup": float(sup),
        }
    return salida | _bootstrap_marcados(dets_a, dets_b, p)


def evaluar_controles(p: Parametros) -> Path:
    corrida = Corrida(
        "es-control-procedencia",
        "supervisado",
        "es-tesis",
        {**p.__dict__, "enmienda": "5", "exploratorio": True, "modelo": MEJORAS},
    )
    modelo, e = _modelo()
    resultados, contrastes, notas = [], [], []

    # C7a frente a mismo_tema, en los mismos documentos
    from .es_propuesta import preparar

    prueba = {d["id"]: d for d in preparar("prueba_nueva", "mismo_tema", p.procesos)}
    sin = [d for d in prueba.values() if not d["casos"]]
    control = _rasgos(DIR_CONTROL / "mismo_documento", p.procesos)
    base = [prueba[d["id"]] for d in control]
    dets = {}
    for nombre, docs in (
        ("mismo_documento", control),
        ("mismo_tema (otro autor)", base),
        ("sin inserción (prueba)", sin),
    ):
        dets[nombre] = detectar(docs, probabilidades(modelo, docs, e, tuple(e["grupos"])), e)
        m, _ = _resumen(docs, dets[nombre], p)
        resultados.append({"control": "C7a", "variante": nombre, **m})
    contrastes.append(
        {
            "control": "C7a",
            "contraste": "otro autor − misma tesis",
            **_bootstrap_casos(
                base, dets["mismo_tema (otro autor)"], control, dets["mismo_documento"], p
            ),
        }
    )
    receta_a = json.loads(ruta_receta("control_mismo_documento").read_text(encoding="utf-8"))
    notas.append(
        f"C7a: {len(receta_a['documentos'])} documentos; "
        f"{len(receta_a['excluidos'])} excluidos por falta de texto fuera del tramo."
    )

    # C7b: mismo autor, otro autor y sin inserción, mismas anfitrionas
    receta_b = json.loads(ruta_receta("control_mismo_autor").read_text(encoding="utf-8"))
    docs_b, dets_b = {}, {}
    for variante in ("mismo_autor", "otro_autor", "ninguna"):
        docs_b[variante] = _rasgos(DIR_CONTROL / "mismo_autor" / variante, p.procesos)
        dets_b[variante] = detectar(
            docs_b[variante], probabilidades(modelo, docs_b[variante], e, tuple(e["grupos"])), e
        )
        m, _ = _resumen(docs_b[variante], dets_b[variante], p)
        sims = [v["variantes"][variante]["similitud_donante"] for v in receta_b["documentos"]]
        resultados.append(
            {
                "control": "C7b",
                "variante": variante,
                **m,
                "similitud_donante_media": (float(np.mean(sims)) if sims[0] is not None else None),
            }
        )
    contrastes.append(
        {
            "control": "C7b",
            "contraste": "otro autor − mismo autor",
            **_bootstrap_casos(
                docs_b["otro_autor"],
                dets_b["otro_autor"],
                docs_b["mismo_autor"],
                dets_b["mismo_autor"],
                p,
            ),
        }
    )
    contrastes.append(
        {
            "control": "C7b",
            "contraste": "mismo autor − ninguna",
            **_bootstrap_marcados(dets_b["mismo_autor"], dets_b["ninguna"], p),
        }
    )
    misma = sum(v["variantes"]["otro_autor"]["misma_area"] for v in receta_b["documentos"])
    notas.append(
        f"C7b: {len(receta_b['documentos'])} anfitrionas "
        f"({len(receta_b['excluidos'])} excluidas); donante de otro autor de la misma "
        f"área de dos niveles en {misma}."
    )

    sim = pd.read_csv(DIR_CONTROL / "similitud_prueba.csv")
    sim_t = sim.groupby("variante").similitud.agg(["mean", "median", "count"]).reset_index()
    texto = [
        "# Controles de procedencia (C7)",
        "Enmienda 5 de `03_metodo_evaluado_y_enmiendas.md`. **Exploratorio**: modelo final "
        "congelado, sin "
        "elegir nada en estos datos.",
        *notas,
    ]
    for nombre, t in (
        ("resultados", resultados),
        ("contrastes", contrastes),
        ("similitud_tfidf_prueba", sim_t),
    ):
        t = pd.DataFrame(t)
        t.to_csv(corrida.dir / f"{nombre}.csv", index=False)
        texto += [f"## {nombre}", _tabla_md(t.round(4))]
    (corrida.dir / "reporte.md").write_text("\n\n".join(texto) + "\n", encoding="utf-8")
    print(f"Listo: {corrida.dir / 'reporte.md'}", flush=True)
    return corrida.dir


if __name__ == "__main__":
    import sys

    orden = sys.argv[1] if len(sys.argv) > 1 else "descargar"
    if orden == "descargar":
        descargar_parejas()
    elif orden == "mismo_documento":
        print(construir_mismo_documento())
    elif orden == "mismo_autor":
        print(construir_mismo_autor())
    elif orden == "evaluar":
        evaluar_controles(Parametros())
