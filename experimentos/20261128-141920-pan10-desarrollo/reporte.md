# Desarrollo en PAN-PC-10

| paso | cambio | plagdet | precision | recall | granularidad | diferencia | dif_inf | dif_sup | aceptado |
|---|---|---|---|---|---|---|---|---|---|
| E0+E1 | base 200 | 0.388 | 0.388 | 0.393 | 1.009 |  |  |  |  |
| E0+E1 | base 400 | 0.393 | 0.389 | 0.399 | 1.001 |  |  |  |  |
| E0+E1 | base 1000 | 0.339 | 0.345 | 0.334 | 1.000 |  |  |  |  |
| E2 | compuerta | 0.394 | 0.395 | 0.395 | 1.001 | 0.001 | -0.010 | 0.010 | False |
| E3 | multi | 0.386 | 0.386 | 0.386 | 1.001 | -0.008 | -0.015 | 0.001 | False |
| E4 | clases | 0.390 | 0.392 | 0.388 | 1.001 | -0.004 | -0.010 | 0.003 | False |
| E5 | estilo | 0.425 | 0.470 | 0.388 | 1.001 | 0.031 | 0.020 | 0.043 | True |
| E6 | palabras | 0.435 | 0.463 | 0.412 | 1.003 | 0.010 | 0.002 | 0.019 | True |

Diseño congelado: `{"base": 400, "posproceso": true, "estilo": true}` y la versión con palabras.
