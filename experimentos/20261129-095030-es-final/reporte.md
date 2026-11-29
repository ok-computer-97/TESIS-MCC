# Evaluación en español (tesis peruanas con fragmentos insertados)

Reglas en `ES.md`. Mide inconsistencias de estilo artificiales, no plagio real. Métrica de implementación propia.

**Criterio principal** (estilo_palabras (congelado), mismo_tema): generaliza = **SÍ**.

## mismo_tema

| paradigma | metodo | valor | ic95_inf | ic95_sup | precision | recall | granularidad |
|---|---|---|---|---|---|---|---|
| supervisado | estilo_palabras (reentrenado) | 0.423 | 0.378 | 0.464 | 0.433 | 0.413 | 1.000 |
| supervisado | solo_estilo (reentrenado) | 0.399 | 0.357 | 0.438 | 0.340 | 0.482 | 1.000 |
| supervisado | estilo_palabras (solo umbral) | 0.382 | 0.343 | 0.420 | 0.351 | 0.440 | 1.029 |
| supervisado | solo_estilo (solo umbral) | 0.324 | 0.283 | 0.361 | 0.282 | 0.379 | 1.000 |
| no_supervisado | oberreuter_replica | 0.307 | 0.271 | 0.337 | 0.274 | 0.415 | 1.105 |
| no_supervisado | propuesta (adaptación) | 0.284 | 0.245 | 0.316 | 0.233 | 0.389 | 1.038 |
| supervisado | estilo_palabras (congelado) | 0.246 | 0.200 | 0.293 | 0.506 | 0.163 | 1.000 |
| no_supervisado | stamatatos_2009 | 0.199 | 0.176 | 0.219 | 0.181 | 0.480 | 1.504 |
| no_supervisado | marcar_todo | 0.169 | 0.147 | 0.192 | 0.092 | 1.000 | 1.000 |
| no_supervisado | propuesta (congelada) | 0.116 | 0.080 | 0.155 | 0.492 | 0.066 | 1.000 |
| supervisado | solo_estilo (congelado) | 0.111 | 0.069 | 0.153 | 0.504 | 0.062 | 1.000 |
| no_supervisado | marcar_al_azar | 0.106 | 0.093 | 0.118 | 0.110 | 0.216 | 1.584 |
| no_supervisado | tesis_corregida_unida | 0.073 | 0.063 | 0.082 | 0.096 | 0.761 | 4.103 |
| no_supervisado | tesis_publicada | 0.065 | 0.056 | 0.073 | 0.112 | 0.138 | 2.752 |
| no_supervisado | tesis_corregida | 0.054 | 0.048 | 0.060 | 0.131 | 0.516 | 13.689 |

## otro_tema

| paradigma | metodo | valor | ic95_inf | ic95_sup | precision | recall | granularidad |
|---|---|---|---|---|---|---|---|
| supervisado | estilo_palabras (reentrenado) | 0.519 | 0.480 | 0.555 | 0.449 | 0.615 | 1.000 |
| supervisado | solo_estilo (reentrenado) | 0.503 | 0.458 | 0.546 | 0.527 | 0.481 | 1.000 |
| supervisado | estilo_palabras (solo umbral) | 0.488 | 0.446 | 0.523 | 0.481 | 0.510 | 1.022 |
| supervisado | solo_estilo (solo umbral) | 0.476 | 0.434 | 0.513 | 0.431 | 0.531 | 1.000 |
| supervisado | estilo_palabras (congelado) | 0.473 | 0.431 | 0.512 | 0.604 | 0.389 | 1.000 |
| no_supervisado | oberreuter_replica | 0.371 | 0.334 | 0.407 | 0.322 | 0.532 | 1.115 |
| no_supervisado | propuesta (adaptación) | 0.324 | 0.288 | 0.356 | 0.249 | 0.489 | 1.028 |
| supervisado | solo_estilo (congelado) | 0.317 | 0.259 | 0.370 | 0.725 | 0.203 | 1.000 |
| no_supervisado | stamatatos_2009 | 0.222 | 0.194 | 0.245 | 0.177 | 0.574 | 1.329 |
| no_supervisado | propuesta (congelada) | 0.208 | 0.162 | 0.254 | 0.596 | 0.131 | 1.045 |
| no_supervisado | marcar_todo | 0.170 | 0.148 | 0.193 | 0.093 | 1.000 | 1.000 |
| no_supervisado | marcar_al_azar | 0.111 | 0.098 | 0.122 | 0.113 | 0.232 | 1.586 |
| no_supervisado | tesis_corregida_unida | 0.073 | 0.064 | 0.081 | 0.096 | 0.793 | 4.083 |
| no_supervisado | tesis_publicada | 0.067 | 0.059 | 0.076 | 0.118 | 0.122 | 2.442 |
| no_supervisado | tesis_corregida | 0.057 | 0.051 | 0.062 | 0.137 | 0.410 | 11.390 |

