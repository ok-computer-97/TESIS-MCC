"""BETO sin ajustar como rasgo añadido (enmienda 4 de 03_metodo_evaluado_y_enmiendas.md).

El cálculo de las representaciones (`incrustar_conjunto`) y la evaluación (`mejorar_beto`) se
ejecutan en procesos distintos: torch solo se importa en el primero.
"""

import hashlib
import json
import time
from importlib.metadata import version
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from .config import DIR_CACHE, RAIZ, Parametros
from .es_propuesta import (
    DESARROLLO,
    DIR_CORPUS,
    GRUPOS,
    entrenar,
    evaluar_cv,
    preparar,
    ruta_receta,
)
from .pan10_experimento import MEJORA_MINIMA
from .pan11_datos import leer_documento
from .pan11_rasgos import _PALABRA, BLOQUE, _indicadora
from .registro import DIR_EXPERIMENTOS, Corrida
from .reportes import _tabla_md

REVISION = "35695e6a39cb1254b606e9d72d89dd53fb1e384d"
DIR_MODELO = RAIZ / "data" / "hf" / f"beto-{REVISION}"
SHA256_PESOS = "219f060c4b70d132a8085340e95bbb33ddd7a47389230c9768d3980f2dbd7818"
MAX_PIEZAS = 128
LOTE = 32
HILOS = 5  # núcleos de rendimiento


def bloques(texto: str) -> list[str]:
    """Los mismos bloques de palabras que forman las ventanas (`rasgos_nuevos`)."""
    encontradas = list(_PALABRA.finditer(texto))
    inicios = [encontradas[i].start() for i in range(0, len(encontradas), BLOQUE)]
    if not inicios:
        return []
    return [texto[a:b] for a, b in zip(inicios, [*inicios[1:], len(texto)])]


