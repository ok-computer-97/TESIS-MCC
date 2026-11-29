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

## Enmienda 1 (antes de construir y de calcular puntuaciones)

La revisión de una muestra del texto limpio mostró marcas de formato que viajarían con el pasaje
insertado y permitirían detectarlo sin atender al estilo. Cambios, aplicados a los párrafos ya
extraídos y por igual a anfitrionas y donantes:

1. Se quitan viñetas, glifos privados y caracteres de control, y las marcas iniciales de lista
   (guion, asterisco, «o»/«x» ante mayúscula, «1.», «a)»).
2. Se descarta el párrafo con más del 1 % de letras de alfabetos ajenos o más del 3 % griegas
   (fórmulas mal codificadas), o que quede con menos de 25 palabras.
3. Se descartan los párrafos mayormente en inglés y las tesis con más de la mitad así.
4. Se eliminan todas las apariciones de párrafos repetidos, dentro de una tesis o entre tesis.
5. Se excluyen las tesis sin área; después se exige otra vez un mínimo de 3 000 palabras.

Efecto sobre 900 tesis y 168 315 párrafos: el filtro de formato quita 1 093 párrafos, el de inglés
1 806 y el de repetidos 1 120; salen 6 tesis en inglés, 1 más queda corta y 16 no tienen área.
**Quedan 877 tesis.**

## Detalle de la construcción (fijado antes de construirla)

- **Reparto:** las tesis se ordenan por área (dos niveles OCDE) y al azar dentro del área, y se
  alternan entre adaptación y prueba. En cada parte, 300 anfitrionas se toman a intervalos regulares
  de esa lista y el resto son donantes. Una anfitriona nunca es donante.
- La mitad de las anfitrionas de cada parte, alternas en la lista por área, recibe inserciones.
- **Documento:** tramo contiguo de párrafos de la anfitriona con longitud objetivo uniforme entre
  3 000 y 15 000 palabras (o toda la tesis si es menor). Párrafos separados siempre por una línea en
  blanco; UTF-8 sin BOM.
- **Casos:** de 1 a 5 por documento, categoría con probabilidad 35 / 38 / 27 y longitud uniforme
  dentro de ella. Si suman más de 2/3 de las palabras de la anfitriona (40 % del resultado) se
  sortean de nuevo, así que las proporciones efectivas se informan. Se insertan entre párrafos, en
  fronteras distintas.
- **Pasaje:** oraciones consecutivas y completas del donante, entre el 80 % y el 100 % de la longitud
  objetivo (y nunca bajo el mínimo de la categoría; en casos cercanos a las 50 palabras se admite
  hasta 60). Ningún tramo de un donante se usa dos veces en
  la misma variante. Un donante puede servir a varias anfitrionas.
- **`mismo_tema`:** donantes de la misma parte y área de dos niveles, del más al menos parecido por
  TF-IDF; cada caso del documento usa el siguiente. Si ninguno puede aportar el pasaje, se pasa a la
  misma área de un nivel (se cuenta y se informa).
- **`otro_tema`:** donante al azar de la misma parte con otra área de un nivel.
- La receta (`referencias/es_receta.json`) guarda identificadores, licencias, tramos y desfases, sin
  texto ni nombres.

## Enmienda 2: detalle de la evaluación (antes de calcular puntuaciones en español)

- **Resultado principal:** `estilo_palabras` en transferencia congelada, variante `mismo_tema`,
  con el criterio de «generaliza» de arriba. Los demás modelos y escenarios son secundarios y se
  informan con los mismos contrastes.
- `solo umbral` y `reentrenado` usan la parte de adaptación de la misma variante. En `reentrenado`
  se mantiene el diseño (tamaño de ventana y grupos de rasgos) y se vuelven a entrenar el
  clasificador y a elegir umbral y posprocesado.
- `propuesta` se informa congelada (variante y umbral de PAN-PC-10) y elegida en adaptación.
- El método de la tesis necesita elegir regla y umbral: se eligen en adaptación, lo que le da
  ventaja frente a la transferencia congelada. A `tesis_corregida` y `tesis_publicada` se añade
  `tesis_corregida_unida`, que junta oraciones marcadas consecutivas (corrección ya usada en
  PAN-PC-11 y favorable al método).
- Desglose por longitud de caso: cobertura media y proporción de casos tocados (la precisión no se
  puede repartir por longitud). Por longitud de documento: tercios.
- Secundario, como cribado: proporción de documentos con y sin inserciones que reciben alguna marca.
- Intervalos y contrastes: bootstrap por documento, pareado.
- La prueba de funcionamiento (`--prueba`) usa solo documentos de adaptación.

## Resultados (corrida `20261129-095030-es-final`, 2026-11-29)

Reproducida desde cero, rasgos incluidos, con los 30 resultados idénticos. 300 documentos de prueba
por variante; reporte completo en `experimentos/20261129-095030-es-final/reporte.md`.

| plagdet (IC 95 % en el reporte) | mismo_tema | otro_tema |
|---|---|---|
| estilo_palabras reentrenado | 0.423 | 0.519 |
| estilo_palabras solo umbral | 0.382 | 0.488 |
| oberreuter_replica (sin entrenamiento) | 0.307 | 0.371 |
| propuesta, elegida en adaptación | 0.284 | 0.324 |
| **estilo_palabras congelado (principal)** | **0.246** | 0.473 |
| stamatatos_2009 | 0.199 | 0.222 |
| marcar_todo | 0.169 | 0.170 |
| marcar_al_azar | 0.106 | 0.111 |
| mejor variante del método de la tesis | 0.073 | 0.073 |

- **Criterio principal cumplido, por poco:** frente a `stamatatos_2009`, +0.047 [0.004, 0.093];
  frente a `marcar_todo`, +0.077 [0.031, 0.125].
- **Contraste no previsto (posterior):** en `mismo_tema` el modelo congelado queda por debajo de
  `oberreuter_replica`, −0.061 [−0.104, −0.012]. Con solo el umbral ajustado la supera en 0.075
  [0.040, 0.112] y reentrenado en 0.116 [0.075, 0.157].
- **El tema ayuda:** el modelo congelado pasa de 0.246 a 0.473 cuando el donante es de otra área.
- Los casos cortos casi no se detectan (reentrenado, `mismo_tema`: 14 % tocados; largos: 77 %).
- Como cribado en `mismo_tema`, reentrenado marca el 62 % de los documentos con inserciones y el
  25 % de los que no tienen; congelado, 43 % y 16 %. El método de la tesis marca el 100 % de ambos.

**Límites:** inserciones artificiales de tesis distintas, no plagio real; dos repositorios; métrica
propia no cotejada con la oficial; el texto proviene de una extracción automática de PDF.

- **Los casos cortos quedan fuera del alcance del diseño:** con ventanas de 400 palabras y la regla
  de etiquetar como positiva una ventana con más de la mitad de sus caracteres en un caso, una
  inserción de 150 palabras no genera ventanas positivas, y todas las elecciones de los modelos
  usaron un tramo mínimo de 4 000 caracteres. Su baja detección es un límite de resolución.
- La selección interna de `reentrenado` es algo optimista: los pliegues agrupan por anfitriona y
  los donantes se repiten entre anfitrionas de adaptación. La prueba no se ve afectada, porque sus
  donantes son distintos.

**Nota sobre las pausas (2026-11-29):** en la primera descarga las consultas a la API usaron 1 s de
pausa, no los 3 s indicados; solo la bajada del PDF esperaba 3 s. Corregido antes de la segunda
descarga.
