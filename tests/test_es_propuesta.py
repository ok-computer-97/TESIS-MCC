import numpy as np

from pan_estilo.es_construccion import Tesis
from pan_estilo.es_propuesta import GRUPOS, parte_prueba, partes_desarrollo, rasgos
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