def distancia_de_ventanas(vectores: np.ndarray, base: int) -> np.ndarray:
    """Distancia coseno entre cada ventana (media de sus bloques) y el documento."""
    if not len(vectores):
        return np.zeros(0, dtype=np.float32)
    m, _ = _indicadora(len(vectores), base // BLOQUE)
    ventanas = np.asarray(m @ vectores.astype(np.float64))
    documento = vectores.astype(np.float64).sum(axis=0)
    norma = np.linalg.norm(ventanas, axis=1) * np.linalg.norm(documento)
    coseno = np.divide(ventanas @ documento, norma, out=np.ones(len(ventanas)), where=norma > 0)
    return (1 - coseno).astype(np.float32)


def _cargar():
    import torch
    from transformers import AutoTokenizer, BertModel

    pesos = DIR_MODELO / "model.safetensors"
    if hashlib.sha256(pesos.read_bytes()).hexdigest() != SHA256_PESOS:
        raise SystemExit(f"{pesos} no coincide con la suma registrada")
    torch.set_num_threads(HILOS)
    torch.use_deterministic_algorithms(True)
    piezas = AutoTokenizer.from_pretrained(DIR_MODELO, local_files_only=True)
    modelo = BertModel.from_pretrained(
        DIR_MODELO, local_files_only=True, use_safetensors=True, add_pooling_layer=False
    )
    return torch, piezas, modelo.eval()


def incrustar(textos: list[str], torch, piezas, modelo) -> tuple[np.ndarray, int]:
    """Un vector por texto (media de la última capa sin piezas especiales) y cuántos se recortan."""
    ids = piezas(textos, add_special_tokens=True, truncation=False)["input_ids"]
    recortados = sum(len(i) > MAX_PIEZAS for i in ids)
    orden = np.argsort([len(i) for i in ids], kind="stable")  # lotes sin relleno inútil
    salida = np.zeros((len(textos), modelo.config.hidden_size), dtype=np.float32)
    with torch.inference_mode():
        for a in range(0, len(textos), LOTE):
            lote = orden[a : a + LOTE]
            x = piezas(
                [textos[i] for i in lote],
                truncation=True,
                max_length=MAX_PIEZAS,
                padding=True,
                return_special_tokens_mask=True,
                return_tensors="pt",
            )
            propias = x["attention_mask"] * (1 - x.pop("special_tokens_mask"))
            h = modelo(**x).last_hidden_state
            media = (h * propias[:, :, None]).sum(1) / propias.sum(1, keepdim=True).clamp(min=1)
            salida[lote] = media.numpy()
    return salida, recortados


def ruta_vectores(nombre: str, variante: str) -> Path:
    marcas = [
        REVISION,
        str(MAX_PIEZAS),
        str(BLOQUE),
        version("torch"),
        version("transformers"),
        hashlib.sha256(ruta_receta(nombre).read_bytes()).hexdigest(),
    ]
    sha = hashlib.sha256("|".join(marcas).encode()).hexdigest()[:16]
    return DIR_CACHE / f"beto-{nombre}-{variante}-{sha}.joblib"


def incrustar_conjunto(nombre: str, variante: str, prueba: int = 0) -> None:
    """Calcula y guarda los vectores de todos los bloques. Con `prueba`, solo mide el tiempo."""
    receta = json.loads(ruta_receta(nombre).read_text(encoding="utf-8"))
    rutas = [
        DIR_CORPUS / nombre / d["parte"] / variante / f"{d['id']}.xml" for d in receta["documentos"]
    ]
    destino = ruta_vectores(nombre, variante)
    if destino.exists() and not prueba:
        print(f"Ya existe {destino.name}")
        return
    total = len(rutas)
    if prueba:
        rutas = rutas[:: max(total // prueba, 1)][:prueba]
    torch, piezas, modelo = _cargar()
    salida, n, recortados, inicio = {}, 0, 0, time.time()
    for i, ruta in enumerate(rutas, 1):
        doc = leer_documento(ruta)
        trozos = bloques(doc.texto())
        vectores, r = incrustar(trozos, torch, piezas, modelo)
        salida[doc.id] = vectores.astype(np.float16)
        n, recortados = n + len(trozos), recortados + r
        if i % 100 == 0:
            print(f"  {i}/{len(rutas)} ({time.time() - inicio:.0f} s)", flush=True)
    segundos = time.time() - inicio
    print(f"{n} bloques en {segundos:.0f} s ({n / segundos:.0f} por s); recortados {recortados}")
    if prueba:
        print(f"Estimación para {total} documentos: {segundos / len(rutas) * total / 60:.0f} min")
        return
    DIR_CACHE.mkdir(parents=True, exist_ok=True)
    joblib.dump({"vectores": salida, "bloques": n, "recortados": recortados}, destino)


def anadir_rasgo(docs: list[dict], nombre: str, variante: str, base: int) -> list[dict]:
    vectores = joblib.load(ruta_vectores(nombre, variante))["vectores"]  # pickle propio
    for d in docs:
        v = d["ventanas"][base]
        v["beto"] = distancia_de_ventanas(vectores[d["id"]], base)
        if len(v["beto"]) != len(v["tramos"]):
            raise ValueError(f"Ventanas distintas en {d['id']}")
    return docs


def mejorar_beto(p: Parametros, raiz: Path = DIR_EXPERIMENTOS) -> Path:
    """M0 frente a M5 (y «solo BETO», informativo) en desarrollo."""
    anterior = json.loads((raiz / DESARROLLO / "elecciones.json").read_text())["propuesta"]
    config = {k: anterior[k] for k in ("base", "multi", "clases")}
    vectores = joblib.load(ruta_vectores("desarrollo", "mismo_tema"))
    corrida = Corrida(
        "es-propuesta-beto",
        "supervisado",
        "es-tesis",
        {
            **p.__dict__,
            "desde": DESARROLLO,
            "revision_beto": REVISION,
            "sha256_pesos": SHA256_PESOS,
            "bloques": vectores["bloques"],
            "bloques_recortados": vectores["recortados"],
        },
        raiz,
    )
    docs = anadir_rasgo(
        preparar("desarrollo", "mismo_tema", p.procesos),
        "desarrollo",
        "mismo_tema",
        config["base"],
    )
    pasos, filas, resultados = [], [], {}
    for nombre, c, grupos in (
        ("M0 punto de partida", config, GRUPOS),
        ("M5 con BETO", {**config, "beto": True}, GRUPOS),
        ("solo BETO (informativo)", {**config, "beto": True}, ()),
    ):
        r = resultados[nombre] = evaluar_cv(docs, c, grupos, p)
        inf, sup = np.quantile(r["bolsa"], [0.025, 0.975])
        info = {
            "paso": nombre,
            "plagdet": r["plagdet"],
            "precision": r["precision"],
            "recall": r["recall"],
        }
        if nombre != "M0 punto de partida":
            ref = resultados["M0 punto de partida"]
            dif = np.quantile(r["bolsa"] - ref["bolsa"], [0.025, 0.975])
            info |= {
                "diferencia": r["plagdet"] - ref["plagdet"],
                "dif_inf": float(dif[0]),
                "dif_sup": float(dif[1]),
            }
            if nombre == "M5 con BETO":
                info["cumple"] = bool(info["diferencia"] >= MEJORA_MINIMA and dif[0] > 0)
        pasos.append(info)
        filas.append(
            {
                "particion": "español desarrollo, BETO (CV 5 grupos, mismo_tema)",
                "nivel": "intrinseco",
                "metodo": nombre,
                "metrica": "plagdet",
                "valor": r["plagdet"],
                "ic95_inf": float(inf),
                "ic95_sup": float(sup),
                "precision": r["precision"],
                "recall": r["recall"],
                "granularidad": r["granularidad"],
                "notas": json.dumps(r["eleccion"]),
            }
        )
        print(info, flush=True)
    if pasos[1]["cumple"]:
        e = resultados["M5 con BETO"]["eleccion"]
        joblib.dump(entrenar(docs, e, GRUPOS, p.semilla), corrida.dir / "modelo_propuesta.joblib")
        corrida.guardar_json("elecciones.json", {"propuesta": e})
    corrida.registrar(filas)
    pd.DataFrame(pasos).to_csv(corrida.dir / "pasos.csv", index=False)
    texto = [
        "# BETO sin ajustar (desarrollo)",
        "Reglas en la enmienda 4 de `03_metodo_evaluado_y_enmiendas.md`. Cifras de desarrollo, no "
        "de prueba.",
        _tabla_md(pd.DataFrame(pasos).fillna("")),
    ]
    (corrida.dir / "reporte.md").write_text("\n\n".join(texto) + "\n", encoding="utf-8")
    return corrida.dir
