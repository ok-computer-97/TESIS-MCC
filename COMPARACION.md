# Comparación de enfoques

Generado con `uv run pan-estilo comparar`; no editar a mano. Cada tabla usa un único corpus y partición: **no compares cifras entre tablas**.

PAN26 se mide con F1 macro (azar = 0.50). PAN-PC-11 se mide con plagdet (marcar todo = 0.112). Las cifras publicadas por otros están en `PAN11.md` y `referencias/`.

## pan-pc-10 · PAN-PC-10 desarrollo (CV 10 por autor, equilibrado)

| enfoque | etiquetas | valor | ic95_inf | ic95_sup | precision | recall | granularidad | run_id |
|---|---|---|---|---|---|---|---|---|
| E6 palabras | entrena | 0.435 | 0.417 | 0.452 | 0.463 | 0.412 | 1.003 | 20261128-141920-pan10-desarrollo |
| E5 estilo | entrena | 0.425 | 0.405 | 0.443 | 0.470 | 0.388 | 1.001 | 20261128-141920-pan10-desarrollo |
| E2 compuerta | entrena | 0.394 | 0.372 | 0.414 | 0.395 | 0.395 | 1.001 | 20261128-141920-pan10-desarrollo |
| E0+E1 base 400 | entrena | 0.393 | 0.373 | 0.412 | 0.389 | 0.399 | 1.001 | 20261128-141920-pan10-desarrollo |
| E4 clases | entrena | 0.390 | 0.370 | 0.406 | 0.392 | 0.388 | 1.001 | 20261128-141920-pan10-desarrollo |
| E0+E1 base 200 | entrena | 0.388 | 0.370 | 0.404 | 0.388 | 0.393 | 1.009 | 20261128-141920-pan10-desarrollo |
| E3 multi | entrena | 0.386 | 0.367 | 0.403 | 0.386 | 0.386 | 1.001 | 20261128-141920-pan10-desarrollo |
| E6 palabras | entrena | 0.383 | 0.365 | 0.402 | 0.425 | 0.349 | 1.000 | 20261128-133108-pan10-desarrollo |
| E5 estilo | entrena | 0.378 | 0.360 | 0.396 | 0.428 | 0.339 | 1.000 | 20261128-133108-pan10-desarrollo |
| E4 clases | entrena | 0.353 | 0.334 | 0.371 | 0.370 | 0.338 | 1.000 | 20261128-133108-pan10-desarrollo |
| E3 multi | entrena | 0.353 | 0.334 | 0.372 | 0.353 | 0.353 | 1.000 | 20261128-133108-pan10-desarrollo |
| E2 compuerta | entrena | 0.350 | 0.328 | 0.371 | 0.345 | 0.355 | 1.000 | 20261128-133108-pan10-desarrollo |
| E0+E1 base 1000 | entrena | 0.339 | 0.320 | 0.358 | 0.345 | 0.334 | 1.000 | 20261128-141920-pan10-desarrollo |
| E1 posproceso | entrena | 0.339 | 0.320 | 0.358 | 0.345 | 0.334 | 1.000 | 20261128-133108-pan10-desarrollo |
| E0 base 1000 | entrena | 0.310 | 0.292 | 0.327 | 0.343 | 0.310 | 1.071 | 20261128-133108-pan10-desarrollo |
| E0 base 400 | entrena | 0.300 | 0.284 | 0.314 | 0.347 | 0.399 | 1.359 | 20261128-133108-pan10-desarrollo |
| E0 base 200 | entrena | 0.227 | 0.217 | 0.239 | 0.369 | 0.341 | 1.945 | 20261128-133108-pan10-desarrollo |

## pan-pc-11 · PAN-PC-11 (CV 10 por autor)

