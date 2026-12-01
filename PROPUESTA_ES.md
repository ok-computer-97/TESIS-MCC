# Propuesta reformulada para tesis en español

Reglas escritas **antes** de construir los documentos nuevos y de calcular puntuaciones.

## Qué es

Cada ventana de texto se compara con el resto de su documento (rasgos gramaticales, de caracteres,
palabras funcionales, puntuación, longitud de oración, estilometría y palabras poco repetidas) y un
clasificador (gradient boosting) entrenado con tesis en español estima si es ajena. La salida son
fragmentos sospechosos **para revisión humana**. Parte de `estilo_palabras (reentrenado)` de
`ES.md`; no usa redes neuronales profundas.

## Datos

- **Desarrollo:** las 877 tesis usadas en `ES.md` (adaptación y prueba juntas). La única cifra
  fuera de muestra de la versión anterior sigue siendo 0.423 (`20261129-095030-es-final`).
- Las tesis se reparten en **5 grupos disjuntos**, proporcionales por área. Cada tesis es
  anfitriona una vez y sus donantes son otras tesis **de su grupo**; los grupos son los pliegues de
  validación, así que ningún autor aparece en entrenamiento y validación a la vez.
- **Prueba nueva:** solo tesis descargadas después (autores no usados), limpiadas igual y
  depuradas de repetidos entre sí, sin cambiar los textos anteriores. 300 anfitrionas; el resto,
  donantes. Se evalúa una sola vez.
- Construcción de documentos como en `ES.md`: dos variantes, mitad sin inserciones.

## Desarrollo (CV de 5 grupos, `mismo_tema`)

Se entrena y se decide **solo con `mismo_tema`**. Un cambio se acepta si mejora plagdet al menos
0.005 y el IC 95 % de la diferencia pareada queda sobre 0.

| Paso | Configuración |
|---|---|
| P0 | ventanas de 400 palabras, rasgos de PAN-11, estilometría y palabras |
| P1 | tamaño base 200 y 1 000 frente a 400 (se informa la cobertura por longitud de caso) |
| P2 | añadir rasgos de las otras escalas (`multi`) |
| P3 | añadir clases de frecuencia de trigramas (`clases`) |

Umbral y posprocesado de cada grupo se eligen con los otros cuatro.

## Aporte de cada grupo de rasgos

Sobre el diseño elegido se mide **quitar un grupo** y **usar solo ese grupo**. Es informativo: no
cambia el modelo.

| Grupo | Rasgos |
|---|---|
| gramatical | `pos`, `pos3` |
| funcionales | `func`, `funcsec`, `mascara` (las dos últimas usan el etiquetador para elegir palabras) |
| caracteres | `car` |
| puntuacion | `punt` |
| oraciones | `long` |
| estilometria | `estilo` (y `clases` si se acepta) |
| palabras | `palabras` |

## Evaluación final

El diseño se entrena con todo el desarrollo (`mismo_tema`), con umbral y posprocesado elegidos en
su validación cruzada. En las dos variantes de la prueba nueva se comparan: la propuesta, la
propuesta sin el grupo gramatical, `estilo_palabras` reentrenado y congelado de `ES.md` (modelos y
umbrales de cada variante), `propuesta` por distancias, el método de la tesis (elecciones de
`ES.md`), `stamatatos_2009`, `oberreuter_replica`, `marcar_todo` y `marcar_al_azar`.

- **Criterio principal:** en `mismo_tema`, el IC 95 % de la diferencia de plagdet de la propuesta
  frente a `stamatatos_2009`, `marcar_todo` y el `estilo_palabras` reentrenado anterior queda sobre
  0 en los tres casos.
- **Aporte gramatical en prueba (secundario):** propuesta menos propuesta sin gramaticales.
- Se informan los mismos desgloses que en `ES.md`.
- La comparación con la versión anterior mezcla dos cambios: el diseño y tener más datos.

Los textos y modelos quedan en `data/` o fuera de git. Sigue pendiente la autorización para usar
trabajos de estudiantes (OBS-020).