## Contrastes (IC 95 %)

| variante | contraste | diferencia | ic95_inf | ic95_sup | sobre_0 |
|---|---|---|---|---|---|
| mismo_tema | estilo_palabras (congelado) − stamatatos_2009 | 0.047 | 0.004 | 0.093 | True |
| mismo_tema | estilo_palabras (congelado) − marcar_todo | 0.077 | 0.031 | 0.125 | True |
| mismo_tema | estilo_palabras (solo umbral) − stamatatos_2009 | 0.184 | 0.152 | 0.214 | True |
| mismo_tema | estilo_palabras (solo umbral) − marcar_todo | 0.213 | 0.181 | 0.244 | True |
| mismo_tema | estilo_palabras (reentrenado) − stamatatos_2009 | 0.224 | 0.183 | 0.263 | True |
| mismo_tema | estilo_palabras (reentrenado) − marcar_todo | 0.254 | 0.215 | 0.292 | True |
| mismo_tema | solo_estilo (congelado) − stamatatos_2009 | -0.088 | -0.127 | -0.043 | False |
| mismo_tema | solo_estilo (congelado) − marcar_todo | -0.058 | -0.100 | -0.013 | False |
| mismo_tema | solo_estilo (solo umbral) − stamatatos_2009 | 0.125 | 0.092 | 0.157 | True |
| mismo_tema | solo_estilo (solo umbral) − marcar_todo | 0.155 | 0.120 | 0.187 | True |
| mismo_tema | solo_estilo (reentrenado) − stamatatos_2009 | 0.200 | 0.162 | 0.239 | True |
| mismo_tema | solo_estilo (reentrenado) − marcar_todo | 0.230 | 0.194 | 0.265 | True |
| otro_tema | estilo_palabras (congelado) − stamatatos_2009 | 0.251 | 0.209 | 0.291 | True |
| otro_tema | estilo_palabras (congelado) − marcar_todo | 0.302 | 0.262 | 0.344 | True |
| otro_tema | estilo_palabras (solo umbral) − stamatatos_2009 | 0.266 | 0.231 | 0.299 | True |
| otro_tema | estilo_palabras (solo umbral) − marcar_todo | 0.317 | 0.283 | 0.353 | True |
| otro_tema | estilo_palabras (reentrenado) − stamatatos_2009 | 0.298 | 0.265 | 0.331 | True |
| otro_tema | estilo_palabras (reentrenado) − marcar_todo | 0.349 | 0.318 | 0.377 | True |
| otro_tema | solo_estilo (congelado) − stamatatos_2009 | 0.095 | 0.039 | 0.149 | True |
| otro_tema | solo_estilo (congelado) − marcar_todo | 0.146 | 0.087 | 0.203 | True |
| otro_tema | solo_estilo (solo umbral) − stamatatos_2009 | 0.254 | 0.220 | 0.288 | True |
| otro_tema | solo_estilo (solo umbral) − marcar_todo | 0.305 | 0.272 | 0.340 | True |
| otro_tema | solo_estilo (reentrenado) − stamatatos_2009 | 0.282 | 0.242 | 0.322 | True |
| otro_tema | solo_estilo (reentrenado) − marcar_todo | 0.333 | 0.293 | 0.371 | True |

