# Reporte de resultados: PAN 2026, cambios de estilo entre oraciones

Generado: 2026-11-28T02:29:21

> Los resultados propios se miden sobre **validación**; los oficiales sobre el **test** (sin etiquetas públicas). La comparación es orientativa.

## Datos usados

| nivel | particion | documentos | pares | prevalencia |
|---|---|---|---|---|
| easy | entrenamiento | 3000 | 155703 | 0.306 |
| easy | ajuste | 2000 | 107181 | 0.298 |
| easy | validacion | 2250 | 117435 | 0.303 |
| medium | entrenamiento | 3000 | 371986 | 0.043 |
| medium | ajuste | 2000 | 247843 | 0.044 |
| medium | validacion | 2250 | 278988 | 0.044 |
| hard | entrenamiento | 3000 | 170400 | 0.213 |
| hard | ajuste | 2000 | 108820 | 0.205 |
| hard | validacion | 2250 | 127380 | 0.212 |

## Comparación con los resultados oficiales (F1 macro)

| sistema | origen | easy | medium | hard | promedio |
|---|---|---|---|---|---|
| stylefusion | oficial PAN26 (test) - equipo | 1.000 | 0.767 | 0.775 | 0.847 |
| aimoment | oficial PAN26 (test) - equipo | 1.000 | 0.741 | 0.773 | 0.838 |
| ulille | oficial PAN26 (test) - equipo | 0.995 | 0.712 | 0.769 | 0.825 |
| spcrc | oficial PAN26 (test) - equipo | 0.993 | 0.722 | 0.757 | 0.824 |
| datateam-tug | oficial PAN26 (test) - equipo | 0.918 | 0.768 | 0.780 | 0.822 |
| holovchyk-ind | oficial PAN26 (test) - equipo | 0.972 | 0.699 | 0.733 | 0.801 |
| avocadobeans | oficial PAN26 (test) - equipo | 0.918 | 0.617 | 0.664 | 0.733 |
| supervisado_combinado | propio (validación) | 0.962 | 0.583 | 0.630 | 0.725 |
| rheaveauro | oficial PAN26 (test) - equipo | 0.997 | 0.558 | 0.580 | 0.712 |
| stitze | oficial PAN26 (test) - equipo | 0.999 | 0.536 | 0.441 | 0.659 |
| narrators | oficial PAN26 (test) - equipo | 0.968 | 0.560 | 0.447 | 0.658 |
| char_3gramas | propio (validación) | 0.716 | 0.522 | 0.564 | 0.601 |
| longitud | propio (validación) | 0.788 | 0.499 | 0.485 | 0.591 |
| tesis_publicada | propio (validación) | 0.785 | 0.499 | 0.485 | 0.590 |
| pos_frecuencias | propio (validación) | 0.672 | 0.515 | 0.544 | 0.577 |
| pos_levenshtein | propio (validación) | 0.672 | 0.508 | 0.530 | 0.570 |
| par_publicado | propio (validación) | 0.619 | 0.500 | 0.471 | 0.530 |
| tesis_pos_corregida | propio (validación) | 0.562 | 0.506 | 0.512 | 0.527 |
| predict_0 | propio (validación) | 0.411 | 0.489 | 0.441 | 0.447 |
| redblinkinglight | oficial PAN26 (test) - equipo | 0.410 | 0.489 | 0.441 | 0.447 |
| Baseline Predict 0 | oficial PAN26 (test) - baseline | 0.410 | 0.489 | 0.441 | 0.447 |
| predict_1 | propio (validación) | 0.232 | 0.042 | 0.175 | 0.150 |
| Baseline Predict 1 | oficial PAN26 (test) - baseline | 0.234 | 0.042 | 0.173 | 0.150 |

## Detalle por método (regla elegida en ajuste; IC 95 % bootstrap por documento)

`dif_vs_longitud` es la diferencia pareada frente a la línea base de longitud con la misma regla de decisión.

