"""Pruebas del método evaluado: grupos de rasgos, particiones y pliegues por autor."""

import json

import numpy as np
import pytest

from pan_estilo.es_construccion import Tesis
from pan_estilo.es_propuesta import (
    GRUPOS,
    diferencia_con_vecina,
    entrenamiento_pliegue,
    parte_prueba,
    partes_desarrollo,
    rasgos,
    ruta_receta,
    sin_texto_visto,
)
from pan_estilo.pan10_sistemas import rasgos as rasgos_pan10
from pan_estilo.pan11_rasgos import NOMBRES, TAMANOS


def _doc():
    azar = np.random.default_rng(0)
    ventanas = {}
    for tam, n in zip(TAMANOS, (40, 20, 8)):
        inicios = np.linspace(0, 1000, n).astype(int)
        ventanas[tam] = {
            "tramos": np.column_stack([inicios, inicios + tam]),
            "x": azar.random((n, len(NOMBRES))).astype(np.float32),
            "clases": azar.random((n, 5)).astype(np.float32),
            "estilo": azar.random((n, 8)).astype(np.float32),
            "palabras": azar.random((n, 1)).astype(np.float32),
        }
    return {"ventanas": ventanas}


def test_todos_los_grupos_equivalen_al_diseno_anterior():
    d = _doc()
    for multi in (False, True):
        for clases in (False, True):
            c = {"base": 400, "multi": multi, "clases": clases}
            marcas = [m for m, si in (("multi", multi), ("clases", clases)) if si]
            esperado = rasgos_pan10(d, 400, (*marcas, "estilo", "palabras"))
            assert np.array_equal(rasgos(d, c, GRUPOS), esperado)


def test_quitar_un_grupo_quita_solo_sus_columnas():
    d, c = _doc(), {"base": 400, "multi": False, "clases": False}
    completo = rasgos(d, c, GRUPOS).shape[1]
    sin = rasgos(d, c, tuple(g for g in GRUPOS if g != "gramatical"))
    assert completo - sin.shape[1] == 2 * 2 * 2  # pos y pos3, dos distancias, valor y z
    assert rasgos(d, c, ("palabras",)).shape[1] == 3


def test_grupos_disjuntos_y_prueba_sin_solapamiento():
    tesis = [Tesis(f"t{i:03d}", f"{1 + i % 3}.01", "cc", ["x"]) for i in range(60)]
    partes = partes_desarrollo(tesis, 42)
    claves = [t.clave for hospedan, _ in partes.values() for t in hospedan]
    assert sorted(claves) == sorted(t.clave for t in tesis)
    assert all(h == d for h, d in partes.values())
    ((hospedan, donan),) = parte_prueba(tesis, 42, 40).values()
    assert len(hospedan) == 40 and not {t.clave for t in hospedan} & {t.clave for t in donan}


def test_vecindad_y_ausencia_de_mejoras():
    x = np.arange(12, dtype=np.float32).reshape(6, 2)
    antes, despues = diferencia_con_vecina(x, -4), diferencia_con_vecina(x, 4)
    assert np.isnan(antes[:4]).all() and np.array_equal(antes[4:], x[4:] - x[:2])
    assert np.isnan(despues[2:]).all() and np.array_equal(despues[:2], x[:2] - x[4:])
    d, c = _doc(), {"base": 400, "multi": False, "clases": False}
    ancho = rasgos(d, c, GRUPOS).shape[1]
    assert rasgos(d, {**c, "vecinas": True}, GRUPOS).shape[1] == 3 * ancho


def test_ningun_autor_cruza_pliegues():
    docs = [{"grupo": k % 5, "id": k} for k in range(20)]
    extras = [{"grupo": k % 5, "id": 100 + k} for k in range(40)]
    for k in range(5):
        assert all(d["grupo"] != k for d in entrenamiento_pliegue(docs, extras, k))
    grupos: dict[str, set] = {}
    for nombre in ("desarrollo", "desarrollo_s43"):
        ruta = ruta_receta(nombre)
        if not ruta.exists():
            pytest.skip(f"falta {ruta.name}")
        for d in json.loads(ruta.read_text(encoding="utf-8"))["documentos"]:
            claves = {d["anfitriona"]} | {
                c["donante"] for v in d["variantes"].values() for c in v["casos"]
            }
            for clave in claves:
                grupos.setdefault(clave, set()).add(d["parte"])
    assert grupos and all(len(g) == 1 for g in grupos.values())


def test_se_excluyen_tesis_con_texto_ya_visto():
    vieja = Tesis("v", "1.01", "cc", ["uno", "dos", "tres"])
    copia = Tesis("c", "1.01", "cc", ["uno", "otro"])
    nueva = Tesis("n", "1.01", "cc", ["uno", "a", "b", "c", "d"])
    assert sin_texto_visto([copia, nueva], [vieja]) == ([nueva], 1)
