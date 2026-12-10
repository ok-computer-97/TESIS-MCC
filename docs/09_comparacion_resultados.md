# Comparación de enfoques

Generado con `uv run pan-estilo comparar`; no editar a mano. Cada tabla usa un único corpus y partición: **no compares cifras entre tablas**.

PAN26 se mide con F1 macro (azar = 0.50). PAN-PC-11 se mide con plagdet (marcar todo = 0.112). Cifras publicadas por otros: `05_pan_pc11_evaluacion.md`, `04_pan_pc10_desarrollo.md` y `referencias/`. Conjunto en español: `02_corpus_tesis_espanol.md`.

## es-tesis · español desarrollo (CV 5 grupos, mismo_tema)

| enfoque | etiquetas | valor | ic95_inf | ic95_sup | precision | recall | granularidad | run_id |
|---|---|---|---|---|---|---|---|---|
| pasos | entrena | 0.370 | 0.344 | 0.396 | 0.343 | 0.402 | 1.002 | 20261129-113106-es-propuesta-desarrollo |
| ablacion | entrena | 0.369 | 0.345 | 0.394 | 0.348 | 0.395 | 1.002 | 20261129-113106-es-propuesta-desarrollo |
| ablacion | entrena | 0.361 | 0.335 | 0.386 | 0.341 | 0.384 | 1.002 | 20261129-113106-es-propuesta-desarrollo |
| ablacion | entrena | 0.356 | 0.331 | 0.382 | 0.348 | 0.367 | 1.002 | 20261129-113106-es-propuesta-desarrollo |
| ablacion | entrena | 0.355 | 0.330 | 0.381 | 0.321 | 0.400 | 1.002 | 20261129-113106-es-propuesta-desarrollo |
| pasos | entrena | 0.355 | 0.332 | 0.380 | 0.307 | 0.424 | 1.006 | 20261129-113106-es-propuesta-desarrollo |
| pasos | entrena | 0.354 | 0.328 | 0.380 | 0.318 | 0.399 | 1.000 | 20261129-113106-es-propuesta-desarrollo |
| ablacion | entrena | 0.353 | 0.329 | 0.377 | 0.316 | 0.401 | 1.002 | 20261129-113106-es-propuesta-desarrollo |
| ablacion | entrena | 0.352 | 0.327 | 0.376 | 0.300 | 0.428 | 1.004 | 20261129-113106-es-propuesta-desarrollo |
| ablacion | entrena | 0.350 | 0.325 | 0.375 | 0.302 | 0.418 | 1.002 | 20261129-113106-es-propuesta-desarrollo |
| pasos | entrena | 0.350 | 0.326 | 0.374 | 0.313 | 0.398 | 1.002 | 20261129-113106-es-propuesta-desarrollo |
| pasos | entrena | 0.337 | 0.309 | 0.366 | 0.286 | 0.411 | 1.002 | 20261129-113106-es-propuesta-desarrollo |
| ablacion | entrena | 0.322 | 0.295 | 0.348 | 0.283 | 0.374 | 1.002 | 20261129-113106-es-propuesta-desarrollo |
| ablacion | entrena | 0.287 | 0.262 | 0.311 | 0.233 | 0.377 | 1.002 | 20261129-113106-es-propuesta-desarrollo |
| ablacion | entrena | 0.267 | 0.241 | 0.292 | 0.212 | 0.361 | 1.000 | 20261129-113106-es-propuesta-desarrollo |
| ablacion | entrena | 0.247 | 0.221 | 0.272 | 0.169 | 0.461 | 1.002 | 20261129-113106-es-propuesta-desarrollo |
| ablacion | entrena | 0.216 | 0.192 | 0.242 | 0.162 | 0.328 | 1.002 | 20261129-113106-es-propuesta-desarrollo |
| ablacion | entrena | 0.207 | 0.184 | 0.231 | 0.155 | 0.316 | 1.002 | 20261129-113106-es-propuesta-desarrollo |
| ablacion | entrena | 0.191 | 0.168 | 0.215 | 0.127 | 0.390 | 1.000 | 20261129-113106-es-propuesta-desarrollo |

