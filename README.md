# 🔎 Detección intrínseca de fragmentos de estilo distinto en tesis en español

Código, reglas y resultados de los experimentos de la tesis. El método evaluado recorre una tesis
por ventanas, estima qué tan probable es que cada ventana no provenga del mismo autor que el resto
del documento y señala los tramos que conviene revisar. **No prueba plagio:** marca fragmentos para
revisión humana.

El proyecto también contiene la reproducción del método original en corpus públicos de PAN
(PAN-PC-10, PAN-PC-11 y PAN 2026), que se usaron como punto de partida.

## 📑 Contenido

- [⚡ Inicio rápido](#-inicio-rápido)
- [🇪🇸 Flujo principal: tesis en español](#-flujo-principal-tesis-en-español)
- [🔁 Reproducción desde un clon limpio](#-reproducción-desde-un-clon-limpio)
- [📦 Manifiestos y artefactos de entrega](#-manifiestos-y-artefactos-de-entrega)
- [🧪 Pruebas y calidad del código](#-pruebas-y-calidad-del-código)
- [📊 Seguimiento de experimentos](#-seguimiento-de-experimentos)
- [📂 Estructura del proyecto](#-estructura-del-proyecto)
- [📚 Documentos de reglas y resultados](#-documentos-de-reglas-y-resultados)
- [🧩 Corpus públicos de PAN](#-corpus-públicos-de-pan)
- [⚖️ Datos y licencias](#️-datos-y-licencias)
- [🤖 Uso de asistentes de IA](#-uso-de-asistentes-de-ia)

## 📋 Requisitos

- [uv](https://docs.astral.sh/uv/) (instala Python 3.12 y las versiones exactas de `uv.lock`).
- Probado en macOS (Apple M3 Pro, 18 GB de memoria); todo corre en CPU.
- Para el flujo en español: el texto limpio de las tesis (ver [⚖️ Datos y licencias](#️-datos-y-licencias)).

## ⚡ Inicio rápido

Todos los comandos se ejecutan desde la raíz del proyecto.

```bash
uv sync          # crea .venv con Python 3.12 y las dependencias fijadas
uv run pytest    # 73 pruebas; 3 se omiten si faltan los datos locales
```

Analizar una tesis en PDF con los modelos entregados:

```bash
uv run pan-estilo es-analizar documento.pdf --desde 20261129-113106-es-propuesta-desarrollo
```

> [!NOTE]
> Los modelos (`.joblib`) no están en git: se descargan del
> [release «Entrega»](https://github.com/ok-computer-97/TESIS-MCC/releases/tag/entrega). Los del
> método evaluado van en `experimentos/20261129-113106-es-propuesta-desarrollo/`. Son archivos
> *pickle*: cargar solo los propios.

## 🇪🇸 Flujo principal: tesis en español

Las reglas se escribieron antes de cada cálculo y están en [`docs/03_metodo_evaluado_y_enmiendas.md`](docs/03_metodo_evaluado_y_enmiendas.md)
(método evaluado y sus enmiendas) y en [`docs/02_corpus_tesis_espanol.md`](docs/02_corpus_tesis_espanol.md)
(selección, limpieza y construcción del conjunto). Los cambios posteriores se agregan como enmiendas fechadas; no se reescribe lo anterior.

| Paso | Comando | Resultado |
|---|---|---|
| 1. Metadatos | `uv run python -m pan_estilo.es_cosecha` | Registros OAI-PMH de los repositorios |
| 2. Descarga | `uv run python -m pan_estilo.es_descarga` | ≈ 900 PDF (≈ 5 GB), reanudable |
| 3. Conjuntos | `uv run pan-estilo es-construir-v2 desarrollo` (y `desarrollo_s43`, `prueba_nueva`) | Documentos con fragmentos insertados y su receta en `referencias/` |
| 4. Desarrollo | `uv run pan-estilo es-desarrollar` | Validación cruzada por autor en desarrollo |
| 5. Mejoras | `uv run pan-estilo es-mejorar` | Variantes de la enmienda 1 y modelos |
| 6. Prueba final | `uv run pan-estilo es-propuesta-final --desde <run_id de es-desarrollar>` | Evaluación única en tesis no vistas |
| 7. Uso | `uv run pan-estilo es-analizar documento.pdf --desde <run_id de es-desarrollar>` | Tramos señalados para revisión |

La prueba final se ejecuta **una sola vez**: el comando se niega a repetirla salvo con
`--verificar <run_id>`, que vuelve a calcularla y exige resultados idénticos.

### Análisis complementarios (exploratorios)

Definidos en la enmienda 5 de
[`docs/03_metodo_evaluado_y_enmiendas.md`](docs/03_metodo_evaluado_y_enmiendas.md) antes de calcularse. No cambian
el método ni la prueba final.

```bash
uv run python scripts/evaluador_oficial.py                         # plagdet con el evaluador oficial
uv run python -m pan_estilo.es_controles pesos                     # también: ablaciones, posproceso,
                                                                   # subgrupos, sin_ventana
uv run python -m pan_estilo.es_procedencia mismo_documento         # controles de procedencia
uv run python -m pan_estilo.es_procedencia mismo_autor
uv run python -m pan_estilo.es_procedencia evaluar
```

Otros scripts que alimentan cuadros y figuras de la tesis:

| Script | Para qué |
|---|---|
| `scripts/figuras_tesis.py` | Figuras a partir de resultados registrados |
| `scripts/metricas_por_documento.py` | Conteos por documento de la prueba final |
| `scripts/contraste_oberreuter.py` | Contraste del método evaluado con la réplica de Oberreuter et al. |
| `scripts/esfuerzo_revision.py` | Estimación del tiempo de lectura de las alertas |
| `scripts/tiempos_etapas.py` | Tiempo y memoria por etapa al analizar PDF |
| `scripts/ejemplo_uso.py` | Ejemplo de uso sobre un documento, sin mostrar su texto |
| `scripts/entrega.py` | Manifiestos, predicciones por documento y huellas |

## 🔁 Reproducción desde un clon limpio

`scripts/reproducir_limpio.sh` parte de un `git bundle` del repositorio y del texto limpio de las
tesis, y no usa ninguna caché:

```bash
sh scripts/reproducir_limpio.sh implementacion_python.bundle DATOS_ES MODELOS DESTINO_VACIO
```

1. Clona el bundle e instala el entorno exacto de `uv.lock`.
2. Ejecuta las pruebas.
3. Reconstruye los tres conjuntos y comprueba que las recetas coinciden con las versionadas.
4. Calcula los rasgos y vuelve a entrenar el método evaluado.
5. Repite la prueba final y la compara con la registrada (tolerancia 1e-9).

Tarda ≈ 20 minutos. El resultado esperado termina en `Reproducido: 24 resultados idénticos`.

## 📦 Manifiestos y artefactos de entrega

Lo que no está en git (el repositorio como `git bundle` con su huella SHA-256, los modelos, las
predicciones de la prueba final y el registro de la reproducción limpia) está en el
[release «Entrega»](https://github.com/ok-computer-97/TESIS-MCC/releases/tag/entrega).

La carpeta [`manifiestos/`](manifiestos/) describe los datos sin incluir texto ni nombres:

| Archivo | Una fila por | Columnas principales |
|---|---|---|
| `manifiesto_tesis.csv` | Tesis descargada | repositorio, área, año, licencia, identificador OAI, estado de descarga, palabras, partición, huella SHA-256 del texto limpio |
| `manifiesto_documentos.csv` | Documento construido | conjunto, anfitriona, tramo usado, variante, huella del documento, casos insertados (posición, longitud, categoría y donante) |

Los genera `scripts/entrega.py`, que además escribe en `data/entrega/` (fuera de git) las
predicciones y los conteos por documento de la prueba final y las huellas de los modelos.

## 🧪 Pruebas y calidad del código

```bash
uv run pytest               # pruebas unitarias y de correctitud
uv run ruff check .         # estilo y errores comunes
uv run ruff format --check .
```

Las pruebas cubren, entre otras cosas, las medidas de PAN contra un cálculo carácter a carácter,
la reproducción de las líneas base oficiales de PAN 2026, la limpieza del texto, la separación de
autores entre particiones y la reproducibilidad de la construcción.

Convenciones: identificadores, comentarios y docstrings en español; cada módulo empieza con un
docstring que dice qué hace y dónde están sus reglas.

## 📊 Seguimiento de experimentos

Cada corrida crea `experimentos/<fecha>-<nombre>/` con:

- `config.json`: comando, parámetros, versiones y huellas del código y de `uv.lock`;
- `codigo.tar.gz`: copia exacta del código y de las reglas usadas;
- resultados, reporte y, fuera de git, modelos y predicciones.

Todos los resultados se acumulan en `experimentos/registro.csv`:

```bash
uv run pan-estilo registro                  # ver el registro
uv run pan-estilo comparar                  # regenera docs/09_comparacion_resultados.md
```

## 📂 Estructura del proyecto

```text
src/pan_estilo/
├── cli.py                  línea de comandos (uv run pan-estilo <comando>)
├── config.py               rutas y parámetros
├── registro.py             seguimiento de corridas
├── es_cosecha.py           metadatos OAI-PMH
├── es_descarga.py          selección y descarga de tesis
├── es_limpieza.py          texto limpio del cuerpo de cada tesis
├── es_construccion.py      documentos con fragmentos insertados
├── es_rasgos.py            rasgos calculados en español
├── es_propuesta.py         método evaluado: rasgos, desarrollo y prueba final
├── es_experimento.py       evaluación y detecciones en español
├── es_beto.py              BETO como rasgo añadido (enmienda 4)
├── es_controles.py         controles exploratorios de la enmienda 5
├── es_procedencia.py       controles de procedencia (enmienda 5)
├── rasgos_sin_ventana.py   perfil del documento sin la ventana (enmienda 5)
├── pan10_*.py, pan11_*.py  PAN-PC-10 y PAN-PC-11
└── (resto)                 PAN 2026: datos, métodos, decisión, evaluación y reportes
docs/                       reglas de cada etapa y resultados
scripts/                    análisis puntuales, entrega y reproducción limpia
tests/                      pruebas
manifiestos/                manifiestos de tesis y documentos
referencias/                recetas de los conjuntos y cuadro oficial de PAN 2026
experimentos/               corridas registradas
data/, outputs/             generados (no se versionan)
```

## 📚 Documentos de reglas y resultados

La carpeta [`docs/`](docs/) reúne las reglas de cada etapa, escritas antes de ejecutarla, y sus
resultados. Los cambios posteriores se agregan al final como enmiendas fechadas.

| Documento | Contenido |
|---|---|
| [01_pregunta_e_hipotesis.md](docs/01_pregunta_e_hipotesis.md) | Pregunta de investigación e hipótesis |
| [02_corpus_tesis_espanol.md](docs/02_corpus_tesis_espanol.md) | Conjunto en español: fuentes, selección, limpieza, construcción y primera evaluación |
| [03_metodo_evaluado_y_enmiendas.md](docs/03_metodo_evaluado_y_enmiendas.md) | Método evaluado, sus enmiendas, la prueba final y los controles |
| [04_pan_pc10_desarrollo.md](docs/04_pan_pc10_desarrollo.md) | Desarrollo en PAN-PC-10 y evaluación única en PAN-PC-11 |
| [05_pan_pc11_evaluacion.md](docs/05_pan_pc11_evaluacion.md) | Experimento en PAN-PC-11: réplicas y métodos de referencia |
| [06_pan26_propuesta_ventanas.md](docs/06_pan26_propuesta_ventanas.md) | PAN 2026: ventanas multi-vista y agrupamiento |
| [07_pan26_propuesta_orden_palabras.md](docs/07_pan26_propuesta_orden_palabras.md) | PAN 2026: señales de orden de palabras |
| [08_pan26_supervisado.md](docs/08_pan26_supervisado.md) | PAN 2026: métodos supervisados |
| [09_comparacion_resultados.md](docs/09_comparacion_resultados.md) | Todos los resultados registrados (se genera con `pan-estilo comparar`) |

## 🧩 Corpus públicos de PAN

<details>
<summary><b>PAN-PC-11 (detección intrínseca de plagio)</b></summary>

Reglas y resultados en [`docs/05_pan_pc11_evaluacion.md`](docs/05_pan_pc11_evaluacion.md). Descargar los dos volúmenes de
[Zenodo 3250095](https://zenodo.org/records/3250095) (≈ 1.7 GB, CC-BY-4.0) en
`data/raw/pan-pc-11/rar/` y extraer la parte intrínseca (está completa en el primer volumen):

```bash
mkdir -p data/raw/pan-pc-11/corpus
bsdtar -xf data/raw/pan-pc-11/rar/pan-plagiarism-corpus-2011.part1.rar \
    -C data/raw/pan-pc-11/corpus '*intrinsic-detection-corpus*'
uv run pan-estilo pan11
```

md5: part1 `b2930f859497dd48ba5bb606d3f4a4f3`, part2 `b23d86c17a47d2bfbdc4c314ea5810df`.

</details>

<details>
<summary><b>PAN-PC-10 (desarrollo)</b></summary>

Reglas en [`docs/04_pan_pc10_desarrollo.md`](docs/04_pan_pc10_desarrollo.md). Descargar los dos volúmenes de
[Zenodo 3250123](https://zenodo.org/records/3250123) (≈ 1.8 GB) en `data/raw/pan-pc-10/rar/`
(md5: part1 `66e4f2801f097da2c1537453d6edf4ee`, part2 `629861d970aeda647ff7b7c4c1cc70f4`). Hay que
extraer **de los dos**, porque algunos textos quedan en un volumen distinto al de su XML:

```bash
for n in 1 2; do
  mkdir -p data/raw/pan-pc-10/corpus/v$n
  bsdtar -xf data/raw/pan-pc-10/rar/pan-plagiarism-corpus-2010.part$n.rar \
      -C data/raw/pan-pc-10/corpus/v$n '*suspicious-documents/*'
done
uv run pan-estilo pan10                          # desarrollo; crea diseno.json
uv run pan-estilo pan10-final --desde <run_id>   # evaluación única en PAN-PC-11
```

Un texto (`suspicious-document06125.txt`) queda partido entre volúmenes y no se extrae; no está
en la selección.

</details>

<details>
<summary><b>PAN 2026 (cambios de estilo entre oraciones)</b></summary>

Usa [PAN26 Multi-Author Writing Style Analysis](https://zenodo.org/records/19068843) (CC-BY-4.0,
ficción en inglés, niveles `easy`, `medium` y `hard`). El corpus puede contener material
explícito; ningún resultado copia el texto de las oraciones.

```bash
uv run pan-estilo descargar     # ≈ 215 MB, verifica el md5
uv run pan-estilo evaluar       # experimento completo -> outputs/
uv run pan-estilo propuesta     # docs/06_pan26_propuesta_ventanas.md
uv run pan-estilo supervisado   # docs/08_pan26_supervisado.md
uv run pan-estilo predecir -i <entrada> -o <salida> --modelo outputs/modelos/hard.joblib
```

La métrica es F1 macro sobre todos los pares de un nivel; se verificó reproduciendo las líneas
base *Predict 0* y *Predict 1* del artículo oficial. Los resultados oficiales se midieron en
*test*, cuyas etiquetas no son públicas, y los de este proyecto en *validation*: la comparación es
orientativa.

</details>

## ⚖️ Datos y licencias

- **Tesis en español:** tesis de acceso abierto con licencia Creative Commons de repositorios
  institucionales peruanos. Sus textos y los documentos construidos **no se versionan ni se
  redistribuyen**; los manifiestos solo guardan metadatos, identificadores OAI y huellas SHA-256.
  Una descarga posterior puede no coincidir si cambian los repositorios: las huellas permiten
  comprobarlo.
- **Corpus de PAN:** se descargan de Zenodo con su licencia (CC-BY-4.0).
- `data/` y `outputs/` se generan localmente y no se versionan.

## 🤖 Uso de asistentes de IA

En el desarrollo de este repositorio se usó Claude (Anthropic) como asistente de programación:
escritura y mejora del código, optimización del procesamiento y de los tiempos de ejecución,
pruebas automáticas y detección y corrección de errores. El autor revisó el código y es
responsable de las decisiones del estudio y de sus resultados.
