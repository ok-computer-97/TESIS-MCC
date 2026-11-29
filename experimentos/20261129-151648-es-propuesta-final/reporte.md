# Propuesta en español: evaluación en tesis nuevas

Reglas en `PROPUESTA_ES.md`. Inserciones artificiales, no plagio real. Métrica de implementación propia.

**Criterio principal** (mismo_tema, tres contrastes): **NO**.

## mismo_tema

| paradigma | metodo | valor | ic95_inf | ic95_sup | precision | recall | granularidad |
|---|---|---|---|---|---|---|---|
| supervisado | propuesta | 0.402 | 0.358 | 0.441 | 0.371 | 0.438 | 1.000 |
| supervisado | propuesta_sin_gramatical | 0.392 | 0.347 | 0.432 | 0.388 | 0.396 | 1.000 |
| supervisado | estilo_palabras (reentrenado) | 0.370 | 0.320 | 0.417 | 0.369 | 0.372 | 1.000 |
| no_supervisado | oberreuter_replica | 0.296 | 0.260 | 0.329 | 0.294 | 0.380 | 1.176 |
| no_supervisado | propuesta (adaptación) | 0.288 | 0.249 | 0.322 | 0.245 | 0.376 | 1.043 |
| supervisado | estilo_palabras (congelado) | 0.265 | 0.208 | 0.319 | 0.487 | 0.182 | 1.000 |
| no_supervisado | stamatatos_2009 | 0.201 | 0.176 | 0.225 | 0.165 | 0.497 | 1.353 |
| no_supervisado | marcar_todo | 0.167 | 0.144 | 0.189 | 0.091 | 1.000 | 1.000 |
| no_supervisado | marcar_al_azar | 0.098 | 0.085 | 0.110 | 0.104 | 0.201 | 1.638 |
| no_supervisado | tesis_corregida_unida | 0.072 | 0.062 | 0.081 | 0.092 | 0.781 | 3.892 |
| no_supervisado | tesis_publicada | 0.069 | 0.060 | 0.078 | 0.119 | 0.159 | 2.891 |
| no_supervisado | tesis_corregida | 0.050 | 0.045 | 0.056 | 0.122 | 0.510 | 13.887 |

## otro_tema

| paradigma | metodo | valor | ic95_inf | ic95_sup | precision | recall | granularidad |
|---|---|---|---|---|---|---|---|
| supervisado | estilo_palabras (reentrenado) | 0.521 | 0.479 | 0.559 | 0.449 | 0.619 | 1.000 |
| supervisado | propuesta_sin_gramatical | 0.478 | 0.436 | 0.515 | 0.424 | 0.548 | 1.000 |
| supervisado | propuesta | 0.471 | 0.429 | 0.509 | 0.398 | 0.577 | 1.000 |
| supervisado | estilo_palabras (congelado) | 0.424 | 0.381 | 0.468 | 0.601 | 0.328 | 1.000 |
| no_supervisado | oberreuter_replica | 0.361 | 0.322 | 0.395 | 0.307 | 0.504 | 1.082 |
| no_supervisado | propuesta (adaptación) | 0.303 | 0.263 | 0.339 | 0.233 | 0.446 | 1.016 |
| no_supervisado | stamatatos_2009 | 0.225 | 0.199 | 0.250 | 0.178 | 0.604 | 1.334 |
| no_supervisado | marcar_todo | 0.167 | 0.144 | 0.188 | 0.091 | 1.000 | 1.000 |
| no_supervisado | marcar_al_azar | 0.101 | 0.088 | 0.113 | 0.103 | 0.209 | 1.586 |
| no_supervisado | tesis_corregida_unida | 0.069 | 0.059 | 0.078 | 0.084 | 0.809 | 3.599 |
| no_supervisado | tesis_publicada | 0.064 | 0.056 | 0.072 | 0.128 | 0.117 | 2.739 |
| no_supervisado | tesis_corregida | 0.054 | 0.047 | 0.060 | 0.124 | 0.413 | 10.770 |

## Contrastes (IC 95 %)

