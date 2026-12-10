#!/bin/sh
# C8 de la enmienda 5 (03_metodo_evaluado_y_enmiendas.md): reproducción desde un clon limpio del bundle.
#
# Uso: scripts/reproducir_limpio.sh BUNDLE DATOS_ES MODELOS DESTINO
#   BUNDLE    implementacion_python_t01.bundle
#   DATOS_ES  carpeta con texto/, descargas.csv y descargas_v1.csv (texto limpio de las tesis;
#             no se redistribuye, se entrega con acceso controlado)
#   MODELOS   carpeta con los modelos de las referencias entregados (estilo_palabras congelado y
#             reentrenado), que este flujo no vuelve a entrenar
#   DESTINO   carpeta vacía donde se clona y se ejecuta todo
#
# Pasos:
#   1. Clona el bundle e instala el entorno exacto de uv.lock.
#   2. Ejecuta las pruebas.
#   3. Reconstruye los tres conjuntos desde el texto limpio y compara las recetas con las
#      versionadas.
#   4. Calcula los rasgos sin caché y vuelve a entrenar el método evaluado.
#   5. Repite la prueba final y la compara con la registrada (tolerancia 1e-9).
set -eu
BUNDLE=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
DATOS=$(cd "$2" && pwd)
MODELOS=$(cd "$3" && pwd)
DESTINO=$4

mkdir -p "$DESTINO"
DESTINO=$(cd "$DESTINO" && pwd)
echo "== bundle: $(shasum -a 256 "$BUNDLE" | cut -d' ' -f1)"
git clone -q "$BUNDLE" "$DESTINO/repo"
cd "$DESTINO/repo"
echo "== commit: $(git rev-parse HEAD)"
uv sync --frozen

echo "== pruebas"
uv run pytest -q -p no:cacheprovider 2>&1 | tail -3

echo "== datos (solo el texto limpio; caché vacía)"
mkdir -p data/es
for f in texto descargas.csv descargas_v1.csv; do ln -s "$DATOS/$f" "data/es/$f"; done
mkdir -p experimentos/20261129-095030-es-final experimentos/20261128-223713-pan10-final
cp "$MODELOS"/modelo_estilo_palabras_reentrenado_*.joblib experimentos/20261129-095030-es-final/
cp "$MODELOS"/modelo_estilo_palabras.joblib experimentos/20261128-223713-pan10-final/

echo "== construcción de los conjuntos"
for c in desarrollo desarrollo_s43 prueba_nueva; do
  uv run pan-estilo es-construir-v2 "$c" > /dev/null
done
if git diff --quiet -- referencias/; then
  echo "recetas idénticas a las versionadas"
else
  git diff --stat -- referencias/
  echo "LAS RECETAS DIFIEREN"
  exit 1
fi

echo "== entrenamiento (enmienda 1: mejoras sobre el desarrollo)"
uv run pan-estilo es-mejorar
NUEVA=$(ls -d experimentos/*-es-propuesta-mejoras | sort | tail -1)
echo "modelos nuevos en $NUEVA"
shasum -a 256 "$NUEVA"/modelo_*.joblib

echo "== prueba final repetida y comparada con la registrada"
uv run pan-estilo es-propuesta-final --desde "$(basename "$NUEVA")" \
  --verificar 20261129-151648-es-propuesta-final
