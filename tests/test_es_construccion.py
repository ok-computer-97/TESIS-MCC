"""Pruebas del conjunto en español: desfases, autores, límites y reproducibilidad."""

import numpy as np
import pytest

from pan_estilo.es_construccion import (
    CATEGORIAS,
    PARTES,
    VARIANTES,
    Donante,
    Tesis,
    construir,
    depurar,
)
from pan_estilo.pan11_datos import leer_documento

AREAS = ("1.01", "1.02", "5.01", "5.02")


def _tesis(i: int) -> Tesis:
    azar = np.random.default_rng(i)
    parrafos = []
    for p in range(300):
        oraciones = [
            f"Tesis{i} parrafo{p} frase{o} " + "dato " * int(azar.integers(8, 25)) + "final."
            for o in range(int(azar.integers(2, 6)))
        ]
        parrafos.append(" ".join(oraciones))
    return Tesis(f"t{i:02d}", AREAS[i % 4], "cc", parrafos)


@pytest.fixture(scope="module")
def corpus(tmp_path_factory):
    destino = tmp_path_factory.mktemp("es")
    tesis = [_tesis(i) for i in range(48)]
    return tesis, destino, construir(tesis, destino, anfitrionas=12)


def test_desfases_apuntan_al_pasaje_del_donante(corpus):
    tesis, destino, receta = corpus
    por_clave = {t.clave: t for t in tesis}
    for d in receta["documentos"]:
        for variante in VARIANTES:
            doc = leer_documento(destino / d["parte"] / variante / f"{d['id']}.xml")
            texto = doc.texto()
            casos = d["variantes"][variante]["casos"]
            assert doc.autor == d["anfitriona"] and len(doc.casos) == len(casos)
            for (inicio, fin), c in zip(doc.casos, casos):
                assert texto[inicio:fin] == Donante(por_clave[c["donante"]]).texto(*c["oraciones"])
                assert inicio == 0 or texto[inicio - 2 : inicio] == "\n\n"
                assert fin == len(texto) or texto[fin : fin + 2] == "\n\n"
            # Quitando los casos queda exactamente el tramo de la anfitriona
            for inicio, fin in reversed(doc.casos):
                texto = (
                    texto[:inicio] + texto[fin + 2 :] if fin < len(texto) else texto[: inicio - 2]
                )
            a, b = d["tramo"]
            assert texto == "\n\n".join(por_clave[d["anfitriona"]].parrafos[a:b])


def test_separacion_de_autores_y_limites(corpus):
    tesis, _, receta = corpus
    area = {t.clave: t.area for t in tesis}
    usados = {p: set() for p in PARTES}
    anfitrionas = {d["anfitriona"] for d in receta["documentos"]}
    for d in receta["documentos"]:
        assert d["palabras"] >= 3000
        usados[d["parte"]].add(d["anfitriona"])
        for variante, v in d["variantes"].items():
            insertadas = sum(c["palabras"] for c in v["casos"])
            assert insertadas <= 0.4 * (insertadas + d["palabras"])
            for c in v["casos"]:
                usados[d["parte"]].add(c["donante"])
                assert c["donante"] not in anfitrionas
                inferior, superior = CATEGORIAS[c["categoria"]]
                assert inferior <= c["palabras"] <= max(superior, 60)
                if variante == "otro_tema":
                    assert area[c["donante"]][0] != d["area"][0]
                else:
                    assert area[c["donante"]][0] == d["area"][0]
                    assert c["reserva"] == (area[c["donante"]] != d["area"])
        posiciones = [
            [(c["posicion"], c["objetivo"]) for c in d["variantes"][v]["casos"]] for v in VARIANTES
        ]
        assert posiciones[0] == posiciones[1]
    assert not usados["adaptacion"] & usados["prueba"]
    positivos = sum(bool(d["variantes"]["mismo_tema"]["casos"]) for d in receta["documentos"])
    assert positivos == len(receta["documentos"]) // 2


def test_ningun_tramo_se_repite(corpus):
    _, _, receta = corpus
    for variante in VARIANTES:
        vistas = set()
        for d in receta["documentos"]:
            for c in d["variantes"][variante]["casos"]:
                nuevas = {(c["donante"], i) for i in range(*c["oraciones"])}
                assert not nuevas & vistas
                vistas |= nuevas


def test_reproducible(corpus, tmp_path):
    tesis, _, receta = corpus
    assert construir(tesis, tmp_path, anfitrionas=12) == receta


def test_depurar_quita_repetidos_ingles_y_cortas():
    es = [f"La muestra número {n} se analizó en el laboratorio de la facultad " * 3 for n in "abc"]
    comun = "La universidad declara que el trabajo es original y propio del autor " * 3
    en = "The results of the study show that this is the best of all the methods " * 3
    larga = [f"{e} caso {'x' * k}." for k in range(1, 120) for e in es[:1]]
    limpias, cuenta = depurar({"a": [*larga, comun, en], "b": [comun], "c": [en, en, es[1]]})
    assert list(limpias) == ["a"] and len(limpias["a"]) == len(larga)
    assert cuenta["tesis_en_ingles"] == 1 and cuenta["tesis_cortas"] == 1