| variante | contraste | diferencia | ic95_inf | ic95_sup | sobre_0 |
|---|---|---|---|---|---|
| mismo_tema | propuesta − stamatatos_2009 | 0.201 | 0.162 | 0.234 | True |
| mismo_tema | propuesta − marcar_todo | 0.235 | 0.197 | 0.269 | True |
| mismo_tema | propuesta − estilo_palabras (reentrenado) | 0.031 | -0.008 | 0.066 | False |
| mismo_tema | propuesta − propuesta_sin_gramatical | 0.010 | -0.011 | 0.032 | False |
| otro_tema | propuesta − stamatatos_2009 | 0.246 | 0.212 | 0.281 | True |
| otro_tema | propuesta − marcar_todo | 0.305 | 0.270 | 0.337 | True |
| otro_tema | propuesta − estilo_palabras (reentrenado) | -0.049 | -0.080 | -0.023 | False |
| otro_tema | propuesta − propuesta_sin_gramatical | -0.007 | -0.026 | 0.010 | False |

## Por longitud de caso

| variante | metodo | caso | casos | cobertura | casos_tocados |
|---|---|---|---|---|---|
| mismo_tema | propuesta | corto | 162 | 0.194 | 0.198 |
| mismo_tema | propuesta | medio | 155 | 0.534 | 0.555 |
| mismo_tema | propuesta | largo | 82 | 0.740 | 0.805 |
| mismo_tema | propuesta_sin_gramatical | corto | 162 | 0.130 | 0.136 |
| mismo_tema | propuesta_sin_gramatical | medio | 155 | 0.503 | 0.516 |
| mismo_tema | propuesta_sin_gramatical | largo | 82 | 0.721 | 0.780 |
| mismo_tema | estilo_palabras (reentrenado) | corto | 162 | 0.154 | 0.154 |
| mismo_tema | estilo_palabras (reentrenado) | medio | 155 | 0.470 | 0.490 |
| mismo_tema | estilo_palabras (reentrenado) | largo | 82 | 0.615 | 0.683 |
| mismo_tema | estilo_palabras (congelado) | corto | 162 | 0.069 | 0.074 |
| mismo_tema | estilo_palabras (congelado) | medio | 155 | 0.203 | 0.226 |
| mismo_tema | estilo_palabras (congelado) | largo | 82 | 0.368 | 0.488 |
| mismo_tema | propuesta (adaptación) | corto | 162 | 0.191 | 0.191 |
| mismo_tema | propuesta (adaptación) | medio | 155 | 0.350 | 0.368 |
| mismo_tema | propuesta (adaptación) | largo | 82 | 0.792 | 0.902 |
| mismo_tema | tesis_corregida | corto | 162 | 0.475 | 0.778 |
| mismo_tema | tesis_corregida | medio | 155 | 0.537 | 0.994 |
| mismo_tema | tesis_corregida | largo | 82 | 0.529 | 1.000 |
| mismo_tema | tesis_publicada | corto | 162 | 0.126 | 0.191 |
| mismo_tema | tesis_publicada | medio | 155 | 0.193 | 0.645 |
| mismo_tema | tesis_publicada | largo | 82 | 0.158 | 0.866 |
| mismo_tema | tesis_corregida_unida | corto | 162 | 0.782 | 0.944 |
| mismo_tema | tesis_corregida_unida | medio | 155 | 0.779 | 1.000 |
| mismo_tema | tesis_corregida_unida | largo | 82 | 0.783 | 1.000 |
| mismo_tema | stamatatos_2009 | corto | 162 | 0.383 | 0.414 |
| mismo_tema | stamatatos_2009 | medio | 155 | 0.624 | 0.832 |
| mismo_tema | stamatatos_2009 | largo | 82 | 0.482 | 0.927 |
| mismo_tema | oberreuter_replica | corto | 162 | 0.156 | 0.160 |
| mismo_tema | oberreuter_replica | medio | 155 | 0.544 | 0.619 |
| mismo_tema | oberreuter_replica | largo | 82 | 0.515 | 0.793 |
| mismo_tema | marcar_todo | corto | 162 | 1.000 | 1.000 |
| mismo_tema | marcar_todo | medio | 155 | 1.000 | 1.000 |
| mismo_tema | marcar_todo | largo | 82 | 1.000 | 1.000 |
| mismo_tema | marcar_al_azar | corto | 162 | 0.183 | 0.278 |
| mismo_tema | marcar_al_azar | medio | 155 | 0.222 | 0.613 |
| mismo_tema | marcar_al_azar | largo | 82 | 0.199 | 0.890 |
| otro_tema | propuesta | corto | 162 | 0.259 | 0.259 |
| otro_tema | propuesta | medio | 155 | 0.741 | 0.755 |
| otro_tema | propuesta | largo | 82 | 0.894 | 0.939 |
| otro_tema | propuesta_sin_gramatical | corto | 162 | 0.224 | 0.228 |
| otro_tema | propuesta_sin_gramatical | medio | 155 | 0.714 | 0.735 |
| otro_tema | propuesta_sin_gramatical | largo | 82 | 0.872 | 0.927 |
| otro_tema | estilo_palabras (reentrenado) | corto | 162 | 0.303 | 0.309 |
| otro_tema | estilo_palabras (reentrenado) | medio | 155 | 0.798 | 0.806 |
| otro_tema | estilo_palabras (reentrenado) | largo | 82 | 0.904 | 0.951 |
| otro_tema | estilo_palabras (congelado) | corto | 162 | 0.095 | 0.099 |
| otro_tema | estilo_palabras (congelado) | medio | 155 | 0.438 | 0.458 |
| otro_tema | estilo_palabras (congelado) | largo | 82 | 0.581 | 0.720 |
| otro_tema | propuesta (adaptación) | corto | 162 | 0.218 | 0.235 |
| otro_tema | propuesta (adaptación) | medio | 155 | 0.447 | 0.471 |
| otro_tema | propuesta (adaptación) | largo | 82 | 0.896 | 0.951 |
| otro_tema | tesis_corregida | corto | 162 | 0.401 | 0.796 |
| otro_tema | tesis_corregida | medio | 155 | 0.416 | 0.994 |
| otro_tema | tesis_corregida | largo | 82 | 0.434 | 1.000 |
| otro_tema | tesis_publicada | corto | 162 | 0.069 | 0.105 |
| otro_tema | tesis_publicada | medio | 155 | 0.147 | 0.581 |
| otro_tema | tesis_publicada | largo | 82 | 0.156 | 0.841 |
| otro_tema | tesis_corregida_unida | corto | 162 | 0.812 | 0.988 |
| otro_tema | tesis_corregida_unida | medio | 155 | 0.798 | 1.000 |
| otro_tema | tesis_corregida_unida | largo | 82 | 0.824 | 1.000 |
| otro_tema | stamatatos_2009 | corto | 162 | 0.480 | 0.500 |
| otro_tema | stamatatos_2009 | medio | 155 | 0.737 | 0.871 |
| otro_tema | stamatatos_2009 | largo | 82 | 0.597 | 0.976 |
| otro_tema | oberreuter_replica | corto | 162 | 0.252 | 0.259 |
| otro_tema | oberreuter_replica | medio | 155 | 0.717 | 0.768 |
| otro_tema | oberreuter_replica | largo | 82 | 0.600 | 0.854 |
| otro_tema | marcar_todo | corto | 162 | 1.000 | 1.000 |
| otro_tema | marcar_todo | medio | 155 | 1.000 | 1.000 |
| otro_tema | marcar_todo | largo | 82 | 1.000 | 1.000 |
| otro_tema | marcar_al_azar | corto | 162 | 0.205 | 0.284 |
| otro_tema | marcar_al_azar | medio | 155 | 0.218 | 0.639 |
| otro_tema | marcar_al_azar | largo | 82 | 0.198 | 0.915 |

