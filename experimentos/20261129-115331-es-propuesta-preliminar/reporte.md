# Comparación preliminar (documentos de desarrollo)

No es la prueba final.

| paradigma | metodo | valor | ic95_inf | ic95_sup | precision | recall | granularidad | con_insercion_marcados | sin_insercion_marcados | dif_propuesta_inf |
|---|---|---|---|---|---|---|---|---|---|---|
| supervisado | propuesta (fuera de muestra, CV) | 0.370 | 0.345 | 0.396 | 0.344 | 0.402 | 1.002 | 0.659 | 0.302 | 0.000 |
| no_supervisado | oberreuter_replica | 0.260 | 0.240 | 0.278 | 0.251 | 0.340 | 1.162 | 0.877 | 0.787 | 0.090 |
| no_supervisado | propuesta (adaptación) | 0.250 | 0.229 | 0.271 | 0.220 | 0.317 | 1.055 | 0.718 | 0.490 | 0.096 |
| supervisado | estilo_palabras (congelado) | 0.200 | 0.173 | 0.228 | 0.457 | 0.128 | 1.000 | 0.375 | 0.185 | 0.140 |
| no_supervisado | stamatatos_2009 | 0.180 | 0.168 | 0.192 | 0.161 | 0.432 | 1.471 | 0.970 | 0.936 | 0.167 |
| no_supervisado | marcar_todo | 0.164 | 0.150 | 0.177 | 0.089 | 1.000 | 1.000 | 1.000 | 1.000 | 0.183 |
| no_supervisado | marcar_al_azar | 0.098 | 0.092 | 0.105 | 0.100 | 0.212 | 1.608 | 1.000 | 1.000 | 0.248 |
| no_supervisado | tesis_corregida_unida | 0.073 | 0.068 | 0.079 | 0.099 | 0.745 | 4.180 | 1.000 | 1.000 | 0.273 |
| no_supervisado | tesis_publicada | 0.065 | 0.060 | 0.070 | 0.111 | 0.138 | 2.747 | 1.000 | 1.000 | 0.282 |
| no_supervisado | tesis_corregida | 0.050 | 0.046 | 0.053 | 0.113 | 0.471 | 11.858 | 1.000 | 1.000 | 0.296 |
