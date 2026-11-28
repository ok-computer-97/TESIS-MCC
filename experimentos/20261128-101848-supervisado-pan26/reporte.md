# Experimento supervisado PAN26

Reglas en `SUPERVISADO.md`.

## F1 macro: train[9250:10500]

| metodo | easy | hard | medium |
|---|---|---|---|
| char_3gramas | 0.719 | 0.564 | 0.523 |
| gbm_basico | 0.962 | 0.631 | 0.585 |
| gbm_completo | 0.968 | 0.638 | 0.597 |
| gbm_distancias | 0.924 | 0.603 | 0.556 |
| lr_distancias | 0.905 | 0.598 | 0.557 |
| supervisado_anterior | 0.961 | 0.630 | 0.585 |
| v1 | 0.813 | 0.583 | 0.550 |

## F1 macro: validation

| metodo | easy | hard | medium |
|---|---|---|---|
| char_3gramas | 0.716 | 0.565 | 0.522 |
| gbm_basico | 0.963 | 0.630 | 0.586 |
| gbm_completo | 0.969 | 0.640 | 0.598 |
| gbm_distancias | 0.926 | 0.602 | 0.553 |
| lr_distancias | 0.905 | 0.598 | 0.553 |
| supervisado_anterior | 0.962 | 0.630 | 0.584 |
| v1 | 0.814 | 0.586 | 0.548 |

## Contrastes

| nivel | particion | contraste | elegido | diferencia | ic95_inf | ic95_sup |
|---|---|---|---|---|---|---|
| easy | train[9250:10500] | elegido − supervisado_anterior | gbm_completo | 0.006 | 0.005 | 0.007 |
| easy | train[9250:10500] | lr_distancias − v1 | gbm_completo | 0.092 | 0.088 | 0.096 |
| easy | train[9250:10500] | elegido − v1 | gbm_completo | 0.155 | 0.150 | 0.160 |
| easy | train[9250:10500] | gbm_basico − supervisado_anterior | gbm_completo | 0.000 | -0.001 | 0.001 |
| easy | validation | elegido − supervisado_anterior | gbm_completo | 0.007 | 0.006 | 0.008 |
| easy | validation | lr_distancias − v1 | gbm_completo | 0.091 | 0.088 | 0.094 |
| easy | validation | elegido − v1 | gbm_completo | 0.155 | 0.152 | 0.159 |
| easy | validation | gbm_basico − supervisado_anterior | gbm_completo | 0.000 | -0.000 | 0.001 |
| medium | train[9250:10500] | elegido − supervisado_anterior | gbm_completo | 0.012 | 0.007 | 0.016 |
| medium | train[9250:10500] | lr_distancias − v1 | gbm_completo | 0.007 | 0.004 | 0.010 |
| medium | train[9250:10500] | elegido − v1 | gbm_completo | 0.046 | 0.041 | 0.052 |
| medium | train[9250:10500] | gbm_basico − supervisado_anterior | gbm_completo | 0.000 | -0.002 | 0.003 |
| medium | validation | elegido − supervisado_anterior | gbm_completo | 0.014 | 0.011 | 0.017 |
| medium | validation | lr_distancias − v1 | gbm_completo | 0.005 | 0.002 | 0.007 |
| medium | validation | elegido − v1 | gbm_completo | 0.050 | 0.045 | 0.054 |
| medium | validation | gbm_basico − supervisado_anterior | gbm_completo | 0.002 | -0.000 | 0.003 |
| hard | train[9250:10500] | elegido − supervisado_anterior | gbm_completo | 0.008 | 0.005 | 0.011 |
| hard | train[9250:10500] | lr_distancias − v1 | gbm_completo | 0.015 | 0.011 | 0.019 |
| hard | train[9250:10500] | elegido − v1 | gbm_completo | 0.055 | 0.048 | 0.061 |
| hard | train[9250:10500] | gbm_basico − supervisado_anterior | gbm_completo | 0.001 | -0.002 | 0.003 |
| hard | validation | elegido − supervisado_anterior | gbm_completo | 0.010 | 0.008 | 0.012 |
| hard | validation | lr_distancias − v1 | gbm_completo | 0.012 | 0.009 | 0.015 |
| hard | validation | elegido − v1 | gbm_completo | 0.054 | 0.050 | 0.059 |
| hard | validation | gbm_basico − supervisado_anterior | gbm_completo | 0.000 | -0.001 | 0.002 |