## es-tesis · español desarrollo, BETO (CV 5 grupos, mismo_tema)

| enfoque | etiquetas | valor | ic95_inf | ic95_sup | precision | recall | granularidad | run_id |
|---|---|---|---|---|---|---|---|---|
| M0 punto de partida | entrena | 0.370 | 0.344 | 0.396 | 0.343 | 0.402 | 1.002 | 20261129-160826-es-propuesta-beto |
| M5 con BETO | entrena | 0.367 | 0.341 | 0.393 | 0.345 | 0.392 | 1.000 | 20261129-160826-es-propuesta-beto |
| solo BETO (informativo) | entrena | 0.217 | 0.193 | 0.240 | 0.145 | 0.436 | 1.004 | 20261129-160826-es-propuesta-beto |

## es-tesis · español desarrollo, comparación preliminar (mismo_tema)

| enfoque | etiquetas | valor | ic95_inf | ic95_sup | precision | recall | granularidad | run_id |
|---|---|---|---|---|---|---|---|---|
| propuesta (fuera de muestra, CV) | entrena | 0.370 | 0.345 | 0.396 | 0.344 | 0.402 | 1.002 | 20261129-115331-es-propuesta-preliminar |
| oberreuter_replica | no usa | 0.260 | 0.240 | 0.278 | 0.251 | 0.340 | 1.162 | 20261129-115331-es-propuesta-preliminar |
| propuesta (adaptación) | solo elige umbral/variante | 0.250 | 0.229 | 0.271 | 0.220 | 0.317 | 1.055 | 20261129-115331-es-propuesta-preliminar |
| estilo_palabras (congelado) | entrena | 0.200 | 0.173 | 0.228 | 0.457 | 0.128 | 1.000 | 20261129-115331-es-propuesta-preliminar |
| stamatatos_2009 | no usa | 0.180 | 0.168 | 0.192 | 0.161 | 0.432 | 1.471 | 20261129-115331-es-propuesta-preliminar |
| marcar_todo | no usa | 0.164 | 0.150 | 0.177 | 0.089 | 1.000 | 1.000 | 20261129-115331-es-propuesta-preliminar |
| marcar_al_azar | no usa | 0.098 | 0.092 | 0.105 | 0.100 | 0.212 | 1.608 | 20261129-115331-es-propuesta-preliminar |
| tesis_corregida_unida | solo elige umbral/variante | 0.073 | 0.068 | 0.079 | 0.099 | 0.745 | 4.180 | 20261129-115331-es-propuesta-preliminar |
| tesis_publicada | solo elige umbral/variante | 0.065 | 0.060 | 0.070 | 0.111 | 0.138 | 2.747 | 20261129-115331-es-propuesta-preliminar |
| tesis_corregida | solo elige umbral/variante | 0.050 | 0.046 | 0.053 | 0.113 | 0.471 | 11.858 | 20261129-115331-es-propuesta-preliminar |

## es-tesis · español desarrollo, mejoras (CV 5 grupos, mismo_tema)

| enfoque | etiquetas | valor | ic95_inf | ic95_sup | precision | recall | granularidad | run_id |
|---|---|---|---|---|---|---|---|---|
| M2 semilla 43 | entrena | 0.373 | 0.349 | 0.396 | 0.335 | 0.420 | 1.002 | 20261129-121922-es-propuesta-mejoras |
| M3 vecindad | entrena | 0.371 | 0.347 | 0.397 | 0.358 | 0.386 | 1.000 | 20261129-121922-es-propuesta-mejoras |
| M0 punto de partida | entrena | 0.370 | 0.344 | 0.396 | 0.343 | 0.402 | 1.002 | 20261129-121922-es-propuesta-mejoras |
| M1 otro_tema | entrena | 0.364 | 0.338 | 0.387 | 0.350 | 0.379 | 1.000 | 20261129-121922-es-propuesta-mejoras |
| M4 regular | entrena | 0.361 | 0.336 | 0.386 | 0.337 | 0.391 | 1.002 | 20261129-121922-es-propuesta-mejoras |
| final sin gramatical | entrena | 0.361 | 0.335 | 0.386 | 0.341 | 0.384 | 1.002 | 20261129-121922-es-propuesta-mejoras |
| M4 lento | entrena | 0.360 | 0.335 | 0.386 | 0.337 | 0.388 | 1.002 | 20261129-121922-es-propuesta-mejoras |
| M4 pequeno | entrena | 0.355 | 0.329 | 0.379 | 0.340 | 0.373 | 1.002 | 20261129-121922-es-propuesta-mejoras |
| M4 grande | entrena | 0.353 | 0.326 | 0.378 | 0.324 | 0.388 | 1.000 | 20261129-121922-es-propuesta-mejoras |

