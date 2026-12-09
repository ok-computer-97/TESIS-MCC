# es-control-ablaciones

Enmienda 5 de `PROPUESTA_ES.md`. **Análisis exploratorio**, posterior a la prueba final; no cambia el veredicto registrado.

## desarrollo_cv

| semilla | variante | plagdet | precision | recall | granularidad | eleccion | diferencia | dif_inf | dif_sup |
|---|---|---|---|---|---|---|---|---|---|
| 42 | completo | 0.370 | 0.343 | 0.402 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.23373480677604672} | nan | nan | nan |
| 42 | sin_ngramas_pos | 0.361 | 0.341 | 0.384 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.2523582518100738} | -0.009 | -0.021 | 0.002 |
| 42 | sin_etiquetador | 0.357 | 0.306 | 0.431 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.21761636197566986} | -0.012 | -0.026 | 0.001 |
| 42 | sin_superficie | 0.247 | 0.190 | 0.351 | 1.000 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.16800057515501973} | -0.123 | -0.145 | -0.101 |
| 43 | completo | 0.370 | 0.343 | 0.402 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.23373480677604672} | nan | nan | nan |
| 43 | sin_ngramas_pos | 0.361 | 0.341 | 0.384 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.2523582518100738} | -0.009 | -0.021 | 0.002 |
| 43 | sin_etiquetador | 0.357 | 0.306 | 0.431 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.21761636197566986} | -0.012 | -0.026 | 0.001 |
| 43 | sin_superficie | 0.247 | 0.190 | 0.351 | 1.000 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.16800057515501973} | -0.123 | -0.145 | -0.101 |
| 44 | completo | 0.370 | 0.343 | 0.402 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.23373480677604672} | nan | nan | nan |
| 44 | sin_ngramas_pos | 0.361 | 0.341 | 0.384 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.2523582518100738} | -0.009 | -0.021 | 0.002 |
| 44 | sin_etiquetador | 0.357 | 0.306 | 0.431 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.21761636197566986} | -0.012 | -0.026 | 0.001 |
| 44 | sin_superficie | 0.247 | 0.190 | 0.351 | 1.000 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.16800057515501973} | -0.123 | -0.145 | -0.101 |

## desarrollo_media_semillas

| variante | plagdet | diferencia |
|---|---|---|
| completo | 0.370 | nan |
| sin_ngramas_pos | 0.361 | -0.009 |
| sin_etiquetador | 0.357 | -0.012 |
| sin_superficie | 0.247 | -0.123 |

## prueba

| variante_prueba | variante | plagdet | precision | recall | granularidad | ic95_inf | ic95_sup | diferencia | dif_inf | dif_sup |
|---|---|---|---|---|---|---|---|---|---|---|
| mismo_tema | completo | 0.402 | 0.371 | 0.438 | 1.000 | 0.358 | 0.442 | nan | nan | nan |
| otro_tema | completo | 0.471 | 0.398 | 0.577 | 1.000 | 0.428 | 0.509 | nan | nan | nan |
| mismo_tema | sin_ngramas_pos | 0.392 | 0.388 | 0.396 | 1.000 | 0.347 | 0.432 | -0.009 | -0.032 | 0.011 |
| otro_tema | sin_ngramas_pos | 0.478 | 0.424 | 0.548 | 1.000 | 0.436 | 0.515 | 0.007 | -0.010 | 0.026 |
| mismo_tema | sin_etiquetador | 0.392 | 0.348 | 0.447 | 1.000 | 0.346 | 0.432 | -0.010 | -0.031 | 0.012 |
| otro_tema | sin_etiquetador | 0.449 | 0.370 | 0.571 | 1.000 | 0.406 | 0.486 | -0.022 | -0.039 | -0.005 |
| mismo_tema | sin_superficie | 0.269 | 0.218 | 0.352 | 1.000 | 0.225 | 0.313 | -0.133 | -0.173 | -0.091 |
| otro_tema | sin_superficie | 0.343 | 0.275 | 0.455 | 1.000 | 0.295 | 0.388 | -0.128 | -0.170 | -0.088 |
