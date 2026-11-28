# Desarrollo en PAN-PC-10

| paso | cambio | plagdet | precision | recall | granularidad | diferencia | dif_inf | dif_sup | aceptado |
|---|---|---|---|---|---|---|---|---|---|
| E0 | base 200 | 0.227 | 0.369 | 0.341 | 1.945 |  |  |  |  |
| E0 | base 400 | 0.300 | 0.347 | 0.399 | 1.359 |  |  |  |  |
| E0 | base 1000 | 0.310 | 0.343 | 0.310 | 1.071 |  |  |  |  |
| E1 | posproceso | 0.339 | 0.345 | 0.334 | 1.000 | 0.029 | 0.023 | 0.035 | True |
| E2 | compuerta | 0.350 | 0.345 | 0.355 | 1.000 | 0.010 | -0.001 | 0.021 | False |
| E3 | multi | 0.353 | 0.353 | 0.353 | 1.000 | 0.014 | 0.008 | 0.020 | True |
| E4 | clases | 0.353 | 0.370 | 0.338 | 1.000 | 0.000 | -0.006 | 0.006 | False |
| E5 | estilo | 0.378 | 0.428 | 0.339 | 1.000 | 0.025 | 0.016 | 0.034 | True |
| E6 | palabras | 0.383 | 0.425 | 0.349 | 1.000 | 0.005 | -0.001 | 0.012 | False |

Diseño congelado: `{"base": 1000, "posproceso": true, "multi": true, "estilo": true}` y la versión con palabras.
