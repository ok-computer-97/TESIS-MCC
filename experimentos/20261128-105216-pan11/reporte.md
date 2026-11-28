# PAN-PC-11: detección intrínseca

4753 documentos, 11443 casos. Reglas y enmienda en `PAN11.md`. La métrica es una implementación propia de las definiciones publicadas (no es el script oficial).

## Resultados de este proyecto (valor = plagdet)

`notas` = variante elegida con más frecuencia entre los pliegues.

| metodo | paradigma | notas | valor | ic95_inf | ic95_sup | precision | recall | granularidad |
|---|---|---|---|---|---|---|---|---|
| supervisado | supervisado | gbm_ventanas · 400 | 0.292 | 0.282 | 0.303 | 0.347 | 0.325 | 1.217 |
| propuesta | no_supervisado | 1000 · nd1 · car · media · global | 0.238 | 0.226 | 0.249 | 0.262 | 0.235 | 1.059 |
| stamatatos_2009 | no_supervisado | parámetros del artículo | 0.174 | 0.165 | 0.182 | 0.148 | 0.430 | 1.407 |
| longitud | no_supervisado | 1000 · global | 0.123 | 0.115 | 0.131 | 0.103 | 0.179 | 1.091 |
| marcar_todo | no_supervisado | trivial | 0.112 | 0.107 | 0.116 | 0.059 | 1.000 | 1.000 |
| marcar_al_azar | no_supervisado | trivial 6 % | 0.062 | 0.059 | 0.065 | 0.060 | 0.214 | 1.858 |
| tesis_publicada | no_supervisado | documento | 0.041 | 0.039 | 0.043 | 0.089 | 0.090 | 3.522 |
| tesis_corregida | no_supervisado | global | 0.031 | 0.030 | 0.033 | 0.078 | 0.243 | 12.540 |

## Cifras publicadas

| sistema | paradigma | plagdet | precision | recall | granularidad |
|---|---|---|---|---|---|
| Oberreuter et al. (ganador 2011) | no supervisado | 0.330 | 0.310 | 0.340 | 1.000 |
| Stamatatos 2009 (base) | no supervisado | 0.190 | 0.140 | 0.410 | 1.210 |
| Kestemont et al. | no supervisado | 0.170 | 0.110 | 0.430 | 1.030 |
| Akiva | no supervisado | 0.080 | 0.070 | 0.130 | 1.050 |
| Rao et al. | no supervisado | 0.070 | 0.080 | 0.110 | 1.480 |
| Bensalem et al. 2014, cuadro 2 (el resumen dice 0.2666) | supervisado | 0.280 | 0.220 | 0.500 | 1.130 |

## Contrastes (diferencia de plagdet, IC 95 %)

| contraste | diferencia | ic95_inf | ic95_sup |
|---|---|---|---|
| propuesta − stamatatos_2009 | 0.064 | 0.055 | 0.073 |
| supervisado − propuesta | 0.055 | 0.047 | 0.063 |
| tesis_corregida − tesis_publicada | -0.010 | -0.011 | -0.008 |