| enfoque | etiquetas | valor | ic95_inf | ic95_sup | precision | recall | granularidad | run_id |
|---|---|---|---|---|---|---|---|---|
| supervisado | entrena | 0.292 | 0.282 | 0.303 | 0.347 | 0.325 | 1.217 | 20261128-105216-pan11 |
| propuesta | solo elige umbral/variante | 0.238 | 0.226 | 0.249 | 0.262 | 0.235 | 1.059 | 20261128-105216-pan11 |
| stamatatos_2009 | no usa | 0.174 | 0.165 | 0.182 | 0.148 | 0.430 | 1.407 | 20261128-105216-pan11 |
| longitud | solo elige umbral/variante | 0.123 | 0.115 | 0.131 | 0.103 | 0.179 | 1.091 | 20261128-105216-pan11 |
| marcar_todo | no usa | 0.112 | 0.107 | 0.116 | 0.059 | 1.000 | 1.000 | 20261128-105216-pan11 |
| marcar_al_azar | no usa | 0.062 | 0.059 | 0.065 | 0.060 | 0.214 | 1.858 | 20261128-105216-pan11 |
| tesis_publicada_unida | solo elige umbral/variante | 0.042 | 0.040 | 0.044 | 0.069 | 0.145 | 3.697 | 20261128-111703-pan11-complemento |
| tesis_publicada | solo elige umbral/variante | 0.041 | 0.039 | 0.043 | 0.089 | 0.090 | 3.522 | 20261128-105216-pan11 |
| tesis_corregida_unida | solo elige umbral/variante | 0.036 | 0.034 | 0.038 | 0.057 | 0.403 | 5.922 | 20261128-111703-pan11-complemento |
| tesis_corregida | solo elige umbral/variante | 0.031 | 0.030 | 0.033 | 0.078 | 0.243 | 12.540 | 20261128-105216-pan11 |

## pan-pc-11 · PAN-PC-11 (ajustado solo en PAN-PC-10)

| enfoque | etiquetas | valor | ic95_inf | ic95_sup | precision | recall | granularidad | run_id |
|---|---|---|---|---|---|---|---|---|
| estilo_palabras | entrena | 0.385 | 0.372 | 0.399 | 0.510 | 0.310 | 1.000 | 20261128-223713-pan10-final |
| solo_estilo | entrena | 0.372 | 0.358 | 0.386 | 0.509 | 0.294 | 1.001 | 20261128-223713-pan10-final |
| oberreuter_replica | solo elige umbral/variante | 0.237 | 0.228 | 0.246 | 0.216 | 0.365 | 1.209 | 20261128-223713-pan10-final |
| propuesta_pan10 | solo elige umbral/variante | 0.230 | 0.218 | 0.242 | 0.376 | 0.179 | 1.075 | 20261128-223713-pan10-final |
| stamatatos_2009 | no usa | 0.174 | 0.165 | 0.182 | 0.148 | 0.430 | 1.407 | 20261128-223713-pan10-final |

## pan26 · train[7000:9250]

| enfoque | etiquetas | run_id | easy | hard | medium |
|---|---|---|---|---|---|
| supervisado | entrena | retro-propuesta-v2 | 0.964 | 0.631 | 0.585 |
| v1 | solo elige umbral/variante | retro-propuesta-v2 | 0.813 | 0.586 | 0.552 |
| v2 | solo elige umbral/variante | retro-propuesta-v2 | 0.813 | 0.586 | 0.552 |
| char_3gramas | solo elige umbral/variante | retro-propuesta-v2 | 0.718 | 0.568 | 0.523 |
| longitud | solo elige umbral/variante | retro-propuesta-v2 | 0.788 | 0.488 | 0.499 |
| predict_0 | no usa | retro-propuesta-v2 | 0.410 | 0.441 | 0.489 |

## pan26 · train[9250:10500]