## es-tesis · español mismo_tema (prueba nueva)

| enfoque | etiquetas | valor | ic95_inf | ic95_sup | precision | recall | granularidad | run_id |
|---|---|---|---|---|---|---|---|---|
| propuesta | entrena | 0.402 | 0.358 | 0.441 | 0.371 | 0.438 | 1.000 | 20261129-151648-es-propuesta-final |
| propuesta_sin_gramatical | entrena | 0.392 | 0.347 | 0.432 | 0.388 | 0.396 | 1.000 | 20261129-151648-es-propuesta-final |
| estilo_palabras (reentrenado) | entrena | 0.370 | 0.320 | 0.417 | 0.369 | 0.372 | 1.000 | 20261129-151648-es-propuesta-final |
| oberreuter_replica | no usa | 0.296 | 0.260 | 0.329 | 0.294 | 0.380 | 1.176 | 20261129-151648-es-propuesta-final |
| propuesta (adaptación) | solo elige umbral/variante | 0.288 | 0.249 | 0.322 | 0.245 | 0.376 | 1.043 | 20261129-151648-es-propuesta-final |
| estilo_palabras (congelado) | entrena | 0.265 | 0.208 | 0.319 | 0.487 | 0.182 | 1.000 | 20261129-151648-es-propuesta-final |
| stamatatos_2009 | no usa | 0.201 | 0.176 | 0.225 | 0.165 | 0.497 | 1.353 | 20261129-151648-es-propuesta-final |
| marcar_todo | no usa | 0.167 | 0.144 | 0.189 | 0.091 | 1.000 | 1.000 | 20261129-151648-es-propuesta-final |
| marcar_al_azar | no usa | 0.098 | 0.085 | 0.110 | 0.104 | 0.201 | 1.638 | 20261129-151648-es-propuesta-final |
| tesis_corregida_unida | solo elige umbral/variante | 0.072 | 0.062 | 0.081 | 0.092 | 0.781 | 3.892 | 20261129-151648-es-propuesta-final |
| tesis_publicada | solo elige umbral/variante | 0.069 | 0.060 | 0.078 | 0.119 | 0.159 | 2.891 | 20261129-151648-es-propuesta-final |
| tesis_corregida | solo elige umbral/variante | 0.050 | 0.045 | 0.056 | 0.122 | 0.510 | 13.887 | 20261129-151648-es-propuesta-final |

## es-tesis · español mismo_tema (prueba)