## Enmienda 1: mejoras sobre el desarrollo (antes de ejecutarlas; la prueba nueva sigue sin usarse)

Punto de partida: el diseño de `20261129-113106-es-propuesta-desarrollo` (0.370). La validación
usa siempre **los mismos 877 documentos de `mismo_tema`, los mismos grupos y la misma semilla de
bootstrap**; los documentos añadidos solo entran en entrenamiento. Para el pliegue k se entrena
únicamente con documentos de los otros grupos, de cualquier variante o construcción.

Candidatas, en este orden y sin añadir otras después de ver resultados. Cada una se acepta, sobre
lo ya aceptado, si mejora plagdet al menos 0.005 y el IC 95 % pareado queda sobre 0.

| Paso | Cambio |
|---|---|
| M1 | añadir al entrenamiento los documentos con inserciones de `otro_tema` (los demás son idénticos a los de `mismo_tema`) |
| M2 | segunda construcción de las mismas tesis y grupos (semilla 43, inserciones en la otra mitad de anfitrionas), en las variantes que estén en uso |
| M3 | rasgos de vecindad: diferencia de cada ventana con las situadas 4 posiciones antes y después (sin solapamiento con ventanas de 400); ausente en los extremos |
| M4 | clasificador: se prueban cuatro ajustes frente al actual y se acepta el mejor de los que cumplan la regla |

Ajustes de M4 (gradient boosting; el actual usa 300 iteraciones y tasa 0.05): `lento` 600
iteraciones y tasa 0.03; `pequeno` 15 hojas; `regular` 200 muestras por hoja y L2 = 1; `grande`
63 hojas y 100 muestras por hoja.

El límite de ventanas de entrenamiento sube a 1 000 000 para no descartar las añadidas. El modelo
final y su versión sin el grupo gramatical se entrenan con la misma definición que la validación.
Cada selección hace más optimista la cifra de desarrollo: solo la prueba nueva cuenta.

## Decisión antes de la prueba final (2026-11-29)

Ninguna mejora de la enmienda 1 cumplió la regla (`20261129-121922-es-propuesta-mejoras`) y se
descartó probar BETO. La prueba nueva se evalúa con los modelos de
`20261129-113106-es-propuesta-desarrollo`, mismo diseño que las dos corridas.

## Enmienda 3: antes de construir la prueba nueva y de calcular puntuaciones

- La segunda descarga reunió 480 tesis nuevas (461 tras la limpieza, ninguna de la primera). Se
  excluyen de la prueba las que comparten más del 20 % de sus párrafos con tesis de desarrollo
  (una, con el 38 %).
- Además de plagdet se informan, como descripción y sin cambiar el criterio, medidas por carácter y
  por documento: exactitud, sensibilidad, especificidad, precisión, F1 y exactitud balanceada.
- Los niveles de falsa alarma de `20261129-124550-es-puntos-operacion` no forman parte de esta
  evaluación fijada.

## Resultados en la prueba nueva (`20261129-151648-es-propuesta-final`)

Reproducida desde cero, rasgos incluidos, con los 24 resultados idénticos. 300 documentos por
variante, de tesis no usadas antes.

**Criterio principal: no cumplido.** En `mismo_tema` la propuesta supera a `stamatatos_2009`
(+0.201 [0.162, 0.234]) y a `marcar_todo` (+0.235 [0.197, 0.269]), pero la diferencia con el
`estilo_palabras` reentrenado anterior no está demostrada (+0.031 [−0.008, 0.066]).

| plagdet | mismo_tema | otro_tema |
|---|---|---|
| propuesta | 0.402 | 0.471 |
| propuesta sin gramaticales | 0.392 | 0.478 |
| estilo_palabras reentrenado (anterior) | 0.370 | 0.521 |
| oberreuter_replica | 0.296 | 0.361 |
| stamatatos_2009 | 0.201 | 0.225 |
| marcar_todo | 0.167 | 0.167 |
| mejor variante del método de la tesis | 0.072 | 0.069 |

