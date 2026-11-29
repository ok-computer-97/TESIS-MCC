# Detección intrínseca de cambios de estilo (PAN@CLEF 2026)

Dado un documento, decide **para cada par de oraciones consecutivas** si cambia el autor.
Usa el dataset [PAN26 Multi-Author Writing Style Analysis](https://zenodo.org/records/19068843)
(CC-BY-4.0, en inglés, ficción de fans) en sus tres niveles: `easy`, `medium` y `hard`.

> ⚠️ El corpus puede contener **material explícito**. Por eso ningún output copia el texto de las
> oraciones.

## Uso

Requiere [uv](https://docs.astral.sh/uv/). Todo se ejecuta desde esta carpeta.

```bash
uv sync                      # crea .venv con Python 3.12 y las versiones de uv.lock
uv run pan-estilo descargar  # ~215 MB, verifica el md5
uv run pytest                # pruebas (incluye reproducir las líneas base oficiales)
uv run pan-estilo evaluar    # experimento completo -> outputs/
```

Corrida rápida de comprobación:

```bash
uv run pan-estilo evaluar --docs-entrenamiento 100 --docs-ajuste 100 \
    --docs-validacion 100 --bootstrap 100 --salida data/prueba
```

Predicción sobre un directorio nuevo (formato oficial `problem-X.txt`):

```bash
uv run pan-estilo predecir -i <entrada> -o <salida> --modelo outputs/modelos/hard.joblib
```

## Diseño experimental

| Etapa | Datos | Para qué |
|---|---|---|
| Entrenamiento | 3 000 documentos de `train` por nivel | Solo el método supervisado |
| Ajuste | 2 000 documentos de `train`, disjuntos | Elegir umbrales, k y la regla de cada método |
| Evaluación | `validation` completa (2 250 por nivel) | Resultados reportados |

- **Métrica:** F1 macro sobre todos los pares de un nivel. Se verificó reproduciendo las líneas base
  *Predict 0* y *Predict 1* del artículo oficial.
- **Referencia de azar (analítica):** marcar cambios al azar con la misma frecuencia real p da F1(cambio) = p y F1(sin cambio) = 1 − p, es decir, F1 macro = 0.5 para cualquier p. El piso útil de comparación es 0.50, no el de «nunca marcar».
- **Reglas de decisión:** umbral global, o μ + kσ dentro de cada documento (la regla de la tesis).
- **Incertidumbre:** bootstrap por documento y diferencia pareada frente a la línea base de longitud.

## Comparación con los resultados oficiales

Los resultados oficiales
([Zangerle et al., *Overview*, CEUR Vol-4283, paper 388](https://ceur-ws.org/Vol-4283/paper388.pdf))
se midieron en el **test**, cuyas etiquetas no son públicas. Los de este proyecto se miden en
**validación**. La comparación es orientativa: no equivale a participar en la competencia.

## Propuesta (ventanas multi-vista y agrupamiento)

La definición, la rejilla y las reglas de selección están en [PROPUESTA.md](PROPUESTA.md).

```bash
uv run pan-estilo propuesta   # resultados en outputs/propuesta/reporte.md
```

Código en `propuesta.py` (puntuaciones) y `experimento_propuesta.py` (selección y reporte).

## Propuesta v2 (señales de orden de palabras)

Reglas y resultados en [PROPUESTA_v2.md](PROPUESTA_v2.md). No mejoró a la propuesta anterior.

```bash
uv run pan-estilo propuesta-v2 --prueba 60 --salida data/prueba_v2   # no toca la reserva
```

La corrida completa (≈ 12 min, hasta ≈ 10 GB de memoria) ya se hizo y la reserva se usa una sola
vez. Requiere haber ejecutado antes `evaluar` y `propuesta`.

## Seguimiento de experimentos

Cada corrida nueva crea `experimentos/<fecha>-<nombre>/` con `config.json` (comando, parámetros,
versiones, huellas del código y de `uv.lock`), `codigo.tar.gz` (copia exacta del código y las
reglas), modelos, predicciones y reporte. Los resultados de todos los sistemas, supervisados o no,
se acumulan en `experimentos/registro.csv`.

```bash
uv run pan-estilo registro                      # ver el registro (--dataset pan26 | pan-pc-11)
uv run pan-estilo registro --importar           # añade las corridas anteriores al seguimiento
uv run pan-estilo supervisado --verificar <run_id>  # repite y exige resultados idénticos
uv run pan-estilo pan11 --verificar <run_id>
```

Para reproducir con el código de una corrida antigua: descomprime su `codigo.tar.gz` en una carpeta
vacía, copia o enlaza `data/` y `outputs/`, y ejecuta `uv sync` y el comando de `config.json`.
Las tres corridas importadas (`retro-*`) no tienen copia del código.

## Versionado y comparación

Repositorio git local (sin remoto). La etiqueta `linea-base-2026-11-28` marca el estado con las
corridas de PAN26 (no supervisadas y supervisadas) y PAN-PC-11. Las corridas anteriores a esa
etiqueta no tienen historia en git; su código está en `experimentos/<run_id>/codigo.tar.gz`
(salvo las `retro-*`).

Flujo para un enfoque nuevo:

1. `git switch -c enfoque/<nombre>`
2. Escribir las reglas (`<NOMBRE>.md`) y hacer commit **antes** de evaluar.
3. Ejecutar; la corrida queda en `experimentos/`.
4. `uv run pan-estilo comparar`, commit de resultados y etiqueta `res/<nombre>`.
5. Integrar en `main` también los enfoques que no mejoren, para no perder la evidencia.

No se versionan `data/`, los modelos ni las predicciones; de `outputs/` solo las tablas y reportes de las tres primeras corridas. En un clon limpio se regeneran:
`descargar`, `evaluar` y `propuesta` crean lo que `supervisado` necesita.

[COMPARACION.md](COMPARACION.md) reúne todos los resultados.

## Supervisado en PAN26

Reglas y resultados en [SUPERVISADO.md](SUPERVISADO.md).

```bash
uv run pan-estilo supervisado --prueba 60   # comprobación rápida
uv run pan-estilo supervisado               # ≈ 25 min; la evaluación final se hace una vez
```

Requiere `evaluar` y `propuesta` (modelo y variante anteriores).

## PAN-PC-11 (detección intrínseca de plagio)

Reglas y resultados en [PAN11.md](PAN11.md). Descarga los dos volúmenes de
[Zenodo 3250095](https://zenodo.org/records/3250095) (≈ 1.7 GB, CC-BY-4.0) en
`data/raw/pan-pc-11/rar/` y extrae solo la parte intrínseca (está completa en el primer volumen):

```bash
mkdir -p data/raw/pan-pc-11/corpus
bsdtar -xf data/raw/pan-pc-11/rar/pan-plagiarism-corpus-2011.part1.rar \
    -C data/raw/pan-pc-11/corpus '*intrinsic-detection-corpus*'
uv run pan-estilo pan11 --prueba 200
uv run pan-estilo pan11
```

md5: part1 `b2930f859497dd48ba5bb606d3f4a4f3`, part2 `b23d86c17a47d2bfbdc4c314ea5810df`.

## PAN-PC-10 (desarrollo)

Reglas en [PAN10.md](PAN10.md). Descarga los dos volúmenes de
[Zenodo 3250123](https://zenodo.org/records/3250123) (≈ 1.8 GB) en `data/raw/pan-pc-10/rar/`
(md5: part1 `66e4f2801f097da2c1537453d6edf4ee`, part2 `629861d970aeda647ff7b7c4c1cc70f4`). Hay que
extraer **de los dos**, porque algunos textos quedan en un volumen distinto al de su XML:

```bash
for n in 1 2; do
  mkdir -p data/raw/pan-pc-10/corpus/v$n
  bsdtar -xf data/raw/pan-pc-10/rar/pan-plagiarism-corpus-2010.part$n.rar \
      -C data/raw/pan-pc-10/corpus/v$n '*suspicious-documents/*'
done
```

Un texto (`suspicious-document06125.txt`) queda partido entre volúmenes y no se extrae; no está en
la selección. Los comprimidos se pueden borrar después de extraer.

```bash
uv run pan-estilo pan10                          # desarrollo; crea diseno.json
uv run pan-estilo pan10-final --desde <run_id>   # evaluación única en PAN-PC-11
uv run pan-estilo pan10-final --desde <run_id> --verificar <run_id_final>
```

## Conjunto en español (tesis peruanas)

Reglas, enmiendas y resultados en [ES.md](ES.md). Los textos son de uso local: no se versionan ni se
redistribuyen.

```bash
uv run python -m pan_estilo.es_cosecha          # metadatos OAI-PMH
uv run python -m pan_estilo.es_descarga         # ≈ 900 PDF (≈ 5 GB), reanudable
uv run pan-estilo es-construir                  # dos variantes y referencias/es_receta.json
uv run pan-estilo es-evaluar --prueba 60        # solo adaptación
uv run pan-estilo es-evaluar --verificar <run_id>
```

`es-evaluar` necesita los modelos de `pan10-final` (no se versionan). Una descarga posterior puede
no coincidir si cambian los repositorios; la receta guarda las huellas de cada texto.

### Propuesta reformulada (PROPUESTA_ES.md)

```bash
uv run pan-estilo es-construir-v2 desarrollo      # y desarrollo_s43, prueba_nueva
uv run pan-estilo es-desarrollar
uv run pan-estilo es-mejorar
uv run pan-estilo es-propuesta-final --desde <run_id_desarrollo> [--verificar <run_id>]
uv run pan-estilo es-analizar documento.pdf --desde <run_id_desarrollo>
```

La primera descarga se identifica con `data/es/descargas_v1.csv`; las tesis posteriores forman la
prueba nueva. `es-analizar` señala fragmentos para revisión humana; no prueba plagio.

## Estructura

```
src/pan_estilo/
  config.py      rutas y parámetros          decision.py    umbrales y regla μ+kσ
  descargar.py   dataset + md5               evaluacion.py  F1 macro y bootstrap
  datos.py       formato oficial             pipeline.py    experimento por nivel
  etiquetado.py  UPOS con spaCy y caché      prediccion.py  soluciones oficiales
  metodos.py     puntuaciones por par        reportes.py    outputs
  cli.py         línea de comandos
  registro.py    seguimiento de corridas
  supervisado.py, experimento_supervisado.py
  pan11_datos.py, pan11_rasgos.py, pan11_sistemas.py, pan11_medidas.py, pan11_experimento.py
  pan10_*.py, es_*.py
tests/           pruebas
referencias/     cuadro oficial de resultados
data/  outputs/  generados (no se versionan)
```

## Outputs generados (`outputs/`)

| Archivo | Contenido |
|---|---|
| `reporte.md` | Resumen legible con todas las tablas |
| `tabla_comparativa.csv` | Propios frente a oficiales |
| `metricas.csv` / `.json` | Cada método y regla: F1, precisión, recall, matriz de confusión, IC 95 % |
| `predicciones_pares_<nivel>.parquet` | Puntuación, predicción y verdad de cada par |
| `conteos_por_documento_<nivel>.csv` | TN, FP, FN, TP por documento |
| `f1_por_autores.csv` | F1 según el número de autores |
| `sensibilidad_umbral.csv`, `sensibilidad_k.png` | Curvas de ajuste |
| `comparacion_oficial.png`, `distribuciones.png` | Figuras |
| `soluciones/<método>/<nivel>/` | `solution-problem-X.json` en formato oficial |
| `modelos/<nivel>.joblib` | Modelo y umbrales (cargar solo archivos propios: usa pickle) |
| `ejemplo_paso_a_paso.md` | Un documento por nivel, par a par |
| `tiempos.csv`, `run_info.json` | Tiempos por etapa, versiones, parámetros y máquina |

## Alcance y diferencias con la tesis

- Idioma inglés (`en_core_web_sm`, etiquetas universales `pos_`). No sustituye una evaluación en
  español.
- El método original marca **oraciones** anómalas; esta tarea evalúa **fronteras**. La adaptación es
  `|a(i) − a(i+1)|`, donde `a` es la mediana de distancias de la oración a las demás.
- La distancia está corregida (Levenshtein normalizado, sin diagonal y sin borrar signos ni
  caracteres). La versión publicada se incluye para medir el efecto.
- `supervisado_combinado` es una referencia sin redes neuronales; **no** es el método de la tesis.
- Los tiempos incluidos son los de esta máquina y no son comparables con los del cuadro oficial.

## Tiempos de referencia

MacBook con Apple M3 Pro (11 núcleos, 18 GB), solo CPU, parámetros por defecto, el 2026-11-28.

| Ejecución | Tiempo total | Memoria máxima |
|---|---|---|
| Primera (sin caché) | 629.7 s (≈ 10.5 min) | ≈ 3.6 GB |
| Siguientes (etiquetas en caché) | 130.7 s (≈ 2.2 min) | no medida |

| Etapa (primera ejecución) | Segundos | Proporción de las etapas medidas |
|---|---|---|
| Etiquetado POS | 497 | 83 % |
| Puntuaciones | 75 | 12 % |
| Entrenamiento supervisado | 24 | 4 % |
| Evaluación, bootstrap y umbrales | 6 | 1 % |

`outputs/tiempos.csv` describe **la última ejecución**: si usó caché, el etiquetado aparece casi en
cero. El registro de la primera corrida está en `data/ejecucion.log`.