| enfoque | etiquetas | valor | ic95_inf | ic95_sup | precision | recall | granularidad | run_id |
|---|---|---|---|---|---|---|---|---|
| estilo_palabras (reentrenado) | entrena | 0.423 | 0.378 | 0.464 | 0.433 | 0.413 | 1.000 | 20261129-095030-es-final |
| solo_estilo (reentrenado) | entrena | 0.399 | 0.357 | 0.438 | 0.340 | 0.482 | 1.000 | 20261129-095030-es-final |
| estilo_palabras (solo umbral) | entrena | 0.382 | 0.343 | 0.420 | 0.351 | 0.440 | 1.029 | 20261129-095030-es-final |
| solo_estilo (solo umbral) | entrena | 0.324 | 0.283 | 0.361 | 0.282 | 0.379 | 1.000 | 20261129-095030-es-final |
| oberreuter_replica | no usa | 0.307 | 0.271 | 0.337 | 0.274 | 0.415 | 1.105 | 20261129-095030-es-final |
| propuesta (adaptación) | solo elige umbral/variante | 0.284 | 0.245 | 0.316 | 0.233 | 0.389 | 1.038 | 20261129-095030-es-final |
| estilo_palabras (congelado) | entrena | 0.246 | 0.200 | 0.293 | 0.506 | 0.163 | 1.000 | 20261129-095030-es-final |
| stamatatos_2009 | no usa | 0.199 | 0.176 | 0.219 | 0.181 | 0.480 | 1.504 | 20261129-095030-es-final |
| marcar_todo | no usa | 0.169 | 0.147 | 0.192 | 0.092 | 1.000 | 1.000 | 20261129-095030-es-final |
| propuesta (congelada) | solo elige umbral/variante | 0.116 | 0.080 | 0.155 | 0.492 | 0.066 | 1.000 | 20261129-095030-es-final |
| solo_estilo (congelado) | entrena | 0.111 | 0.069 | 0.153 | 0.504 | 0.062 | 1.000 | 20261129-095030-es-final |
| marcar_al_azar | no usa | 0.106 | 0.093 | 0.118 | 0.110 | 0.216 | 1.584 | 20261129-095030-es-final |
| tesis_corregida_unida | solo elige umbral/variante | 0.073 | 0.063 | 0.082 | 0.096 | 0.761 | 4.103 | 20261129-095030-es-final |
| tesis_publicada | solo elige umbral/variante | 0.065 | 0.056 | 0.073 | 0.112 | 0.138 | 2.752 | 20261129-095030-es-final |
| tesis_corregida | solo elige umbral/variante | 0.054 | 0.048 | 0.060 | 0.131 | 0.516 | 13.689 | 20261129-095030-es-final |

## es-tesis · español otro_tema (prueba nueva)

| enfoque | etiquetas | valor | ic95_inf | ic95_sup | precision | recall | granularidad | run_id |
|---|---|---|---|---|---|---|---|---|
| estilo_palabras (reentrenado) | entrena | 0.521 | 0.479 | 0.559 | 0.449 | 0.619 | 1.000 | 20261129-151648-es-propuesta-final |
| propuesta_sin_gramatical | entrena | 0.478 | 0.436 | 0.515 | 0.424 | 0.548 | 1.000 | 20261129-151648-es-propuesta-final |
| propuesta | entrena | 0.471 | 0.429 | 0.509 | 0.398 | 0.577 | 1.000 | 20261129-151648-es-propuesta-final |
| estilo_palabras (congelado) | entrena | 0.424 | 0.381 | 0.468 | 0.601 | 0.328 | 1.000 | 20261129-151648-es-propuesta-final |
| oberreuter_replica | no usa | 0.361 | 0.322 | 0.395 | 0.307 | 0.504 | 1.082 | 20261129-151648-es-propuesta-final |
| propuesta (adaptación) | solo elige umbral/variante | 0.303 | 0.263 | 0.339 | 0.233 | 0.446 | 1.016 | 20261129-151648-es-propuesta-final |
| stamatatos_2009 | no usa | 0.225 | 0.199 | 0.250 | 0.178 | 0.604 | 1.334 | 20261129-151648-es-propuesta-final |
| marcar_todo | no usa | 0.167 | 0.144 | 0.188 | 0.091 | 1.000 | 1.000 | 20261129-151648-es-propuesta-final |
| marcar_al_azar | no usa | 0.101 | 0.088 | 0.113 | 0.103 | 0.209 | 1.586 | 20261129-151648-es-propuesta-final |
| tesis_corregida_unida | solo elige umbral/variante | 0.069 | 0.059 | 0.078 | 0.084 | 0.809 | 3.599 | 20261129-151648-es-propuesta-final |
| tesis_publicada | solo elige umbral/variante | 0.064 | 0.056 | 0.072 | 0.128 | 0.117 | 2.739 | 20261129-151648-es-propuesta-final |
| tesis_corregida | solo elige umbral/variante | 0.054 | 0.047 | 0.060 | 0.124 | 0.413 | 10.770 | 20261129-151648-es-propuesta-final |

## es-tesis · español otro_tema (prueba)