## Efecto del tema

| metodo | otro_menos_mismo | ic95_inf | ic95_sup |
|---|---|---|---|
| estilo_palabras (congelado) | 0.227 | 0.178 | 0.274 |
| estilo_palabras (solo umbral) | 0.105 | 0.072 | 0.137 |
| estilo_palabras (reentrenado) | 0.097 | 0.058 | 0.136 |
| solo_estilo (congelado) | 0.206 | 0.150 | 0.262 |
| solo_estilo (solo umbral) | 0.152 | 0.115 | 0.193 |
| solo_estilo (reentrenado) | 0.104 | 0.065 | 0.142 |
| propuesta (congelada) | 0.092 | 0.043 | 0.136 |
| propuesta (adaptación) | 0.040 | 0.016 | 0.066 |
| tesis_corregida | 0.003 | -0.001 | 0.006 |
| tesis_publicada | 0.003 | -0.008 | 0.012 |
| tesis_corregida_unida | 0.000 | -0.002 | 0.003 |
| stamatatos_2009 | 0.023 | 0.009 | 0.037 |
| oberreuter_replica | 0.064 | 0.042 | 0.089 |
| marcar_todo | 0.001 | 0.000 | 0.003 |
| marcar_al_azar | 0.004 | -0.004 | 0.013 |

## Por longitud de caso

