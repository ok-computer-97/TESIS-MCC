# Perfil del documento sin la ventana (C6)

Enmienda 5 de `PROPUESTA_ES.md`. **Análisis exploratorio**, posterior a la prueba final; no cambia el veredicto registrado.

Tiempos de extracción por documento en un proceso: spaCy es común a ambos perfiles; `actual` y `sin_ventana` son solo los rasgos de la ventana de 400 palabras.

## desarrollo_cv

| semilla | perfil | plagdet | precision | recall | eleccion | diferencia | dif_inf | dif_sup |
|---|---|---|---|---|---|---|---|---|
| 42 | actual | 0.370 | 0.343 | 0.402 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.23373480677604672} | nan | nan | nan |
| 42 | sin_ventana | 0.337 | 0.290 | 0.405 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.21296690702438353} | -0.033 | -0.050 | -0.016 |
| 43 | actual | 0.370 | 0.343 | 0.402 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.23373480677604672} | nan | nan | nan |
| 43 | sin_ventana | 0.337 | 0.290 | 0.405 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.21296690702438353} | -0.033 | -0.050 | -0.016 |
| 44 | actual | 0.370 | 0.343 | 0.402 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.23373480677604672} | nan | nan | nan |
| 44 | sin_ventana | 0.337 | 0.290 | 0.405 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.21296690702438353} | -0.033 | -0.050 | -0.016 |

## prueba

| variante_prueba | perfil | plagdet | precision | recall | granularidad | ic95_inf | ic95_sup | segundos_entrenar_y_predecir | diferencia | dif_inf | dif_sup |
|---|---|---|---|---|---|---|---|---|---|---|---|
| mismo_tema | actual | 0.402 | 0.371 | 0.438 | 1.000 | 0.358 | 0.442 | 12.000 | nan | nan | nan |
| otro_tema | actual | 0.471 | 0.398 | 0.577 | 1.000 | 0.428 | 0.509 | 16.100 | nan | nan | nan |
| mismo_tema | sin_ventana | 0.378 | 0.342 | 0.422 | 1.000 | 0.335 | 0.414 | 8.900 | -0.024 | -0.046 | -0.002 |
| otro_tema | sin_ventana | 0.429 | 0.353 | 0.544 | 1.000 | 0.383 | 0.468 | 11.500 | -0.043 | -0.070 | -0.017 |

## acuerdo_detecciones

| variante | documentos_con_alguna_marca | jaccard_caracteres_media | jaccard_caracteres_mediana | mismos_documentos_marcados |
|---|---|---|---|---|
| mismo_tema | 161 | 0.641 | 0.742 | 0.937 |
| otro_tema | 173 | 0.653 | 0.778 | 0.920 |

## tiempos_segundos

| conjunto | spacy_sum | spacy_mean | actual_sum | actual_mean | sin_ventana_sum | sin_ventana_mean |
|---|---|---|---|---|---|---|
| desarrollo | 403.247 | 0.460 | 118.201 | 0.135 | 147.221 | 0.168 |
| prueba mismo_tema | 156.624 | 0.522 | 42.386 | 0.141 | 55.343 | 0.184 |
| prueba otro_tema | 147.495 | 0.492 | 40.594 | 0.135 | 53.427 | 0.178 |