| nivel | metodo | regla | f1_macro | ic95_inf | ic95_sup | dif_vs_longitud | dif_ic95_inf | dif_ic95_sup | precision_cambio | recall_cambio |
|---|---|---|---|---|---|---|---|---|---|---|
| easy | supervisado_combinado | global | 0.962 | 0.960 | 0.964 | 0.174 | 0.169 | 0.179 | 0.951 | 0.944 |
| easy | longitud | global | 0.788 | 0.783 | 0.794 | 0.000 | 0.000 | 0.000 | 0.791 | 0.612 |
| easy | tesis_publicada | global | 0.785 | 0.780 | 0.791 | -0.003 | -0.004 | -0.002 | 0.774 | 0.619 |
| easy | char_3gramas | global | 0.716 | 0.711 | 0.721 | -0.072 | -0.080 | -0.064 | 0.605 | 0.604 |
| easy | pos_frecuencias | global | 0.672 | 0.667 | 0.677 | -0.116 | -0.125 | -0.108 | 0.544 | 0.541 |
| easy | pos_levenshtein | global | 0.672 | 0.666 | 0.677 | -0.117 | -0.122 | -0.111 | 0.530 | 0.572 |
| easy | par_publicado | global | 0.619 | 0.612 | 0.626 | -0.169 | -0.174 | -0.165 | 0.464 | 0.482 |
| easy | tesis_pos_corregida | global | 0.562 | 0.558 | 0.566 | -0.226 | -0.233 | -0.219 | 0.392 | 0.377 |
| easy | predict_0 | fija | 0.411 | 0.407 | 0.415 | -0.378 | -0.384 | -0.371 | 0.000 | 0.000 |
| easy | predict_1 | fija | 0.232 | 0.226 | 0.239 | -0.556 | -0.565 | -0.547 | 0.303 | 1.000 |
| hard | supervisado_combinado | global | 0.630 | 0.625 | 0.636 | 0.149 | 0.142 | 0.155 | 0.430 | 0.394 |
| hard | char_3gramas | global | 0.564 | 0.561 | 0.568 | 0.083 | 0.078 | 0.088 | 0.307 | 0.348 |
| hard | pos_frecuencias | global | 0.544 | 0.541 | 0.548 | 0.063 | 0.057 | 0.067 | 0.279 | 0.307 |
| hard | pos_levenshtein | global | 0.530 | 0.527 | 0.534 | 0.049 | 0.044 | 0.053 | 0.261 | 0.255 |
| hard | tesis_pos_corregida | documento | 0.512 | 0.509 | 0.515 | 0.026 | 0.023 | 0.031 | 0.231 | 0.229 |
| hard | longitud | documento | 0.485 | 0.482 | 0.488 | 0.000 | 0.000 | 0.000 | 0.188 | 0.165 |
| hard | tesis_publicada | documento | 0.485 | 0.482 | 0.488 | -0.000 | -0.001 | 0.000 | 0.188 | 0.164 |
| hard | par_publicado | documento | 0.471 | 0.468 | 0.474 | -0.014 | -0.018 | -0.011 | 0.162 | 0.113 |
| hard | predict_0 | fija | 0.441 | 0.438 | 0.443 | -0.041 | -0.045 | -0.038 | 0.000 | 0.000 |
| hard | predict_1 | fija | 0.175 | 0.171 | 0.180 | -0.306 | -0.312 | -0.301 | 0.212 | 1.000 |
| medium | supervisado_combinado | global | 0.583 | 0.578 | 0.588 | 0.085 | 0.080 | 0.091 | 0.228 | 0.177 |
| medium | char_3gramas | global | 0.522 | 0.519 | 0.525 | 0.024 | 0.021 | 0.028 | 0.081 | 0.109 |
| medium | pos_frecuencias | global | 0.515 | 0.513 | 0.518 | 0.018 | 0.014 | 0.021 | 0.070 | 0.091 |
| medium | pos_levenshtein | global | 0.508 | 0.506 | 0.510 | 0.010 | 0.007 | 0.013 | 0.058 | 0.077 |
| medium | tesis_pos_corregida | documento | 0.506 | 0.504 | 0.508 | 0.007 | 0.004 | 0.010 | 0.055 | 0.058 |
| medium | par_publicado | documento | 0.500 | 0.498 | 0.502 | 0.001 | -0.001 | 0.003 | 0.044 | 0.036 |
| medium | tesis_publicada | documento | 0.499 | 0.497 | 0.501 | 0.000 | -0.000 | 0.000 | 0.044 | 0.031 |
| medium | longitud | documento | 0.499 | 0.497 | 0.501 | 0.000 | 0.000 | 0.000 | 0.044 | 0.030 |
| medium | predict_0 | fija | 0.489 | 0.488 | 0.489 | -0.009 | -0.011 | -0.007 | 0.000 | 0.000 |
| medium | predict_1 | fija | 0.042 | 0.041 | 0.043 | -0.456 | -0.458 | -0.453 | 0.044 | 1.000 |

## Métodos

- **predict_0**: Trivial: nunca hay cambio
- **predict_1**: Trivial: siempre hay cambio
- **longitud**: |diferencia de longitud| (línea base)
- **par_publicado**: Score publicado en la tesis sobre el par (m+n)
- **pos_levenshtein**: Levenshtein normalizado entre secuencias POS
- **pos_frecuencias**: Frecuencias POS (1-2 gramas), coseno
- **char_3gramas**: 3-gramas de caracteres, coseno
- **tesis_pos_corregida**: Flujo de la tesis con distancia corregida
- **tesis_publicada**: Flujo de la tesis con el score publicado
- **supervisado_combinado**: Gradient boosting supervisado (referencia, no es la tesis)
