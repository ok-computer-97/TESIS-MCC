# es-control-pesos

Enmienda 5 de `PROPUESTA_ES.md`. **Análisis exploratorio**, posterior a la prueba final; no cambia el veredicto registrado.

## desarrollo_cv

| semilla | variante | plagdet | precision | recall | granularidad | eleccion | diferencia | dif_inf | dif_sup |
|---|---|---|---|---|---|---|---|---|---|
| 42 | actual | 0.370 | 0.343 | 0.402 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.23373480677604672} | nan | nan | nan |
| 42 | normalizado | 0.350 | 0.319 | 0.388 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.2798861008882521} | -0.020 | -0.033 | -0.008 |
| 43 | actual | 0.370 | 0.343 | 0.402 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.23373480677604672} | nan | nan | nan |
| 43 | normalizado | 0.350 | 0.319 | 0.388 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.2798861008882521} | -0.020 | -0.033 | -0.008 |
| 44 | actual | 0.370 | 0.343 | 0.402 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.23373480677604672} | nan | nan | nan |
| 44 | normalizado | 0.350 | 0.319 | 0.388 | 1.002 | {"base": 400, "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.2798861008882521} | -0.020 | -0.033 | -0.008 |

## desarrollo_media_semillas

| variante | plagdet | diferencia |
|---|---|---|
| actual | 0.370 | nan |
| normalizado | 0.350 | -0.020 |

## prueba

| variante_prueba | variante | plagdet | precision | recall | granularidad | ic95_inf | ic95_sup | diferencia | dif_inf | dif_sup |
|---|---|---|---|---|---|---|---|---|---|---|
| mismo_tema | actual | 0.402 | 0.371 | 0.438 | 1.000 | 0.358 | 0.442 | nan | nan | nan |
| otro_tema | actual | 0.471 | 0.398 | 0.577 | 1.000 | 0.428 | 0.509 | nan | nan | nan |
| mismo_tema | normalizado | 0.379 | 0.409 | 0.352 | 1.000 | 0.333 | 0.423 | -0.023 | -0.049 | 0.004 |
| otro_tema | normalizado | 0.481 | 0.452 | 0.514 | 1.000 | 0.443 | 0.519 | 0.010 | -0.009 | 0.030 |
