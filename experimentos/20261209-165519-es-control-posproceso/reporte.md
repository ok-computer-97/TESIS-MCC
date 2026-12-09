# Posprocesamiento y localización (C4)

Enmienda 5 de `PROPUESTA_ES.md`. **Análisis exploratorio**, posterior a la prueba final; no cambia el veredicto registrado.

Posprocesado común elegido en desarrollo: hueco 10000, mínimo 4000 caracteres.

## eleccion_comun_desarrollo

| hueco | minimo | propuesta | propuesta_sin_gramatical | oberreuter_replica | stamatatos_2009 | media |
|---|---|---|---|---|---|---|
| 0 | 0 | 0.295 | 0.288 | 0.259 | 0.179 | 0.255 |
| 0 | 1500 | 0.295 | 0.288 | 0.260 | 0.198 | 0.260 |
| 0 | 4000 | 0.331 | 0.335 | 0.225 | 0.167 | 0.264 |
| 2000 | 0 | 0.327 | 0.316 | 0.281 | 0.201 | 0.281 |
| 2000 | 1500 | 0.327 | 0.316 | 0.281 | 0.223 | 0.287 |
| 2000 | 4000 | 0.351 | 0.345 | 0.259 | 0.243 | 0.300 |
| 10000 | 0 | 0.351 | 0.347 | 0.295 | 0.224 | 0.304 |
| 10000 | 1500 | 0.351 | 0.347 | 0.295 | 0.235 | 0.307 |
| 10000 | 4000 | 0.362 | 0.351 | 0.292 | 0.237 | 0.310 |

## resultados

