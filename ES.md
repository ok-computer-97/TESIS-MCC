# Conjunto en español con tesis peruanas (inconsistencias de estilo por fragmentos insertados)

Reglas escritas **antes** de descargar textos o calcular puntuaciones en español.
Mide inconsistencia de estilo por pasajes insertados artificialmente; **no mide plagio real**.

## Fuentes y uso de los textos

- Repositorios con interfaz OAI-PMH pública y sin prohibición en `robots.txt`: Repositorio
  Institucional de la UNI (`repositorio.uni.edu.pe`) y Repositorio de Tesis PUCP
  (`tesis.pucp.edu.pe`). Se descartan los que prohíben el acceso automático o muestran un control
  antibots. Descarga secuencial, con pausa de 3 s o más y un nombre de cliente genérico.
- Solo uso local de investigación. **No se redistribuyen textos ni documentos derivados** (muchas
  licencias son CC BY-NC-ND, que no permite compartir obras derivadas). Textos, PDF y metadatos con
  nombres quedan en `data/`, fuera de git; ningún informe copia texto.
- Se versiona la receta: identificador del repositorio, licencia, desfases y semilla.
- **Pendiente del autor de la tesis:** la autorización ética o institucional para usar trabajos de
  estudiantes (OBS-020) antes de citar este conjunto como evidencia.

## Selección

Tesis de pregrado o maestría, en español, **un solo autor**, acceso abierto con licencia Creative
Commons, fechadas **hasta 2021** (antes de la difusión de generadores de texto). Cada autor aparece
una sola vez. Muestra estratificada por repositorio y área, semilla 42. Objetivo: 600 tesis
anfitrionas y las donantes necesarias; adaptación y prueba con 300 anfitrionas cada una, separadas
por autor (donantes incluidos).

## Limpieza (idéntica para anfitrionas y donantes)

Se extrae el cuerpo desde el primer capítulo o introducción hasta antes de referencias o anexos; se
eliminan encabezados y pies repetidos, numeración, índices, tablas, leyendas y notas; las citas entre
paréntesis o corchetes se sustituyen por un marcador; se normalizan espacios. Se descartan documentos
con menos de 3 000 palabras limpias. De cada anfitriona se toma un tramo contiguo de 3 000 a 15 000
palabras.

## Construcción

- La mitad de los documentos no tiene inserciones.
- Se insertan párrafos u oraciones completas, nunca a media oración. Longitud de cada caso: corto
  (50–150 palabras), medio (150–1 150) o largo (1 150–3 000), en proporción 35 / 38 / 27 como en
  PAN-PC-11. La fracción insertada por documento no supera el 40 %.
- **Dos variantes con las mismas anfitrionas, posiciones y longitudes:** `mismo_tema` (donante de la
  misma área, la más parecida por TF-IDF entre otros autores) y `otro_tema` (donante al azar de otra
  área). Su diferencia mide cuánto ayuda el tema.
- Formato PAN (`.txt` en UTF-8 sin BOM y `.xml` con desfases y autor).

## Evaluación

Modelos de `20261128-223713-pan10-final` (se registra su sha256). Rasgos calculados igual, con
spaCy `es_core_news_lg` (el de la tesis), lista de palabras vacías de spaCy en español, letras con
tildes y ñ, y signos ¿ ¡ « ». El camino en inglés no cambia.

| Escenario | Qué usa de la parte de adaptación |
|---|---|
| Transferencia congelada | nada: mismos modelos, umbral y posprocesado |
| Solo umbral | elige umbral y posprocesado |
| Reentrenado | entrena y elige (CV agrupada por autor) |

Referencias en la misma parte de prueba: `stamatatos_2009`, `marcar_todo`, `marcar_al_azar`,
`oberreuter_replica`, `propuesta` y **el método de la tesis** (`tesis_corregida` y
`tesis_publicada`). La prueba se evalúa una sola vez.

Se reporta plagdet, precisión, cobertura y granularidad, por variante, longitud de caso y longitud
de documento. El posprocesado congelado (mínimo 4 000 caracteres, huecos de hasta 10 000) se ajustó
en libros y puede impedir detectar casos cortos: se lee junto al desglose.

**«Generaliza»** significa que, en `mismo_tema`, el IC 95 % de la diferencia de plagdet frente a
`stamatatos_2009` y frente a `marcar_todo` queda sobre 0.