| enfoque | etiquetas | run_id | easy | hard | medium |
|---|---|---|---|---|---|
| gbm_completo | entrena | 20261128-101848-supervisado-pan26 | 0.968 | 0.638 | 0.597 |
| gbm_basico | entrena | 20261128-101848-supervisado-pan26 | 0.962 | 0.631 | 0.585 |
| supervisado_anterior | entrena | 20261128-101848-supervisado-pan26 | 0.961 | 0.630 | 0.585 |
| gbm_distancias | entrena | 20261128-101848-supervisado-pan26 | 0.924 | 0.603 | 0.556 |
| lr_distancias | entrena | 20261128-101848-supervisado-pan26 | 0.905 | 0.598 | 0.557 |
| v1 | solo elige umbral/variante | 20261128-101848-supervisado-pan26 | 0.813 | 0.583 | 0.550 |
| char_3gramas | solo elige umbral/variante | 20261128-101848-supervisado-pan26 | 0.719 | 0.564 | 0.523 |

## pan26 · validation

| enfoque | etiquetas | run_id | easy | hard | medium |
|---|---|---|---|---|---|
| gbm_completo | entrena | 20261128-101848-supervisado-pan26 | 0.969 | 0.640 | 0.598 |
| gbm_basico | entrena | 20261128-101848-supervisado-pan26 | 0.963 | 0.630 | 0.586 |
| supervisado_anterior | entrena | 20261128-101848-supervisado-pan26 | 0.962 | 0.630 | 0.584 |
| gbm_distancias | entrena | 20261128-101848-supervisado-pan26 | 0.926 | 0.602 | 0.553 |
| lr_distancias | entrena | 20261128-101848-supervisado-pan26 | 0.905 | 0.598 | 0.553 |
| v1 | solo elige umbral/variante | 20261128-101848-supervisado-pan26 | 0.814 | 0.586 | 0.548 |
| propuesta (fronteras) | solo elige umbral/variante | retro-propuesta | 0.814 | 0.585 | 0.549 |
| char_3gramas | solo elige umbral/variante | 20261128-101848-supervisado-pan26 | 0.716 | 0.565 | 0.522 |
| propuesta (agrupamiento) | solo elige umbral/variante | retro-propuesta | 0.559 | 0.512 | 0.524 |
| tesis_pos_corregida · global | solo elige umbral/variante | retro-evaluar | 0.562 | 0.512 | 0.507 |
| tesis_pos_corregida · documento | solo elige umbral/variante | retro-evaluar | 0.550 | 0.512 | 0.506 |
| longitud · documento | solo elige umbral/variante | retro-evaluar | 0.717 | 0.485 | 0.499 |
| tesis_publicada · documento | solo elige umbral/variante | retro-evaluar | 0.717 | 0.485 | 0.499 |
| tesis_publicada · global | solo elige umbral/variante | retro-evaluar | 0.785 | 0.482 | 0.498 |
| longitud · global | solo elige umbral/variante | retro-evaluar | 0.788 | 0.482 | 0.498 |
| predict_0 · fija | no usa | retro-evaluar | 0.411 | 0.441 | 0.489 |

## Corridas incluidas

| run_id | fecha | sha_codigo | sha_lock | notas |
|---|---|---|---|---|
| 20261128-101848-supervisado-pan26 | 2026-11-28T10:18:48 | 209f666ade7c705f | 243d94ca71082c40 |  |
| 20261128-105216-pan11 | 2026-11-28T10:52:16 | 8510d7caa47d6cae | 243d94ca71082c40 |  |
| 20261128-111703-pan11-complemento | 2026-11-28T11:17:03 | 5e510601280aefcd | 243d94ca71082c40 |  |
| 20261128-133108-pan10-desarrollo | 2026-11-28T13:31:08 | ef73bd75d07adf73 | 243d94ca71082c40 |  |
| 20261128-141920-pan10-desarrollo | 2026-11-28T14:19:20 | 47e62ba2ceed94fc | 243d94ca71082c40 |  |
| 20261128-223713-pan10-final | 2026-11-28T22:37:13 | 47e62ba2ceed94fc | 243d94ca71082c40 |  |
| retro-evaluar |  |  |  | importada; el código no se capturó al ejecutarla |
| retro-propuesta |  |  |  | importada; el código no se capturó al ejecutarla |
| retro-propuesta-v2 |  |  |  | importada; el código no se capturó al ejecutarla |