| variante | metodo | caso | casos | cobertura | casos_tocados |
|---|---|---|---|---|---|
| mismo_tema | estilo_palabras (congelado) | corto | 167 | 0.035 | 0.036 |
| mismo_tema | estilo_palabras (congelado) | medio | 158 | 0.184 | 0.196 |
| mismo_tema | estilo_palabras (congelado) | largo | 91 | 0.359 | 0.484 |
| mismo_tema | estilo_palabras (solo umbral) | corto | 167 | 0.207 | 0.216 |
| mismo_tema | estilo_palabras (solo umbral) | medio | 158 | 0.536 | 0.570 |
| mismo_tema | estilo_palabras (solo umbral) | largo | 91 | 0.702 | 0.868 |
| mismo_tema | estilo_palabras (reentrenado) | corto | 167 | 0.135 | 0.144 |
| mismo_tema | estilo_palabras (reentrenado) | medio | 158 | 0.548 | 0.582 |
| mismo_tema | estilo_palabras (reentrenado) | largo | 91 | 0.689 | 0.769 |
| mismo_tema | solo_estilo (congelado) | corto | 167 | 0.006 | 0.006 |
| mismo_tema | solo_estilo (congelado) | medio | 158 | 0.092 | 0.101 |
| mismo_tema | solo_estilo (congelado) | largo | 91 | 0.114 | 0.165 |
| mismo_tema | solo_estilo (solo umbral) | corto | 167 | 0.203 | 0.204 |
| mismo_tema | solo_estilo (solo umbral) | medio | 158 | 0.447 | 0.494 |
| mismo_tema | solo_estilo (solo umbral) | largo | 91 | 0.584 | 0.681 |
| mismo_tema | solo_estilo (reentrenado) | corto | 167 | 0.203 | 0.210 |
| mismo_tema | solo_estilo (reentrenado) | medio | 158 | 0.619 | 0.639 |
| mismo_tema | solo_estilo (reentrenado) | largo | 91 | 0.758 | 0.835 |
| mismo_tema | propuesta (congelada) | corto | 167 | 0.018 | 0.018 |
| mismo_tema | propuesta (congelada) | medio | 158 | 0.043 | 0.044 |
| mismo_tema | propuesta (congelada) | largo | 91 | 0.194 | 0.275 |
| mismo_tema | propuesta (adaptación) | corto | 167 | 0.218 | 0.228 |
| mismo_tema | propuesta (adaptación) | medio | 158 | 0.380 | 0.443 |
| mismo_tema | propuesta (adaptación) | largo | 91 | 0.719 | 0.835 |
| mismo_tema | tesis_corregida | corto | 167 | 0.545 | 0.808 |
| mismo_tema | tesis_corregida | medio | 158 | 0.486 | 0.994 |
| mismo_tema | tesis_corregida | largo | 91 | 0.513 | 1.000 |
| mismo_tema | tesis_publicada | corto | 167 | 0.114 | 0.180 |
| mismo_tema | tesis_publicada | medio | 158 | 0.152 | 0.601 |
| mismo_tema | tesis_publicada | largo | 91 | 0.156 | 0.846 |
| mismo_tema | tesis_corregida_unida | corto | 167 | 0.757 | 0.946 |
| mismo_tema | tesis_corregida_unida | medio | 158 | 0.752 | 0.994 |
| mismo_tema | tesis_corregida_unida | largo | 91 | 0.781 | 1.000 |
| mismo_tema | stamatatos_2009 | corto | 167 | 0.367 | 0.413 |
| mismo_tema | stamatatos_2009 | medio | 158 | 0.581 | 0.797 |
| mismo_tema | stamatatos_2009 | largo | 91 | 0.511 | 0.912 |
| mismo_tema | oberreuter_replica | corto | 167 | 0.240 | 0.251 |
| mismo_tema | oberreuter_replica | medio | 158 | 0.558 | 0.646 |
| mismo_tema | oberreuter_replica | largo | 91 | 0.489 | 0.714 |
| mismo_tema | marcar_todo | corto | 167 | 1.000 | 1.000 |
| mismo_tema | marcar_todo | medio | 158 | 1.000 | 1.000 |
| mismo_tema | marcar_todo | largo | 91 | 1.000 | 1.000 |
| mismo_tema | marcar_al_azar | corto | 167 | 0.191 | 0.269 |
| mismo_tema | marcar_al_azar | medio | 158 | 0.234 | 0.646 |
| mismo_tema | marcar_al_azar | largo | 91 | 0.229 | 0.923 |
| otro_tema | estilo_palabras (congelado) | corto | 167 | 0.095 | 0.096 |
| otro_tema | estilo_palabras (congelado) | medio | 158 | 0.569 | 0.601 |
| otro_tema | estilo_palabras (congelado) | largo | 91 | 0.615 | 0.747 |
| otro_tema | estilo_palabras (solo umbral) | corto | 167 | 0.189 | 0.192 |
| otro_tema | estilo_palabras (solo umbral) | medio | 158 | 0.692 | 0.722 |
| otro_tema | estilo_palabras (solo umbral) | largo | 91 | 0.783 | 0.890 |
| otro_tema | estilo_palabras (reentrenado) | corto | 167 | 0.237 | 0.240 |
| otro_tema | estilo_palabras (reentrenado) | medio | 158 | 0.831 | 0.842 |
| otro_tema | estilo_palabras (reentrenado) | largo | 91 | 0.935 | 0.978 |
| otro_tema | solo_estilo (congelado) | corto | 167 | 0.036 | 0.036 |
| otro_tema | solo_estilo (congelado) | medio | 158 | 0.285 | 0.316 |
| otro_tema | solo_estilo (congelado) | largo | 91 | 0.367 | 0.473 |
| otro_tema | solo_estilo (solo umbral) | corto | 167 | 0.249 | 0.251 |
| otro_tema | solo_estilo (solo umbral) | medio | 158 | 0.703 | 0.741 |
| otro_tema | solo_estilo (solo umbral) | largo | 91 | 0.748 | 0.846 |
| otro_tema | solo_estilo (reentrenado) | corto | 167 | 0.146 | 0.150 |
| otro_tema | solo_estilo (reentrenado) | medio | 158 | 0.652 | 0.671 |
| otro_tema | solo_estilo (reentrenado) | largo | 91 | 0.802 | 0.879 |
| otro_tema | propuesta (congelada) | corto | 167 | 0.032 | 0.036 |
| otro_tema | propuesta (congelada) | medio | 158 | 0.116 | 0.127 |
| otro_tema | propuesta (congelada) | largo | 91 | 0.340 | 0.440 |
| otro_tema | propuesta (adaptación) | corto | 167 | 0.236 | 0.246 |
| otro_tema | propuesta (adaptación) | medio | 158 | 0.521 | 0.570 |
| otro_tema | propuesta (adaptación) | largo | 91 | 0.896 | 0.956 |
| otro_tema | tesis_corregida | corto | 167 | 0.426 | 0.713 |
| otro_tema | tesis_corregida | medio | 158 | 0.410 | 0.994 |
| otro_tema | tesis_corregida | largo | 91 | 0.381 | 1.000 |
| otro_tema | tesis_publicada | corto | 167 | 0.118 | 0.198 |
| otro_tema | tesis_publicada | medio | 158 | 0.124 | 0.487 |
| otro_tema | tesis_publicada | largo | 91 | 0.127 | 0.780 |
| otro_tema | tesis_corregida_unida | corto | 167 | 0.783 | 0.952 |
| otro_tema | tesis_corregida_unida | medio | 158 | 0.816 | 1.000 |
| otro_tema | tesis_corregida_unida | largo | 91 | 0.773 | 1.000 |
| otro_tema | stamatatos_2009 | corto | 167 | 0.408 | 0.443 |
| otro_tema | stamatatos_2009 | medio | 158 | 0.746 | 0.905 |
| otro_tema | stamatatos_2009 | largo | 91 | 0.580 | 0.890 |
| otro_tema | oberreuter_replica | corto | 167 | 0.264 | 0.269 |
| otro_tema | oberreuter_replica | medio | 158 | 0.759 | 0.823 |
| otro_tema | oberreuter_replica | largo | 91 | 0.629 | 0.846 |
| otro_tema | marcar_todo | corto | 167 | 1.000 | 1.000 |
| otro_tema | marcar_todo | medio | 158 | 1.000 | 1.000 |
| otro_tema | marcar_todo | largo | 91 | 1.000 | 1.000 |
| otro_tema | marcar_al_azar | corto | 167 | 0.221 | 0.329 |
| otro_tema | marcar_al_azar | medio | 158 | 0.250 | 0.671 |
| otro_tema | marcar_al_azar | largo | 91 | 0.222 | 0.912 |

