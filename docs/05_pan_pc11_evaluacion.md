# Experimento PAN-PC-11 (detección intrínseca de plagio)

Reglas escritas **antes** de calcular ningún resultado sobre PAN-PC-11. De ese corpus solo se
había mirado la estructura (número de documentos y casos, longitudes y desfases).

## Tarea y métrica

Dado un documento, devolver los tramos (en caracteres) que no son del autor principal.
Precisión y cobertura macro, granularidad y plagdet según Potthast et al. (2011).
`pan11_medidas.py` es una **implementación propia** de esas definiciones; no se ha cotejado con
el script oficial. Como control se reproduce el método de Stamatatos (2009), cuyas cifras en
ambos corpus están publicadas.

## Datos

| Uso | Corpus (parte intrínseca) |
|---|---|
| Entrenar y elegir (configuración, umbral) | PAN-PC-09, conjunto de desarrollo |
| Control de reproducción | PAN-PC-09, conjunto de competición |
| **Evaluación final (una sola vez)** | PAN-PC-11, 4 753 documentos |

## Sistemas

- **`stamatatos_2009`** (control): ventanas de 1 000 letras, paso 200, nd1 sobre trigramas de
  caracteres, t1 = 0.02, a = 2, descarte de ventanas de 1 500 caracteres o más. Parámetros del
  artículo; no se ajusta nada.
- **`propuesta`** (no supervisado), adaptada a «ventana frente a documento»:
  ventanas de {200, 400, 1000} palabras (paso: un cuarto) × distancia {coseno, nd1} ×
  señales {car; car+func+punt; car+pos+func+punt; +mascara; todas} × fusión {media; media de
  puntajes z por documento} × regla {umbral global; μ + kσ por documento}.
- **`tesis_corregida`**: por oración, mediana de la distancia de Levenshtein normalizada entre
  secuencias POS frente a las demás oraciones (como máximo 1 000 de referencia, equiespaciadas).
- **`tesis_publicada`**: igual con la puntuación del Anexo B (suma de longitudes).
- Para ambas: reglas global y μ + kσ.
- **`longitud`**: solo la diferencia de longitud media de oración por ventana.
- Triviales: marcar todo y marcar al azar el 6 % de las ventanas.
- **Supervisado**: por ventana, las 15 distancias, sus puntajes z y el número de ventanas;
  etiqueta «plagiada» si más de la mitad de sus caracteres lo son. Regresión logística o
  HistGradientBoosting × tamaño de ventana. Se entrena con 2/3 de los documentos de desarrollo y
  con el 1/3 restante se eligen modelo, ventana y umbral. Sin reentrenar después.
- **Supervisado, validación cruzada en PAN-PC-11** (referencia comparable con Bensalem et al.,
  2014): modelo y ventana ya elegidos en PAN-PC-09; 10 particiones por documento; el umbral se
  fija dentro de cada partición de entrenamiento.

Las ventanas o frases marcadas que se solapan o se tocan se unen en una sola detección.
En cada familia, la configuración y el umbral se eligen por plagdet en desarrollo.

## Contrastes (bootstrap pareado por documento, IC 95 %)

Principal: `propuesta` − `stamatatos_2009` en PAN-PC-11. Secundarios: supervisado − `propuesta`;
`tesis_corregida` − `tesis_publicada`; supervisado (CV) − supervisado (PAN-09).

## Enmienda (2026-11-28, antes de calcular cualquier resultado)

**Motivo.** La parte intrínseca de PAN-PC-09 publicada en Zenodo (6 183 documentos) no trae
ninguna anotación de plagio, así que no sirve para entrenar ni elegir. Se descarta PAN-PC-09
y el control sobre él. Lo que sigue **sustituye** a las secciones «Datos» y a la forma de elegir
y entrenar; los sistemas y las rejillas no cambian.

- **Protocolo:** validación cruzada de 10 particiones sobre los 4 753 documentos de PAN-PC-11,
  agrupando por autor (campo `authors`) para que volúmenes de una misma obra no queden en
  particiones distintas.
- Para cada partición, la variante, la regla y el umbral de cada familia no supervisada se
  eligen con los documentos de las otras 9; el supervisado se entrena con el 80 % de ellos y
  elige modelo, ventana y umbral con el 20 % restante. Así hay predicción fuera de muestra para
  todos los documentos.
- Los umbrales globales candidatos son cuantiles de las puntuaciones de todo el corpus (no usan
  etiquetas).
- `stamatatos_2009` usa los parámetros del artículo sin ajustar nada; sirve de control de la
  métrica y de la lectura de desfases.