| condicion | variante | metodo | plagdet | precision | recall | granularidad | ic95_inf | ic95_sup | eleccion |
|---|---|---|---|---|---|---|---|---|---|
| nativa | mismo_tema | propuesta | 0.402 | 0.371 | 0.438 | 1.000 | 0.358 | 0.442 | {"base": 400, "multi": false, "clases": true, "grupos": ["gramatical", "funcionales", "caracteres", "puntuacion", "oraciones", "estilometria", "palabras"], "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.23373480677604672} |
| nativa | mismo_tema | propuesta_sin_gramatical | 0.392 | 0.388 | 0.396 | 1.000 | 0.347 | 0.432 | {"base": 400, "multi": false, "clases": true, "grupos": ["funcionales", "caracteres", "puntuacion", "oraciones", "estilometria", "palabras"], "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.2523582518100738} |
| nativa | mismo_tema | oberreuter_replica | 0.296 | 0.294 | 0.380 | 1.177 | 0.260 | 0.329 | {} |
| nativa | mismo_tema | stamatatos_2009 | 0.201 | 0.165 | 0.497 | 1.353 | 0.176 | 0.225 | {} |
| nativa | otro_tema | propuesta | 0.471 | 0.398 | 0.577 | 1.000 | 0.428 | 0.509 | {"base": 400, "multi": false, "clases": true, "grupos": ["gramatical", "funcionales", "caracteres", "puntuacion", "oraciones", "estilometria", "palabras"], "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.23373480677604672} |
| nativa | otro_tema | propuesta_sin_gramatical | 0.478 | 0.424 | 0.548 | 1.000 | 0.436 | 0.515 | {"base": 400, "multi": false, "clases": true, "grupos": ["funcionales", "caracteres", "puntuacion", "oraciones", "estilometria", "palabras"], "suavizado": 3, "hueco": 10000, "minimo": 4000, "umbral": 0.2523582518100738} |
| nativa | otro_tema | oberreuter_replica | 0.361 | 0.307 | 0.504 | 1.082 | 0.322 | 0.395 | {} |
| nativa | otro_tema | stamatatos_2009 | 0.225 | 0.178 | 0.604 | 1.335 | 0.199 | 0.250 | {} |
| sin_posproceso | mismo_tema | propuesta | 0.327 | 0.329 | 0.422 | 1.187 | 0.294 | 0.360 | {"base": 400, "suavizado": 1, "hueco": 0, "minimo": 0, "umbral": 0.3020224833488463} |
| sin_posproceso | mismo_tema | propuesta_sin_gramatical | 0.327 | 0.301 | 0.453 | 1.151 | 0.292 | 0.363 | {"base": 400, "suavizado": 1, "hueco": 0, "minimo": 0, "umbral": 0.27570445656776427} |
| sin_posproceso | mismo_tema | oberreuter_replica | 0.296 | 0.294 | 0.380 | 1.177 | 0.260 | 0.329 | {} |
| sin_posproceso | mismo_tema | stamatatos_2009 | 0.201 | 0.165 | 0.497 | 1.353 | 0.176 | 0.225 | {} |
| sin_posproceso | otro_tema | propuesta | 0.392 | 0.348 | 0.566 | 1.141 | 0.358 | 0.425 | {"base": 400, "suavizado": 1, "hueco": 0, "minimo": 0, "umbral": 0.3020224833488463} |
| sin_posproceso | otro_tema | propuesta_sin_gramatical | 0.378 | 0.319 | 0.592 | 1.142 | 0.342 | 0.412 | {"base": 400, "suavizado": 1, "hueco": 0, "minimo": 0, "umbral": 0.27570445656776427} |
| sin_posproceso | otro_tema | oberreuter_replica | 0.361 | 0.307 | 0.504 | 1.082 | 0.322 | 0.395 | {} |
| sin_posproceso | otro_tema | stamatatos_2009 | 0.225 | 0.178 | 0.604 | 1.335 | 0.199 | 0.250 | {} |
| comun | mismo_tema | propuesta | 0.394 | 0.364 | 0.428 | 1.000 | 0.347 | 0.434 | {"base": 400, "suavizado": 1, "hueco": 10000, "minimo": 4000, "umbral": 0.2745104503631589} |
| comun | mismo_tema | propuesta_sin_gramatical | 0.397 | 0.373 | 0.424 | 1.000 | 0.355 | 0.438 | {"base": 400, "suavizado": 1, "hueco": 10000, "minimo": 4000, "umbral": 0.27570445656776427} |
| comun | mismo_tema | oberreuter_replica | 0.355 | 0.342 | 0.369 | 1.000 | 0.311 | 0.397 | {} |
| comun | mismo_tema | stamatatos_2009 | 0.273 | 0.174 | 0.627 | 1.000 | 0.236 | 0.311 | {} |
| comun | otro_tema | propuesta | 0.477 | 0.405 | 0.582 | 1.000 | 0.438 | 0.513 | {"base": 400, "suavizado": 1, "hueco": 10000, "minimo": 4000, "umbral": 0.2745104503631589} |
| comun | otro_tema | propuesta_sin_gramatical | 0.472 | 0.398 | 0.579 | 1.000 | 0.429 | 0.511 | {"base": 400, "suavizado": 1, "hueco": 10000, "minimo": 4000, "umbral": 0.27570445656776427} |
| comun | otro_tema | oberreuter_replica | 0.398 | 0.354 | 0.453 | 1.000 | 0.354 | 0.435 | {} |
| comun | otro_tema | stamatatos_2009 | 0.289 | 0.183 | 0.693 | 1.000 | 0.248 | 0.327 | {} |

## localizacion

| condicion | variante | metodo | exceso_caracteres_total | exceso_por_documento | fraccion_marcada_fuera | error_inicio_mediana | error_inicio_p90 | error_fin_mediana | error_fin_p90 | segmentos_falsos_por_documento | largo_segmento_falso_mediana | triaje_sensibilidad | triaje_especificidad | triaje_precision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| nativa | mismo_tema | propuesta | 2126490 | 7088.300 | 0.652 | 3746.000 | 41713.900 | 2870.500 | 29605.800 | 0.283 | 8465.000 | 0.700 | 0.713 | 0.710 |
| nativa | mismo_tema | propuesta_sin_gramatical | 1908340 | 6361.133 | 0.640 | 3510.000 | 41440.500 | 1877.500 | 30128.500 | 0.253 | 7010.500 | 0.647 | 0.733 | 0.708 |
| nativa | mismo_tema | oberreuter_replica | 1712434 | 5708.113 | 0.665 | 694.000 | 3341.400 | 714.000 | 3698.200 | 1.210 | 3322.000 | 0.900 | 0.227 | 0.538 |
| nativa | mismo_tema | stamatatos_2009 | 3233097 | 10776.990 | 0.787 | 637.000 | 2935.600 | 625.000 | 3066.700 | 4.400 | 1870.000 | 0.987 | 0.047 | 0.509 |
| nativa | otro_tema | propuesta | 2387301 | 7957.670 | 0.629 | 3017.500 | 32310.000 | 2414.000 | 23438.500 | 0.270 | 8946.000 | 0.780 | 0.713 | 0.731 |
| nativa | otro_tema | propuesta_sin_gramatical | 2123441 | 7078.137 | 0.608 | 2206.000 | 29311.400 | 1916.000 | 22760.800 | 0.253 | 6913.000 | 0.773 | 0.733 | 0.744 |
| nativa | otro_tema | oberreuter_replica | 1726757 | 5755.857 | 0.627 | 526.000 | 3067.000 | 700.000 | 4671.000 | 1.173 | 3286.000 | 0.933 | 0.227 | 0.547 |
| nativa | otro_tema | stamatatos_2009 | 3116879 | 10389.597 | 0.750 | 558.000 | 2715.500 | 460.000 | 2488.000 | 4.253 | 1831.500 | 0.993 | 0.047 | 0.510 |
| sin_posproceso | mismo_tema | propuesta | 1515501 | 5051.670 | 0.591 | 605.000 | 2722.500 | 577.500 | 3733.300 | 1.077 | 3139.000 | 0.840 | 0.580 | 0.667 |
| sin_posproceso | mismo_tema | propuesta_sin_gramatical | 1728889 | 5762.963 | 0.609 | 606.000 | 3368.500 | 674.000 | 3099.500 | 1.207 | 3104.500 | 0.853 | 0.493 | 0.627 |
| sin_posproceso | mismo_tema | oberreuter_replica | 1712434 | 5708.113 | 0.665 | 694.000 | 3341.400 | 714.000 | 3698.200 | 1.210 | 3322.000 | 0.900 | 0.227 | 0.538 |
| sin_posproceso | mismo_tema | stamatatos_2009 | 3233097 | 10776.990 | 0.787 | 637.000 | 2935.600 | 625.000 | 3066.700 | 4.400 | 1870.000 | 0.987 | 0.047 | 0.509 |
| sin_posproceso | otro_tema | propuesta | 1629170 | 5430.567 | 0.549 | 591.500 | 3149.900 | 595.000 | 3649.600 | 1.083 | 3139.000 | 0.920 | 0.580 | 0.687 |
| sin_posproceso | otro_tema | propuesta_sin_gramatical | 1868942 | 6229.807 | 0.578 | 537.500 | 2893.800 | 601.000 | 3134.600 | 1.253 | 3108.000 | 0.887 | 0.493 | 0.636 |
| sin_posproceso | otro_tema | oberreuter_replica | 1726757 | 5755.857 | 0.627 | 526.000 | 3067.000 | 700.000 | 4671.000 | 1.173 | 3286.000 | 0.933 | 0.227 | 0.547 |
| sin_posproceso | otro_tema | stamatatos_2009 | 3116879 | 10389.597 | 0.750 | 558.000 | 2715.500 | 460.000 | 2488.000 | 4.253 | 1831.500 | 0.993 | 0.047 | 0.510 |
| comun | mismo_tema | propuesta | 2238673 | 7462.243 | 0.666 | 5696.500 | 42375.100 | 3897.500 | 33257.500 | 0.263 | 9327.000 | 0.660 | 0.707 | 0.692 |
| comun | mismo_tema | propuesta_sin_gramatical | 2163972 | 7213.240 | 0.660 | 5106.000 | 39742.400 | 2745.000 | 29753.000 | 0.260 | 7970.500 | 0.673 | 0.720 | 0.706 |
| comun | mismo_tema | oberreuter_replica | 2052290 | 6840.967 | 0.694 | 1810.000 | 15842.000 | 1319.000 | 12130.000 | 0.360 | 11179.000 | 0.747 | 0.487 | 0.593 |
| comun | mismo_tema | stamatatos_2009 | 6369728 | 21232.427 | 0.845 | 7293.000 | 24060.000 | 6803.000 | 21276.000 | 0.813 | 13790.000 | 0.973 | 0.073 | 0.512 |
| comun | otro_tema | propuesta | 2436555 | 8121.850 | 0.635 | 3894.000 | 32344.200 | 3505.000 | 23571.000 | 0.270 | 9578.000 | 0.780 | 0.707 | 0.727 |
| comun | otro_tema | propuesta_sin_gramatical | 2519806 | 8399.353 | 0.645 | 5261.500 | 32582.600 | 3512.500 | 23430.800 | 0.263 | 8753.000 | 0.780 | 0.720 | 0.736 |
| comun | otro_tema | oberreuter_replica | 2124771 | 7082.570 | 0.678 | 1772.500 | 17689.600 | 1779.000 | 15366.400 | 0.353 | 11232.500 | 0.767 | 0.487 | 0.599 |
| comun | otro_tema | stamatatos_2009 | 6309263 | 21030.877 | 0.831 | 7126.000 | 25531.400 | 6852.000 | 20572.600 | 0.773 | 14833.500 | 0.987 | 0.073 | 0.516 |

## contrastes

| variante | condicion | contraste | diferencia | dif_inf | dif_sup |
|---|---|---|---|---|---|
| mismo_tema | nativa | propuesta − oberreuter_replica | 0.106 | 0.071 | 0.140 |
| mismo_tema | nativa | propuesta − stamatatos_2009 | 0.201 | 0.162 | 0.234 |
| mismo_tema | nativa | propuesta − propuesta_sin_gramatical | 0.009 | -0.011 | 0.032 |
| mismo_tema | sin_posproceso | propuesta − oberreuter_replica | 0.032 | 0.003 | 0.061 |
| mismo_tema | sin_posproceso | propuesta − stamatatos_2009 | 0.127 | 0.098 | 0.157 |
| mismo_tema | sin_posproceso | propuesta − propuesta_sin_gramatical | 0.000 | -0.013 | 0.013 |
| mismo_tema | comun | propuesta − oberreuter_replica | 0.038 | 0.001 | 0.075 |
| mismo_tema | comun | propuesta − stamatatos_2009 | 0.121 | 0.076 | 0.164 |
| mismo_tema | comun | propuesta − propuesta_sin_gramatical | -0.003 | -0.026 | 0.018 |
| otro_tema | nativa | propuesta − oberreuter_replica | 0.111 | 0.074 | 0.146 |
| otro_tema | nativa | propuesta − stamatatos_2009 | 0.246 | 0.212 | 0.281 |
| otro_tema | nativa | propuesta − propuesta_sin_gramatical | -0.007 | -0.026 | 0.010 |
| otro_tema | sin_posproceso | propuesta − oberreuter_replica | 0.032 | 0.002 | 0.064 |
| otro_tema | sin_posproceso | propuesta − stamatatos_2009 | 0.167 | 0.141 | 0.197 |
| otro_tema | sin_posproceso | propuesta − propuesta_sin_gramatical | 0.015 | 0.001 | 0.028 |
| otro_tema | comun | propuesta − oberreuter_replica | 0.080 | 0.043 | 0.115 |
| otro_tema | comun | propuesta − stamatatos_2009 | 0.188 | 0.152 | 0.221 |
| otro_tema | comun | propuesta − propuesta_sin_gramatical | 0.006 | -0.016 | 0.026 |

## sensibilidad_prueba

| variante | metodo | hueco | minimo | plagdet | precision | recall | granularidad | ic95_inf | ic95_sup |
|---|---|---|---|---|---|---|---|---|---|
| mismo_tema | propuesta | 0 | 0 | 0.327 | 0.329 | 0.422 | 1.187 | 0.294 | 0.360 |
| mismo_tema | oberreuter_replica | 0 | 0 | 0.296 | 0.294 | 0.380 | 1.177 | 0.260 | 0.329 |
| mismo_tema | stamatatos_2009 | 0 | 0 | 0.201 | 0.165 | 0.497 | 1.353 | 0.176 | 0.225 |
| mismo_tema | propuesta | 0 | 1500 | 0.327 | 0.329 | 0.422 | 1.187 | 0.294 | 0.360 |
| mismo_tema | oberreuter_replica | 0 | 1500 | 0.296 | 0.294 | 0.380 | 1.177 | 0.260 | 0.329 |
| mismo_tema | stamatatos_2009 | 0 | 1500 | 0.216 | 0.182 | 0.419 | 1.254 | 0.190 | 0.241 |
| mismo_tema | propuesta | 0 | 4000 | 0.310 | 0.469 | 0.257 | 1.103 | 0.267 | 0.352 |
| mismo_tema | oberreuter_replica | 0 | 4000 | 0.277 | 0.379 | 0.237 | 1.072 | 0.235 | 0.314 |
| mismo_tema | stamatatos_2009 | 0 | 4000 | 0.220 | 0.375 | 0.167 | 1.071 | 0.184 | 0.257 |
| mismo_tema | propuesta | 2000 | 0 | 0.354 | 0.314 | 0.428 | 1.030 | 0.318 | 0.390 |
| mismo_tema | oberreuter_replica | 2000 | 0 | 0.317 | 0.292 | 0.382 | 1.064 | 0.279 | 0.352 |
| mismo_tema | stamatatos_2009 | 2000 | 0 | 0.232 | 0.164 | 0.531 | 1.113 | 0.202 | 0.259 |
| mismo_tema | propuesta | 2000 | 1500 | 0.354 | 0.314 | 0.428 | 1.030 | 0.318 | 0.390 |
| mismo_tema | oberreuter_replica | 2000 | 1500 | 0.317 | 0.292 | 0.382 | 1.064 | 0.279 | 0.352 |
| mismo_tema | stamatatos_2009 | 2000 | 1500 | 0.245 | 0.178 | 0.486 | 1.089 | 0.214 | 0.274 |
| mismo_tema | propuesta | 2000 | 4000 | 0.368 | 0.437 | 0.327 | 1.021 | 0.323 | 0.411 |
| mismo_tema | oberreuter_replica | 2000 | 4000 | 0.307 | 0.376 | 0.265 | 1.016 | 0.266 | 0.346 |
| mismo_tema | stamatatos_2009 | 2000 | 4000 | 0.267 | 0.230 | 0.330 | 1.025 | 0.231 | 0.302 |
| mismo_tema | propuesta | 10000 | 0 | 0.377 | 0.321 | 0.459 | 1.000 | 0.336 | 0.415 |
| mismo_tema | oberreuter_replica | 10000 | 0 | 0.337 | 0.282 | 0.418 | 1.000 | 0.296 | 0.377 |
| mismo_tema | stamatatos_2009 | 10000 | 0 | 0.271 | 0.169 | 0.678 | 1.000 | 0.234 | 0.308 |
| mismo_tema | propuesta | 10000 | 1500 | 0.377 | 0.321 | 0.459 | 1.000 | 0.336 | 0.415 |
| mismo_tema | oberreuter_replica | 10000 | 1500 | 0.337 | 0.282 | 0.418 | 1.000 | 0.296 | 0.377 |
| mismo_tema | stamatatos_2009 | 10000 | 1500 | 0.280 | 0.177 | 0.670 | 1.000 | 0.244 | 0.317 |
| mismo_tema | propuesta | 10000 | 4000 | 0.387 | 0.385 | 0.390 | 1.000 | 0.343 | 0.427 |
| mismo_tema | oberreuter_replica | 10000 | 4000 | 0.355 | 0.342 | 0.369 | 1.000 | 0.311 | 0.397 |
| mismo_tema | stamatatos_2009 | 10000 | 4000 | 0.273 | 0.174 | 0.627 | 1.000 | 0.236 | 0.311 |
| otro_tema | propuesta | 0 | 0 | 0.392 | 0.348 | 0.566 | 1.141 | 0.358 | 0.425 |
| otro_tema | oberreuter_replica | 0 | 0 | 0.361 | 0.307 | 0.504 | 1.082 | 0.322 | 0.395 |
| otro_tema | stamatatos_2009 | 0 | 0 | 0.225 | 0.178 | 0.604 | 1.335 | 0.199 | 0.250 |
| otro_tema | propuesta | 0 | 1500 | 0.392 | 0.348 | 0.566 | 1.141 | 0.358 | 0.425 |
| otro_tema | oberreuter_replica | 0 | 1500 | 0.361 | 0.307 | 0.504 | 1.082 | 0.322 | 0.395 |
| otro_tema | stamatatos_2009 | 0 | 1500 | 0.262 | 0.212 | 0.543 | 1.244 | 0.232 | 0.289 |
| otro_tema | propuesta | 0 | 4000 | 0.434 | 0.514 | 0.408 | 1.067 | 0.394 | 0.474 |
| otro_tema | oberreuter_replica | 0 | 4000 | 0.363 | 0.414 | 0.332 | 1.021 | 0.322 | 0.403 |
| otro_tema | stamatatos_2009 | 0 | 4000 | 0.285 | 0.451 | 0.223 | 1.065 | 0.244 | 0.326 |
| otro_tema | propuesta | 2000 | 0 | 0.426 | 0.352 | 0.570 | 1.028 | 0.390 | 0.460 |
| otro_tema | oberreuter_replica | 2000 | 0 | 0.379 | 0.315 | 0.507 | 1.035 | 0.340 | 0.415 |
| otro_tema | stamatatos_2009 | 2000 | 0 | 0.257 | 0.177 | 0.624 | 1.101 | 0.225 | 0.286 |
| otro_tema | propuesta | 2000 | 1500 | 0.426 | 0.352 | 0.570 | 1.028 | 0.390 | 0.460 |
| otro_tema | oberreuter_replica | 2000 | 1500 | 0.379 | 0.315 | 0.507 | 1.035 | 0.340 | 0.415 |
| otro_tema | stamatatos_2009 | 2000 | 1500 | 0.288 | 0.204 | 0.586 | 1.072 | 0.254 | 0.319 |
| otro_tema | propuesta | 2000 | 4000 | 0.464 | 0.482 | 0.450 | 1.005 | 0.421 | 0.504 |
| otro_tema | oberreuter_replica | 2000 | 4000 | 0.387 | 0.410 | 0.369 | 1.006 | 0.344 | 0.429 |
| otro_tema | stamatatos_2009 | 2000 | 4000 | 0.310 | 0.265 | 0.397 | 1.034 | 0.274 | 0.345 |
| otro_tema | propuesta | 10000 | 0 | 0.447 | 0.355 | 0.603 | 1.000 | 0.404 | 0.482 |
| otro_tema | oberreuter_replica | 10000 | 0 | 0.389 | 0.307 | 0.531 | 1.000 | 0.349 | 0.427 |
| otro_tema | stamatatos_2009 | 10000 | 0 | 0.276 | 0.169 | 0.739 | 1.000 | 0.238 | 0.312 |
| otro_tema | propuesta | 10000 | 1500 | 0.447 | 0.355 | 0.603 | 1.000 | 0.404 | 0.482 |
| otro_tema | oberreuter_replica | 10000 | 1500 | 0.389 | 0.307 | 0.531 | 1.000 | 0.349 | 0.427 |
| otro_tema | stamatatos_2009 | 10000 | 1500 | 0.287 | 0.179 | 0.728 | 1.000 | 0.248 | 0.323 |
| otro_tema | propuesta | 10000 | 4000 | 0.479 | 0.435 | 0.533 | 1.000 | 0.436 | 0.516 |
| otro_tema | oberreuter_replica | 10000 | 4000 | 0.398 | 0.354 | 0.453 | 1.000 | 0.354 | 0.435 |
| otro_tema | stamatatos_2009 | 10000 | 4000 | 0.289 | 0.183 | 0.693 | 1.000 | 0.248 | 0.327 |