## Por longitud de documento

| variante | metodo | documentos | plagdet | precision | recall | granularidad |
|---|---|---|---|---|---|---|
| mismo_tema | estilo_palabras (congelado) | cortos | 0.143 | 0.429 | 0.086 | 1.000 |
| mismo_tema | estilo_palabras (congelado) | medios | 0.135 | 0.266 | 0.090 | 1.000 |
| mismo_tema | estilo_palabras (congelado) | largos | 0.336 | 0.608 | 0.232 | 1.000 |
| mismo_tema | estilo_palabras (solo umbral) | cortos | 0.298 | 0.244 | 0.384 | 1.000 |
| mismo_tema | estilo_palabras (solo umbral) | medios | 0.292 | 0.265 | 0.336 | 1.021 |
| mismo_tema | estilo_palabras (solo umbral) | largos | 0.456 | 0.427 | 0.519 | 1.040 |
| mismo_tema | estilo_palabras (reentrenado) | cortos | 0.310 | 0.504 | 0.224 | 1.000 |
| mismo_tema | estilo_palabras (reentrenado) | medios | 0.332 | 0.385 | 0.291 | 1.000 |
| mismo_tema | estilo_palabras (reentrenado) | largos | 0.491 | 0.441 | 0.554 | 1.000 |
| mismo_tema | solo_estilo (congelado) | cortos | 0.063 | 0.231 | 0.036 | 1.000 |
| mismo_tema | solo_estilo (congelado) | medios | 0.034 | 0.159 | 0.019 | 1.000 |
| mismo_tema | solo_estilo (congelado) | largos | 0.165 | 0.581 | 0.096 | 1.000 |
| mismo_tema | solo_estilo (solo umbral) | cortos | 0.282 | 0.202 | 0.465 | 1.000 |
| mismo_tema | solo_estilo (solo umbral) | medios | 0.226 | 0.229 | 0.223 | 1.000 |
| mismo_tema | solo_estilo (solo umbral) | largos | 0.381 | 0.342 | 0.432 | 1.000 |
| mismo_tema | solo_estilo (reentrenado) | cortos | 0.264 | 0.330 | 0.220 | 1.000 |
| mismo_tema | solo_estilo (reentrenado) | medios | 0.333 | 0.334 | 0.332 | 1.000 |
| mismo_tema | solo_estilo (reentrenado) | largos | 0.454 | 0.345 | 0.666 | 1.000 |
| mismo_tema | propuesta (congelada) | cortos | 0.000 | 0.000 | 0.000 | 1.000 |
| mismo_tema | propuesta (congelada) | medios | 0.030 | 0.134 | 0.017 | 1.000 |
| mismo_tema | propuesta (congelada) | largos | 0.197 | 0.577 | 0.118 | 1.000 |
| mismo_tema | propuesta (adaptación) | cortos | 0.204 | 0.180 | 0.235 | 1.000 |
| mismo_tema | propuesta (adaptación) | medios | 0.207 | 0.174 | 0.295 | 1.079 |
| mismo_tema | propuesta (adaptación) | largos | 0.344 | 0.271 | 0.500 | 1.032 |
| mismo_tema | tesis_corregida | cortos | 0.046 | 0.088 | 0.578 | 9.088 |
| mismo_tema | tesis_corregida | medios | 0.046 | 0.104 | 0.488 | 12.262 |
| mismo_tema | tesis_corregida | largos | 0.061 | 0.167 | 0.507 | 16.265 |
| mismo_tema | tesis_publicada | cortos | 0.068 | 0.078 | 0.157 | 1.902 |
| mismo_tema | tesis_publicada | medios | 0.055 | 0.084 | 0.127 | 2.604 |
| mismo_tema | tesis_publicada | largos | 0.068 | 0.144 | 0.136 | 3.148 |
| mismo_tema | tesis_corregida_unida | cortos | 0.057 | 0.054 | 0.790 | 2.439 |
| mismo_tema | tesis_corregida_unida | medios | 0.059 | 0.071 | 0.738 | 3.628 |
| mismo_tema | tesis_corregida_unida | largos | 0.085 | 0.128 | 0.762 | 5.005 |
| mismo_tema | stamatatos_2009 | cortos | 0.167 | 0.127 | 0.485 | 1.302 |
| mismo_tema | stamatatos_2009 | medios | 0.151 | 0.117 | 0.447 | 1.338 |
| mismo_tema | stamatatos_2009 | largos | 0.237 | 0.252 | 0.495 | 1.656 |
| mismo_tema | oberreuter_replica | cortos | 0.262 | 0.229 | 0.323 | 1.032 |
| mismo_tema | oberreuter_replica | medios | 0.252 | 0.210 | 0.348 | 1.060 |
| mismo_tema | oberreuter_replica | largos | 0.353 | 0.321 | 0.487 | 1.141 |
| mismo_tema | marcar_todo | cortos | 0.123 | 0.065 | 1.000 | 1.000 |
| mismo_tema | marcar_todo | medios | 0.150 | 0.081 | 1.000 | 1.000 |
| mismo_tema | marcar_todo | largos | 0.231 | 0.131 | 1.000 | 1.000 |
| mismo_tema | marcar_al_azar | cortos | 0.110 | 0.090 | 0.267 | 1.333 |
| mismo_tema | marcar_al_azar | medios | 0.091 | 0.075 | 0.210 | 1.333 |
| mismo_tema | marcar_al_azar | largos | 0.109 | 0.137 | 0.199 | 1.805 |
| otro_tema | estilo_palabras (congelado) | cortos | 0.404 | 0.608 | 0.302 | 1.000 |
| otro_tema | estilo_palabras (congelado) | medios | 0.393 | 0.531 | 0.312 | 1.000 |
| otro_tema | estilo_palabras (congelado) | largos | 0.536 | 0.635 | 0.464 | 1.000 |
| otro_tema | estilo_palabras (solo umbral) | cortos | 0.434 | 0.408 | 0.463 | 1.000 |
| otro_tema | estilo_palabras (solo umbral) | medios | 0.408 | 0.414 | 0.414 | 1.020 |
| otro_tema | estilo_palabras (solo umbral) | largos | 0.545 | 0.535 | 0.581 | 1.030 |
| otro_tema | estilo_palabras (reentrenado) | cortos | 0.475 | 0.455 | 0.498 | 1.000 |
| otro_tema | estilo_palabras (reentrenado) | medios | 0.482 | 0.454 | 0.512 | 1.000 |
| otro_tema | estilo_palabras (reentrenado) | largos | 0.550 | 0.446 | 0.717 | 1.000 |
| otro_tema | solo_estilo (congelado) | cortos | 0.081 | 0.505 | 0.044 | 1.000 |
| otro_tema | solo_estilo (congelado) | medios | 0.218 | 0.741 | 0.128 | 1.000 |
| otro_tema | solo_estilo (congelado) | largos | 0.433 | 0.740 | 0.306 | 1.000 |
| otro_tema | solo_estilo (solo umbral) | cortos | 0.349 | 0.284 | 0.451 | 1.000 |
| otro_tema | solo_estilo (solo umbral) | medios | 0.442 | 0.437 | 0.447 | 1.000 |
| otro_tema | solo_estilo (solo umbral) | largos | 0.539 | 0.484 | 0.608 | 1.000 |
| otro_tema | solo_estilo (reentrenado) | cortos | 0.368 | 0.545 | 0.278 | 1.000 |
| otro_tema | solo_estilo (reentrenado) | medios | 0.420 | 0.493 | 0.367 | 1.000 |
| otro_tema | solo_estilo (reentrenado) | largos | 0.578 | 0.537 | 0.624 | 1.000 |
| otro_tema | propuesta (congelada) | cortos | 0.000 | 0.000 | 0.000 | 1.000 |
| otro_tema | propuesta (congelada) | medios | 0.084 | 0.385 | 0.047 | 1.000 |
| otro_tema | propuesta (congelada) | largos | 0.327 | 0.650 | 0.229 | 1.050 |
| otro_tema | propuesta (adaptación) | cortos | 0.253 | 0.226 | 0.288 | 1.000 |
| otro_tema | propuesta (adaptación) | medios | 0.272 | 0.214 | 0.387 | 1.021 |
| otro_tema | propuesta (adaptación) | largos | 0.369 | 0.271 | 0.624 | 1.035 |
| otro_tema | tesis_corregida | cortos | 0.047 | 0.086 | 0.449 | 7.307 |
| otro_tema | tesis_corregida | medios | 0.049 | 0.101 | 0.442 | 9.206 |
| otro_tema | tesis_corregida | largos | 0.063 | 0.182 | 0.377 | 14.174 |
| otro_tema | tesis_publicada | cortos | 0.069 | 0.082 | 0.143 | 1.848 |
| otro_tema | tesis_publicada | medios | 0.062 | 0.097 | 0.125 | 2.360 |
| otro_tema | tesis_publicada | largos | 0.068 | 0.146 | 0.112 | 2.684 |
| otro_tema | tesis_corregida_unida | cortos | 0.064 | 0.065 | 0.810 | 2.659 |
| otro_tema | tesis_corregida_unida | medios | 0.057 | 0.065 | 0.834 | 3.325 |
| otro_tema | tesis_corregida_unida | largos | 0.084 | 0.128 | 0.765 | 5.077 |
| otro_tema | stamatatos_2009 | cortos | 0.191 | 0.130 | 0.527 | 1.133 |
| otro_tema | stamatatos_2009 | medios | 0.169 | 0.121 | 0.590 | 1.277 |
| otro_tema | stamatatos_2009 | largos | 0.268 | 0.243 | 0.584 | 1.432 |
| otro_tema | oberreuter_replica | cortos | 0.341 | 0.299 | 0.430 | 1.048 |
| otro_tema | oberreuter_replica | medios | 0.323 | 0.258 | 0.488 | 1.062 |
| otro_tema | oberreuter_replica | largos | 0.408 | 0.365 | 0.596 | 1.159 |
| otro_tema | marcar_todo | cortos | 0.131 | 0.070 | 1.000 | 1.000 |
| otro_tema | marcar_todo | medios | 0.144 | 0.078 | 1.000 | 1.000 |
| otro_tema | marcar_todo | largos | 0.233 | 0.132 | 1.000 | 1.000 |
| otro_tema | marcar_al_azar | cortos | 0.108 | 0.089 | 0.282 | 1.375 |
| otro_tema | marcar_al_azar | medios | 0.101 | 0.084 | 0.250 | 1.385 |
| otro_tema | marcar_al_azar | largos | 0.112 | 0.138 | 0.203 | 1.763 |