- En `otro_tema` la propuesta queda **por debajo** de la anterior (−0.049 [−0.080, −0.023]). La
  anterior se entrenó con documentos de esa variante; la propuesta, solo con `mismo_tema`.
- Aporte gramatical no demostrado: +0.010 [−0.011, 0.032] y −0.007 [−0.026, 0.010].
- Medidas clásicas, propuesta en `mismo_tema` (`medidas_clasicas.md`): por carácter, sensibilidad
  67 %, especificidad 86 %, precisión 35 %; por documento, 70 %, 71 % y 71 % (la mitad de los
  documentos tiene inserciones).
- Casos tocados por longitud en `mismo_tema`: cortos 20 %, medios 56 %, largos 81 %.

Los límites de `ES.md` se mantienen: inserciones artificiales, dos repositorios y métrica propia.
Este conjunto de prueba ya está usado.

## Enmienda 4: BETO sin ajustar (antes de calcular nada)

Candidata única **M5**, posterior a la prueba nueva, frente a M0 (0.370) con los mismos documentos,
grupos, semilla y regla de aceptación (≥ 0.005 e IC 95 % pareado sobre 0).

- **Modelo:** `dccuchile/bert-base-spanish-wwm-cased` (BETO, con mayúsculas), revisión
  `35695e6a39cb1254b606e9d72d89dd53fb1e384d`: conversión a safetensors del bot de Hugging Face
  (solicitud de cambio 3, no aprobada por los autores). Licencia CC BY 4.0 según los autores, que
  advierten no garantizar la de todos los textos de entrenamiento. Solo se cargan safetensors.
- **Uso:** sin ajustar. Cada bloque de 50 palabras (como máximo 128 piezas) se representa con la
  media de la última capa, sin `[CLS]`, `[SEP]` ni relleno. Ventana = media de sus bloques;
  documento = media de todos.
- **Rasgos añadidos:** distancia coseno de la ventana a su documento y su valor estandarizado
  dentro del documento. No se ajusta nada sobre el conjunto.
- Informativo: un modelo «solo BETO» (con el tamaño del documento).
- Cálculo en CPU con algoritmos deterministas.
- Si M5 no se acepta, el modelo sigue siendo el de `20261129-113106`. Si se acepta, es una cifra de
  desarrollo: confirmarla exige tesis nuevas, porque la prueba nueva ya está usada.

### Resultado de la enmienda 4 (`20261129-160826-es-propuesta-beto`, desarrollo)

**M5 no se acepta:** 0.367 con BETO frente a 0.370 sin él (−0.003 [−0.015, 0.011]). Solo BETO:
0.217. Se procesaron 156 712 bloques en 30 minutos en CPU (290 recortados a 128 piezas). El modelo
sigue siendo el de `20261129-113106`. El resultado se refiere a BETO sin ajustar y resumido como
distancia al documento; no evalúa otras formas de usarlo.

## Análisis posterior a la prueba final (no registrado de antemano)

Calculado el 30-11-2026, después de ver los resultados de la prueba nueva, con los conteos por
documento de `20261129-151648-es-propuesta-final` y el mismo bootstrap pareado (1 000 réplicas,
semilla 42). Script: `scripts/contraste_oberreuter.py`, que antes reproduce los contrastes
registrados.

| variante | contraste | diferencia | IC 95 % |
|---|---|---|---|
| mismo_tema | propuesta − oberreuter_replica | +0.106 | [0.071, 0.140] |
| otro_tema | propuesta − oberreuter_replica | +0.111 | [0.074, 0.146] |

`oberreuter_replica` figuraba entre los métodos comparados, pero no en el criterio principal. Es
una verificación complementaria y no cambia el veredicto registrado: el criterio principal, con sus
tres contrastes, **no se cumplió**. La tesis presenta las hipótesis agrupadas de otra forma (las
dos líneas base publicadas en H2; el aporte gramatical y la mejora sobre la versión anterior en H3)
y declara que el criterio registrado las exigía juntas.
