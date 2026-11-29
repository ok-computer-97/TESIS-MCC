# PAN-PC-11 ajustando solo en PAN-PC-10

4753 documentos. Reglas en `PAN10.md`. Métrica de implementación propia.

| metodo | paradigma | valor | ic95_inf | ic95_sup | precision | recall | granularidad |
|---|---|---|---|---|---|---|---|
| estilo_palabras | supervisado | 0.385 | 0.372 | 0.399 | 0.510 | 0.310 | 1.000 |
| solo_estilo | supervisado | 0.372 | 0.358 | 0.386 | 0.509 | 0.294 | 1.001 |
| oberreuter_replica | no_supervisado | 0.237 | 0.228 | 0.246 | 0.216 | 0.365 | 1.209 |
| propuesta_pan10 | no_supervisado | 0.230 | 0.218 | 0.242 | 0.376 | 0.179 | 1.075 |
| stamatatos_2009 | no_supervisado | 0.174 | 0.165 | 0.182 | 0.148 | 0.430 | 1.407 |

## Cifras publicadas

| sistema | paradigma | plagdet | precision | recall | granularidad |
|---|---|---|---|---|---|
| Oberreuter et al. (ganador 2011) | no supervisado | 0.330 | 0.310 | 0.340 | 1.000 |
| Stamatatos 2009 (base) | no supervisado | 0.190 | 0.140 | 0.410 | 1.210 |
| Kestemont et al. | no supervisado | 0.170 | 0.110 | 0.430 | 1.030 |
| Akiva | no supervisado | 0.080 | 0.070 | 0.130 | 1.050 |
| Rao et al. | no supervisado | 0.070 | 0.080 | 0.110 | 1.480 |
| Bensalem et al. 2014, cuadro 2 | supervisado | 0.280 | 0.220 | 0.500 | 1.130 |

## Contrastes (IC 95 %)

| contraste | diferencia | ic95_inf | ic95_sup |
|---|---|---|---|
| estilo_palabras − solo_estilo | 0.013 | 0.008 | 0.019 |
| solo_estilo − oberreuter_replica | 0.135 | 0.124 | 0.146 |