## Como cribado de documentos

| variante | metodo | con_insercion_marcados | sin_insercion_marcados |
|---|---|---|---|
| mismo_tema | estilo_palabras (congelado) | 0.433 | 0.160 |
| mismo_tema | estilo_palabras (solo umbral) | 0.833 | 0.533 |
| mismo_tema | estilo_palabras (reentrenado) | 0.620 | 0.247 |
| mismo_tema | solo_estilo (congelado) | 0.187 | 0.047 |
| mismo_tema | solo_estilo (solo umbral) | 0.773 | 0.447 |
| mismo_tema | solo_estilo (reentrenado) | 0.740 | 0.333 |
| mismo_tema | propuesta (congelada) | 0.220 | 0.073 |
| mismo_tema | propuesta (adaptación) | 0.760 | 0.533 |
| mismo_tema | tesis_corregida | 1.000 | 1.000 |
| mismo_tema | tesis_publicada | 1.000 | 1.000 |
| mismo_tema | tesis_corregida_unida | 1.000 | 1.000 |
| mismo_tema | stamatatos_2009 | 0.940 | 0.953 |
| mismo_tema | oberreuter_replica | 0.867 | 0.760 |
| mismo_tema | marcar_todo | 1.000 | 1.000 |
| mismo_tema | marcar_al_azar | 1.000 | 1.000 |
| otro_tema | estilo_palabras (congelado) | 0.733 | 0.160 |
| otro_tema | estilo_palabras (solo umbral) | 0.840 | 0.373 |
| otro_tema | estilo_palabras (reentrenado) | 0.833 | 0.260 |
| otro_tema | solo_estilo (congelado) | 0.433 | 0.047 |
| otro_tema | solo_estilo (solo umbral) | 0.827 | 0.333 |
| otro_tema | solo_estilo (reentrenado) | 0.727 | 0.193 |
| otro_tema | propuesta (congelada) | 0.287 | 0.073 |
| otro_tema | propuesta (adaptación) | 0.827 | 0.540 |
| otro_tema | tesis_corregida | 1.000 | 1.000 |
| otro_tema | tesis_publicada | 1.000 | 1.000 |
| otro_tema | tesis_corregida_unida | 1.000 | 1.000 |
| otro_tema | stamatatos_2009 | 0.967 | 0.953 |
| otro_tema | oberreuter_replica | 0.880 | 0.760 |
| otro_tema | marcar_todo | 1.000 | 1.000 |
| otro_tema | marcar_al_azar | 1.000 | 1.000 |
