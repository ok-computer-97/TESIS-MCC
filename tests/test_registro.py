"""Pruebas del registro de corridas: copia del código, columnas y estado de git."""

import tarfile

import pytest

from pan_estilo.registro import COLUMNAS, Corrida, anexar, estado_git, leer_registro


def test_corrida_guarda_codigo_y_registra(tmp_path):
    c = Corrida("demo", "supervisado", "pan26", {"semilla": 7}, tmp_path)
    c.registrar([{"nivel": "hard", "metodo": "m", "metrica": "f1_macro", "valor": 0.5}])
    t = leer_registro(tmp_path)
    assert list(t.columns) == COLUMNAS
    assert t.run_id[0] == c.run_id and t.semilla[0] == 7 and t.sha_codigo.notna().all()
    with tarfile.open(c.dir / "codigo.tar.gz") as tar:
        nombres = tar.getnames()
    assert {"uv.lock", "src/pan_estilo/registro.py"} <= set(nombres)
    assert not any(n.startswith(("data/", "outputs/", ".venv")) for n in nombres)


def test_anexar_rechaza_columnas_desconocidas(tmp_path):
    import pandas as pd

    with pytest.raises(ValueError):
        anexar(pd.DataFrame([{"otra": 1}]), tmp_path / "r.csv")


def test_comparacion_separa_particiones(tmp_path):
    from pan_estilo.comparar import comparar

    c = Corrida("demo", "supervisado", "pan26", {"semilla": 1}, tmp_path)
    comun = {"nivel": "hard", "metodo": "m", "metrica": "f1_macro", "paradigma": "supervisado"}
    c.registrar([{**comun, "particion": p, "valor": 0.5} for p in ("a", "b")])
    texto = comparar(tmp_path / "C.md", tmp_path).read_text()
    assert "## pan26 · a" in texto and "## pan26 · b" in texto


def test_estado_git_sin_repositorio(tmp_path):
    assert estado_git(tmp_path) == {}


def test_estado_git_del_proyecto():
    estado = estado_git()
    if estado:  # en una copia sin .git no hay nada que comprobar
        assert len(estado["commit"]) == 40 and isinstance(estado["sucio"], bool)
