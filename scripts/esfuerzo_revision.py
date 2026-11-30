"""Esfuerzo estimado de revisar las alertas en la prueba final (OBS-008). No es una medición.

Supuesto: se lee solo el texto señalado, a la velocidad media de lectura silenciosa de textos
expositivos de Brysbaert (2019): 238 palabras por minuto (rango habitual de 175 a 300).
Las palabras se estiman con la proporción palabras/caracteres de los propios documentos.

Uso: uv run python scripts/esfuerzo_revision.py
"""

from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
FINAL = RAIZ / "experimentos" / "20261129-151648-es-propuesta-final"
TEXTOS = RAIZ / "data" / "es" / "corpus_v2" / "prueba_nueva" / "prueba_nueva" / "mismo_tema"
VELOCIDADES = {"media": 238, "lenta": 175, "rapida": 300}


def main() -> None:
    m = pd.read_csv(FINAL / "metricas_por_documento.csv")
    m = m[(m.variante == "mismo_tema") & (m.metodo == "propuesta")].copy()
    caracteres = palabras = 0
    for f in sorted(TEXTOS.glob("*.txt")):
        t = f.read_text(encoding="utf-8")
        caracteres, palabras = caracteres + len(t), palabras + len(t.split())
    por_caracter = palabras / caracteres
    m["senaladas"] = (m.VP + m.FP) * por_caracter
    m["falsas"] = m.FP * por_caracter
    m["documento"] = m.caracteres * por_caracter
    filas = []
    for nombre, g in (("todos", m), ("con fragmentos", m[m.casos > 0]),
                      ("sin fragmentos", m[m.casos == 0])):  # fmt: skip
        fila = {"conjunto": nombre, "documentos": len(g),
                "palabras_senaladas": round(g.senaladas.mean()),
                "palabras_falsa_alarma": round(g.falsas.mean()),
                "palabras_documento": round(g.documento.mean())}  # fmt: skip
        for k, v in VELOCIDADES.items():
            fila[f"min_senalado_{k}"] = round(g.senaladas.mean() / v, 1)
        fila["min_falsa_alarma_media"] = round(g.falsas.mean() / VELOCIDADES["media"], 1)
        fila["min_documento_media"] = round(g.documento.mean() / VELOCIDADES["media"], 1)
        filas.append(fila)
    tabla = pd.DataFrame(filas)
    print(f"Palabras por carácter: {por_caracter:.4f}")
    print(tabla.to_string(index=False))
    total = m.senaladas.sum() / VELOCIDADES["media"] / 60
    todo = m.documento.sum() / VELOCIDADES["media"] / 60
    print(f"300 documentos: {total:.1f} h leyendo lo señalado frente a {todo:.1f} h leyendo todo")


if __name__ == "__main__":
    main()