## Por longitud de documento

| variante | metodo | documentos | plagdet | precision | recall | granularidad |
|---|---|---|---|---|---|---|
| mismo_tema | propuesta | cortos | 0.235 | 0.485 | 0.155 | 1.000 |
| mismo_tema | propuesta | medios | 0.386 | 0.401 | 0.373 | 1.000 |
| mismo_tema | propuesta | largos | 0.440 | 0.338 | 0.630 | 1.000 |
| mismo_tema | propuesta_sin_gramatical | cortos | 0.189 | 0.499 | 0.117 | 1.000 |
| mismo_tema | propuesta_sin_gramatical | medios | 0.388 | 0.430 | 0.353 | 1.000 |
| mismo_tema | propuesta_sin_gramatical | largos | 0.438 | 0.356 | 0.570 | 1.000 |
| mismo_tema | estilo_palabras (reentrenado) | cortos | 0.160 | 0.318 | 0.107 | 1.000 |
| mismo_tema | estilo_palabras (reentrenado) | medios | 0.338 | 0.338 | 0.337 | 1.000 |
| mismo_tema | estilo_palabras (reentrenado) | largos | 0.452 | 0.393 | 0.531 | 1.000 |
| mismo_tema | estilo_palabras (congelado) | cortos | 0.105 | 0.399 | 0.061 | 1.000 |
| mismo_tema | estilo_palabras (congelado) | medios | 0.210 | 0.341 | 0.152 | 1.000 |
| mismo_tema | estilo_palabras (congelado) | largos | 0.359 | 0.550 | 0.266 | 1.000 |
| mismo_tema | propuesta (adaptación) | cortos | 0.185 | 0.182 | 0.189 | 1.000 |
| mismo_tema | propuesta (adaptación) | medios | 0.276 | 0.241 | 0.334 | 1.021 |
| mismo_tema | propuesta (adaptación) | largos | 0.326 | 0.257 | 0.502 | 1.062 |
| mismo_tema | tesis_corregida | cortos | 0.045 | 0.080 | 0.495 | 7.225 |
| mismo_tema | tesis_corregida | medios | 0.049 | 0.108 | 0.483 | 11.092 |
| mismo_tema | tesis_corregida | largos | 0.052 | 0.143 | 0.538 | 19.196 |
| mismo_tema | tesis_publicada | cortos | 0.068 | 0.077 | 0.167 | 1.947 |
| mismo_tema | tesis_publicada | medios | 0.067 | 0.107 | 0.150 | 2.651 |
| mismo_tema | tesis_publicada | largos | 0.071 | 0.142 | 0.160 | 3.396 |
| mismo_tema | tesis_corregida_unida | cortos | 0.062 | 0.059 | 0.787 | 2.404 |
| mismo_tema | tesis_corregida_unida | medios | 0.070 | 0.088 | 0.763 | 3.848 |
| mismo_tema | tesis_corregida_unida | largos | 0.076 | 0.108 | 0.791 | 4.676 |
| mismo_tema | stamatatos_2009 | cortos | 0.187 | 0.129 | 0.537 | 1.161 |
| mismo_tema | stamatatos_2009 | medios | 0.193 | 0.147 | 0.515 | 1.273 |
| mismo_tema | stamatatos_2009 | largos | 0.206 | 0.194 | 0.464 | 1.508 |
| mismo_tema | oberreuter_replica | cortos | 0.241 | 0.238 | 0.271 | 1.077 |
| mismo_tema | oberreuter_replica | medios | 0.268 | 0.245 | 0.357 | 1.121 |
| mismo_tema | oberreuter_replica | largos | 0.336 | 0.341 | 0.452 | 1.233 |
| mismo_tema | marcar_todo | cortos | 0.115 | 0.061 | 1.000 | 1.000 |
| mismo_tema | marcar_todo | medios | 0.170 | 0.093 | 1.000 | 1.000 |
| mismo_tema | marcar_todo | largos | 0.213 | 0.119 | 1.000 | 1.000 |
| mismo_tema | marcar_al_azar | cortos | 0.078 | 0.068 | 0.195 | 1.444 |
| mismo_tema | marcar_al_azar | medios | 0.097 | 0.095 | 0.206 | 1.529 |
| mismo_tema | marcar_al_azar | largos | 0.104 | 0.123 | 0.202 | 1.771 |
| otro_tema | propuesta | cortos | 0.331 | 0.572 | 0.233 | 1.000 |
| otro_tema | propuesta | medios | 0.480 | 0.409 | 0.581 | 1.000 |
| otro_tema | propuesta | largos | 0.492 | 0.367 | 0.748 | 1.000 |
| otro_tema | propuesta_sin_gramatical | cortos | 0.351 | 0.674 | 0.237 | 1.000 |
| otro_tema | propuesta_sin_gramatical | medios | 0.462 | 0.418 | 0.515 | 1.000 |
| otro_tema | propuesta_sin_gramatical | largos | 0.508 | 0.390 | 0.729 | 1.000 |
| otro_tema | estilo_palabras (reentrenado) | cortos | 0.385 | 0.403 | 0.369 | 1.000 |
| otro_tema | estilo_palabras (reentrenado) | medios | 0.547 | 0.486 | 0.626 | 1.000 |
| otro_tema | estilo_palabras (reentrenado) | largos | 0.552 | 0.440 | 0.741 | 1.000 |
| otro_tema | estilo_palabras (congelado) | cortos | 0.289 | 0.560 | 0.194 | 1.000 |
| otro_tema | estilo_palabras (congelado) | medios | 0.421 | 0.594 | 0.326 | 1.000 |
| otro_tema | estilo_palabras (congelado) | largos | 0.482 | 0.614 | 0.397 | 1.000 |
| otro_tema | propuesta (adaptación) | cortos | 0.225 | 0.198 | 0.260 | 1.000 |
| otro_tema | propuesta (adaptación) | medios | 0.282 | 0.223 | 0.384 | 1.000 |
| otro_tema | propuesta (adaptación) | largos | 0.339 | 0.245 | 0.586 | 1.027 |
| otro_tema | tesis_corregida | cortos | 0.052 | 0.087 | 0.418 | 5.963 |
| otro_tema | tesis_corregida | medios | 0.054 | 0.126 | 0.397 | 10.711 |
| otro_tema | tesis_corregida | largos | 0.053 | 0.134 | 0.423 | 13.142 |
| otro_tema | tesis_publicada | cortos | 0.071 | 0.083 | 0.125 | 1.639 |
| otro_tema | tesis_publicada | medios | 0.062 | 0.109 | 0.118 | 2.549 |
| otro_tema | tesis_publicada | largos | 0.062 | 0.156 | 0.113 | 3.292 |
| otro_tema | tesis_corregida_unida | cortos | 0.058 | 0.052 | 0.771 | 2.213 |
| otro_tema | tesis_corregida_unida | medios | 0.068 | 0.081 | 0.796 | 3.473 |
| otro_tema | tesis_corregida_unida | largos | 0.073 | 0.100 | 0.837 | 4.380 |
| otro_tema | stamatatos_2009 | cortos | 0.189 | 0.115 | 0.632 | 1.045 |
| otro_tema | stamatatos_2009 | medios | 0.215 | 0.155 | 0.607 | 1.223 |
| otro_tema | stamatatos_2009 | largos | 0.239 | 0.222 | 0.588 | 1.551 |
| otro_tema | oberreuter_replica | cortos | 0.333 | 0.279 | 0.414 | 1.000 |
| otro_tema | oberreuter_replica | medios | 0.346 | 0.289 | 0.476 | 1.059 |
| otro_tema | oberreuter_replica | largos | 0.382 | 0.326 | 0.571 | 1.123 |
| otro_tema | marcar_todo | cortos | 0.116 | 0.062 | 1.000 | 1.000 |
| otro_tema | marcar_todo | medios | 0.169 | 0.092 | 1.000 | 1.000 |
| otro_tema | marcar_todo | largos | 0.212 | 0.119 | 1.000 | 1.000 |
| otro_tema | marcar_al_azar | cortos | 0.091 | 0.072 | 0.224 | 1.300 |
| otro_tema | marcar_al_azar | medios | 0.096 | 0.093 | 0.194 | 1.478 |
| otro_tema | marcar_al_azar | largos | 0.106 | 0.122 | 0.212 | 1.757 |

