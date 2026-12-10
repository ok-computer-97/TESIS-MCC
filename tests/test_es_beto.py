"""Pruebas del rasgo BETO: bloques, distancia por ventana y columnas añadidas."""

import numpy as np
from test_es_propuesta import _doc

from pan_estilo.es_beto import bloques, distancia_de_ventanas
from pan_estilo.es_propuesta import GRUPOS, rasgos
from pan_estilo.pan10_rasgos import rasgos_nuevos


def test_bloques_y_ventanas_coinciden_con_los_rasgos():
    texto = " ".join(f"palabra{i}" for i in range(1230))
    trozos = bloques(texto)
    assert len(trozos) == 25 and "".join(trozos) == texto
    vectores = np.random.default_rng(0).random((len(trozos), 8)).astype(np.float32)
    for base, extra in rasgos_nuevos(texto).items():
        assert len(distancia_de_ventanas(vectores, base)) == len(extra["estilo"])


def test_distancia_nula_si_todo_es_igual_y_alta_en_lo_ajeno():
    vectores = np.tile([1.0, 0.0], (40, 1))
    assert np.allclose(distancia_de_ventanas(vectores, 400), 0)
    vectores[:8] = [0.0, 1.0]
    d = distancia_de_ventanas(vectores, 400)
    assert d.argmax() == 0 and d[0] > 0.5 > d[-1]


def test_el_rasgo_anade_dos_columnas():
    d, c = _doc(), {"base": 400, "multi": False, "clases": True}
    d["ventanas"][400]["beto"] = np.arange(20, dtype=np.float32)
    ancho = rasgos(d, c, GRUPOS).shape[1]
    assert rasgos(d, {**c, "beto": True}, GRUPOS).shape[1] == ancho + 2
    assert rasgos(d, {**c, "beto": True}, ()).shape[1] == 3