- La proporción del 6 % del azar se tomó de las estadísticas de etiquetas de PAN-PC-11.
- El modo `--prueba` usa un subconjunto pequeño de PAN-PC-11 solo para comprobar ejecución y
  tiempos; no se cambia el método a partir de sus cifras.
- **Diferencia con 2011:** los participantes no tenían etiquetas de este corpus; aquí se usan
  (de otros documentos) incluso para elegir los umbrales de los métodos «no supervisados».
- Contrastes: `propuesta` − `stamatatos_2009` (principal); `supervisado` − `propuesta`;
  `tesis_corregida` − `tesis_publicada`.

## Resultados (corrida `20261128-105216-pan11`, ≈ 24 min)

| Sistema | Tipo | plagdet | Precisión | Cobertura | Granularidad |
|---|---|---|---|---|---|
| Oberreuter et al., 2011 (publicado) | no sup. | 0.33 | 0.31 | 0.34 | 1.00 |
| **supervisado** (este proyecto) | sup. | **0.292** [0.282, 0.303] | 0.347 | 0.325 | 1.22 |
| Bensalem et al., 2014 (publicado) | sup. | 0.28 | 0.22 | 0.50 | 1.13 |
| **propuesta** (este proyecto) | no sup.* | **0.238** [0.226, 0.249] | 0.262 | 0.235 | 1.06 |
| Stamatatos 2009 (publicado) | no sup. | 0.19 | 0.14 | 0.41 | 1.21 |
| stamatatos_2009 (reimplementado) | no sup. | 0.174 | 0.148 | 0.430 | 1.41 |
| Kestemont et al. (publicado) | no sup. | 0.17 | 0.11 | 0.43 | 1.03 |
| longitud | no sup.* | 0.123 | 0.103 | 0.179 | 1.09 |
| marcar_todo | trivial | 0.112 | 0.059 | 1.000 | 1.00 |
| Akiva / Rao et al. (publicado) | no sup. | 0.08 / 0.07 | | | |
| marcar_al_azar | trivial | 0.062 | 0.060 | 0.214 | 1.86 |
| tesis_publicada | no sup.* | 0.041 | 0.089 | 0.090 | 3.52 |
| tesis_corregida | no sup.* | 0.031 | 0.078 | 0.243 | 12.54 |

\* La variante y el umbral se eligieron con etiquetas de otros documentos de PAN-PC-11, una
ventaja que los participantes de 2011 no tenían.

- Contrastes: propuesta − stamatatos +0.064 [0.055, 0.073]; supervisado − propuesta +0.055
  [0.047, 0.063]; tesis corregida − publicada −0.010 [−0.011, −0.008].
- **Control:** la reimplementación de 2009 reproduce bien precisión y cobertura publicadas, pero
  fragmenta más (granularidad 1.41 frente a 1.21), por lo que su plagdet queda en 0.174 frente a
  0.19. No se ajustó para acercarla.
- La propuesta elegida usa en 8 de 10 particiones solo trigramas de caracteres (ventanas de
  1 000 palabras, nd1): las señales adicionales no aportaron en este corpus.
- Supervisado: HistGradientBoosting con ventanas de 400 en 7 de 10 particiones.

## Corrección posterior (corrida `20261128-111703-pan11-complemento`)

Al ver los resultados se detectó que dos oraciones marcadas consecutivas no se unían (las separa
un espacio), en contra de la regla escrita. Es un cambio **hecho después de ver las cifras**; las
originales se conservan.

| Sistema | plagdet | Precisión | Cobertura | Granularidad |
|---|---|---|---|---|
| tesis_corregida_unida | 0.036 [0.034, 0.038] | 0.057 | 0.403 | 5.92 |
| tesis_publicada_unida | 0.042 [0.040, 0.044] | 0.069 | 0.145 | 3.70 |

Los dos métodos por oración siguen por debajo de marcar todo (0.112). No se debe solo a la
granularidad: su F1 (≈ 0.10 y ≈ 0.09) tampoco supera ese valor, y la precisión del corregido
(0.057) es la proporción de texto plagiado (0.059), es decir, azar.

**Diagnóstico** (optimista: ajustado y medido en los mismos documentos): mejor plagdet por
señales, car 0.242; car+pos+func+punt+mascara 0.241; car+pos+func+punt 0.240; car+func+punt
0.233; todas 0.225.

> Corrección (2026-11-28): se retiró de la fila de Bensalem et al. una cifra atribuida al resumen
> que no figura en el artículo consultado. El valor del cuadro 2 (0.28) no cambia.