## Como cribado de documentos

| variante | metodo | con_insercion_marcados | sin_insercion_marcados |
|---|---|---|---|
| mismo_tema | propuesta | 0.700 | 0.287 |
| mismo_tema | propuesta_sin_gramatical | 0.647 | 0.267 |
| mismo_tema | estilo_palabras (reentrenado) | 0.573 | 0.207 |
| mismo_tema | estilo_palabras (congelado) | 0.427 | 0.147 |
| mismo_tema | propuesta (adaptación) | 0.720 | 0.480 |
| mismo_tema | tesis_corregida | 1.000 | 1.000 |
| mismo_tema | tesis_publicada | 1.000 | 1.000 |
| mismo_tema | tesis_corregida_unida | 1.000 | 1.000 |
| mismo_tema | stamatatos_2009 | 0.987 | 0.953 |
| mismo_tema | oberreuter_replica | 0.900 | 0.773 |
| mismo_tema | marcar_todo | 1.000 | 1.000 |
| mismo_tema | marcar_al_azar | 1.000 | 0.993 |
| otro_tema | propuesta | 0.780 | 0.287 |
| otro_tema | propuesta_sin_gramatical | 0.773 | 0.267 |
| otro_tema | estilo_palabras (reentrenado) | 0.787 | 0.207 |
| otro_tema | estilo_palabras (congelado) | 0.673 | 0.147 |
| otro_tema | propuesta (adaptación) | 0.793 | 0.520 |
| otro_tema | tesis_corregida | 1.000 | 1.000 |
| otro_tema | tesis_publicada | 1.000 | 1.000 |
| otro_tema | tesis_corregida_unida | 1.000 | 1.000 |
| otro_tema | stamatatos_2009 | 0.993 | 0.953 |
| otro_tema | oberreuter_replica | 0.933 | 0.773 |
| otro_tema | marcar_todo | 1.000 | 1.000 |
| otro_tema | marcar_al_azar | 1.000 | 1.000 |
