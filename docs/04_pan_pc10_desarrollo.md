# Desarrollo en PAN-PC-10 y evaluación única en PAN-PC-11

Reglas escritas **antes** de calcular cualquier puntuación sobre PAN-PC-10 y antes de volver a
evaluar en PAN-PC-11. Objetivo: superar **0.33** de plagdet en PAN-PC-11 (Oberreuter et al.,
ganador de 2011) sin ajustar nada con etiquetas de PAN-PC-11.

## Lo que ya se había mirado

- De PAN-PC-10: archivos, anotaciones (número, tipo, longitudes), fracción plagiada media
  (12.6 % en los documentos con plagio elegidos) y solapamiento de autores y títulos con PAN-PC-11.
  No se había calculado ningún rasgo ni puntuación.
- De PAN-PC-11: **todos los resultados de `PAN11.md`**. Las ideas de abajo (unir tramos, señal de
  palabras, decisión por documento) se motivan en esos resultados y en los artículos de 2011, así
  que la evaluación no es ciega respecto al diseño; sí lo es respecto a modelos y umbrales.

## Datos de desarrollo

Documentos de PAN-PC-10 sin `cluster` en `about` (la parte con `cluster` tiene casos con fuente
externa) cuyo autor y título normalizados no aparecen en la parte intrínseca de PAN-PC-11:
**2 461 documentos, 613 con plagio, 3 798 casos**. Lista fija en
`referencias/pan10_seleccion.txt`; regla en `pan10_datos.py`. Los documentos sin plagio de esta
selección pueden incluir algunos de la parte externa, que no se distinguen.

**Desbalance.** Un 25 % tiene plagio, frente a cerca del 50 % que la descripción publicada indica
para PAN-PC-11. En el entrenamiento, la elección de umbrales y la medida de desarrollo, cada
documento sin plagio pesa 613/1848, de modo que ambos grupos pesen igual.

## Protocolo de desarrollo (solo PAN-PC-10)

- Validación cruzada de 10 particiones agrupadas por autor. Clasificador
  `HistGradientBoosting` (el más elegido antes), con una muestra de hasta 400 000 ventanas por
  ajuste. Las probabilidades fuera de muestra se calculan una vez por configuración.
- El umbral y el posprocesado de cada partición se eligen con las probabilidades fuera de muestra
  de las otras nueve. Es una simplificación que puede ser algo optimista; solo afecta a desarrollo.
- **Pasos acumulativos.** Cada uno se acepta si sube el plagdet de desarrollo al menos 0.005 y el
  IC 95 % (bootstrap pareado por documento) de la diferencia queda sobre 0.

| Paso | Cambio |
|---|---|
| E0 | Base: 15 distancias, sus puntajes z y número de ventanas. Se elige aquí el tamaño de ventana base (200, 400 o 1000 palabras) |
| E1 | Posprocesado: suavizado {1, 3, 5} ventanas × unir huecos {0, 2 000, 10 000} caracteres × longitud mínima {0, 1 500, 4 000} |
| E2 | Decisión por documento: segundo clasificador sobre el resumen de probabilidades; umbral {0, 0.1, …, 0.7} |
| E3 | Combinar los tres tamaños de ventana (los otros dos se toman en la ventana de centro más cercano) |
| E4 | Clases de trigramas por frecuencia en el documento: proporción de la ventana en 5 clases `log2(máx/frecuencia)`. Inspirado en Bensalem et al.; no es su método |
| E5 | Estilometría clásica: longitud media de palabra, proporción de palabras largas, de palabras funcionales, de mayúsculas, de dígitos y de puntuación, riqueza léxica y hápax (valor y puntaje z) |
| E6 | **Señal de palabras** (la del ganador): sobre las palabras a–z, media en la ventana de `(F−f)/(F+f)`, con F la frecuencia en el documento y f en la ventana (valor y puntaje z) |

La versión **«solo estilo»** son los pasos aceptados entre E1 y E5. La versión **«estilo +
palabras»** le añade E6, se acepte o no (la comparación es el objetivo).

## Evaluación final en PAN-PC-11 (una sola vez)

Con el diseño congelado, se entrenan los modelos con toda la selección de PAN-PC-10, se eligen
umbral y posprocesado con sus probabilidades fuera de muestra y se aplica **sin cambios**.

| Sistema | Tipo | Qué usa de PAN-PC-10 |
|---|---|---|
| **solo estilo** | supervisado | entrenamiento y umbral |
| **estilo + palabras** | supervisado | entrenamiento y umbral |
| `oberreuter_replica` | no supervisado | nada: parámetros publicados |
| `propuesta` | no supervisado* | elige variante y umbral |
| `stamatatos_2009` | no supervisado | nada: parámetros publicados |