| enfoque | etiquetas | valor | ic95_inf | ic95_sup | precision | recall | granularidad | run_id |
|---|---|---|---|---|---|---|---|---|
| estilo_palabras (reentrenado) | entrena | 0.519 | 0.480 | 0.555 | 0.449 | 0.615 | 1.000 | 20261129-095030-es-final |
| solo_estilo (reentrenado) | entrena | 0.503 | 0.458 | 0.546 | 0.527 | 0.481 | 1.000 | 20261129-095030-es-final |
| estilo_palabras (solo umbral) | entrena | 0.488 | 0.446 | 0.523 | 0.481 | 0.510 | 1.022 | 20261129-095030-es-final |
| solo_estilo (solo umbral) | entrena | 0.476 | 0.434 | 0.513 | 0.431 | 0.531 | 1.000 | 20261129-095030-es-final |
| estilo_palabras (congelado) | entrena | 0.473 | 0.431 | 0.512 | 0.604 | 0.389 | 1.000 | 20261129-095030-es-final |
| oberreuter_replica | no usa | 0.371 | 0.334 | 0.407 | 0.322 | 0.532 | 1.115 | 20261129-095030-es-final |
| propuesta (adaptación) | solo elige umbral/variante | 0.324 | 0.288 | 0.356 | 0.249 | 0.489 | 1.028 | 20261129-095030-es-final |
| solo_estilo (congelado) | entrena | 0.317 | 0.259 | 0.370 | 0.725 | 0.203 | 1.000 | 20261129-095030-es-final |
| stamatatos_2009 | no usa | 0.222 | 0.194 | 0.245 | 0.177 | 0.574 | 1.329 | 20261129-095030-es-final |
| propuesta (congelada) | solo elige umbral/variante | 0.208 | 0.162 | 0.254 | 0.596 | 0.131 | 1.045 | 20261129-095030-es-final |
| marcar_todo | no usa | 0.170 | 0.148 | 0.193 | 0.093 | 1.000 | 1.000 | 20261129-095030-es-final |
| marcar_al_azar | no usa | 0.111 | 0.098 | 0.122 | 0.113 | 0.232 | 1.586 | 20261129-095030-es-final |
| tesis_corregida_unida | solo elige umbral/variante | 0.073 | 0.064 | 0.081 | 0.096 | 0.793 | 4.083 | 20261129-095030-es-final |
| tesis_publicada | solo elige umbral/variante | 0.067 | 0.059 | 0.076 | 0.118 | 0.122 | 2.442 | 20261129-095030-es-final |
| tesis_corregida | solo elige umbral/variante | 0.057 | 0.051 | 0.062 | 0.137 | 0.410 | 11.390 | 20261129-095030-es-final |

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
| oberreuter_replica | no usa | 0.237 | 0.228 | 0.246 | 0.216 | 0.365 | 1.209 | 20261128-223713-pan10-final |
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
| 20261129-095030-es-final | 2026-11-29T09:50:30 | df841fd5b49353f2 | 9dc66db99ebe422a |  |
| 20261129-113106-es-propuesta-desarrollo | 2026-11-29T11:31:06 | af0eae10ccce1a82 | 9dc66db99ebe422a |  |
| 20261129-115331-es-propuesta-preliminar | 2026-11-29T11:53:31 | af0eae10ccce1a82 | 9dc66db99ebe422a |  |
| 20261129-121922-es-propuesta-mejoras | 2026-11-29T12:19:22 | 04f014c93adc538c | 9dc66db99ebe422a |  |
| 20261129-151648-es-propuesta-final | 2026-11-29T15:16:48 | f05e92faf24abf8d | 9dc66db99ebe422a |  |
| 20261129-160826-es-propuesta-beto | 2026-11-29T16:08:26 | 9971d2e2f408ea15 | b01b17e3a8706aae |  |
| retro-evaluar |  |  |  | importada; el código no se capturó al ejecutarla |
| retro-propuesta |  |  |  | importada; el código no se capturó al ejecutarla |
| retro-propuesta-v2 |  |  |  | importada; el código no se capturó al ejecutarla |