- **Criterio de éxito:** plagdet > 0.33. Se informa además si el IC 95 % queda entero por encima
  (la cifra publicada no tiene intervalo).
- Contrastes: estilo + palabras − solo estilo; solo estilo − `oberreuter_replica`.
- Si «solo estilo» no supera 0.33 y «estilo + palabras» sí, el resultado se atribuye en parte al
  sesgo de construcción del corpus que señalan los organizadores (palabras nuevas por tema).
- La cifra nueva no es comparable directamente con la de `PAN11.md` (0.292), que se entrenó con
  documentos de PAN-PC-11.

## Réplica de Oberreuter et al. (2011)

Texto en minúsculas sin caracteres fuera de a–z y espacios; ventanas de 400 palabras;
`d = media sobre las palabras distintas de la ventana de |F−f| / (F+f)`; se marca si
`d < media(d) − 0.075`; se unen las ventanas que se solapan. El artículo no fija el paso (aquí 100
palabras), ni la normalización de `d` (aquí media, coherente con su figura entre 0 y 1), ni cómo
ajustaba los parámetros según la longitud (no se reproduce). Referencia publicada en PAN-PC-11:
precisión 0.34, cobertura 0.31, granularidad 1.00.

## Comprobación de ejecución

Antes de la evaluación final se ejecutan `pan10 --prueba 150` y `pan10-final --prueba 200` (150
documentos de PAN-PC-10 y 200 de PAN-PC-11) solo para detectar errores; sus cifras no se usan para
cambiar nada.

## Enmienda 1 (2026-11-28, tras el desarrollo y antes de evaluar en PAN-PC-11)

Corrida original: `20261128-133108-pan10-desarrollo` (plagdet de desarrollo: solo estilo 0.378,
base 1000). **Defecto:** E0 elige el tamaño base antes de unir tramos y penaliza una
fragmentación que E1 elimina: la base 400 tenía mayor F1 (≈ 0.37 frente a 0.33).

**Cambio:** E0 y E1 se fusionan (cada tamaño base se evalúa ya con el posprocesado) y se repiten
E2 a E6 sobre la base ganadora, con la misma regla de aceptación. El diseño que pase a la
evaluación final es el de esta repetición. Solo usa PAN-PC-10; es una decisión tomada viendo
resultados de desarrollo, lo que puede hacer algo optimista la cifra de desarrollo, no la de
PAN-PC-11.

## Resultados

Desarrollo: `20261128-133108-pan10-desarrollo` (reglas originales) y `20261128-141920-pan10-desarrollo`
(enmienda 1; diseño usado). Evaluación única: `20261128-223713-pan10-final`.

| metodo | paradigma | valor | ic95_inf | ic95_sup | precision | recall | granularidad |
|---|---|---|---|---|---|---|---|
| estilo_palabras | supervisado | 0.385 | 0.372 | 0.399 | 0.510 | 0.310 | 1.000 |
| solo_estilo | supervisado | 0.372 | 0.358 | 0.386 | 0.509 | 0.294 | 1.001 |
| oberreuter_replica | no_supervisado | 0.237 | 0.228 | 0.246 | 0.216 | 0.365 | 1.209 |
| propuesta_pan10 | no_supervisado | 0.230 | 0.218 | 0.242 | 0.376 | 0.179 | 1.075 |
| stamatatos_2009 | no_supervisado | 0.174 | 0.165 | 0.182 | 0.148 | 0.430 | 1.407 |

| contraste | diferencia | ic95_inf | ic95_sup |
|---|---|---|---|
| estilo_palabras − solo_estilo | 0.013 | 0.008 | 0.019 |
| solo_estilo − oberreuter_replica | 0.135 | 0.124 | 0.146 |

- **Criterio cumplido:** las dos versiones supervisadas superan 0.33 con el IC 95 % entero por
  encima («solo estilo» 0.372, IC 0.358–0.386).
- **No se supera sin etiquetas:** `propuesta_pan10` queda en 0.230.
- **La réplica de Oberreuter no reproduce lo publicado** (0.237; P 0.216, R 0.365, gran. 1.209,
  frente a 0.33; 0.31, 0.34, 1.00). El artículo no fija paso, normalización ni ajuste por longitud.
  No sirve de control de la métrica ni mide la fuerza real del ganador; no se reajustó.
- `stamatatos_2009` coincide con la corrida `20261128-105216-pan11`.
- La métrica sigue siendo una implementación propia, sin cotejar con el script oficial.
- Se compara un sistema supervisado (entrenado en PAN-PC-10) con un ganador no supervisado.
- En desarrollo, la compuerta por documento, la combinación de ventanas y las clases de trigramas
  no se aceptaron.
