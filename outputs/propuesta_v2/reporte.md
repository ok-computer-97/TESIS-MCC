# Propuesta v2: resultados en reserva

Variante y umbral elegidos en ajuste. Ver `PROPUESTA_v2.md`.

## Resumen (v2_menos_sistema: diferencia de F1 macro e IC 95 %)

| nivel | sistema | variante | f1_macro | precision_cambio | recall_cambio | v2_menos_sistema |
|---|---|---|---|---|---|---|
| easy | v2 | todas · ninguno · w1 | 0.813 | 0.733 | 0.749 | +0.000 [+0.000, +0.000] |
| easy | v1 | todas · w1 · cruda | 0.813 | 0.733 | 0.749 | +0.000 [+0.000, +0.000] |
| easy | char_3gramas | char_3gramas | 0.718 | 0.609 | 0.605 | +0.095 [+0.090, +0.101] |
| easy | longitud | longitud | 0.788 | 0.793 | 0.611 | +0.025 [+0.018, +0.031] |
| easy | predict_0 | predict_0 | 0.410 | 0.000 | 0.000 | +0.403 [+0.397, +0.409] |
| easy | supervisado | supervisado | 0.964 | 0.952 | 0.946 | -0.151 [-0.154, -0.147] |
| medium | v2 | car+pos+func+punt · ninguno · multi | 0.552 | 0.135 | 0.164 | +0.000 [+0.000, +0.000] |
| medium | v1 | car+pos+func+punt · multi · cruda | 0.552 | 0.135 | 0.164 | +0.000 [+0.000, +0.000] |
| medium | char_3gramas | char_3gramas | 0.523 | 0.083 | 0.108 | +0.029 [+0.026, +0.033] |
| medium | longitud | longitud | 0.499 | 0.044 | 0.031 | +0.053 [+0.049, +0.057] |
| medium | predict_0 | predict_0 | 0.489 | 0.000 | 0.000 | +0.063 [+0.060, +0.067] |
| medium | supervisado | supervisado | 0.585 | 0.240 | 0.175 | -0.033 [-0.038, -0.028] |
| hard | v2 | car+pos+func+punt · mascara · multi | 0.586 | 0.336 | 0.387 | +0.000 [+0.000, +0.000] |
| hard | v1 | car+pos+func+punt · multi · cruda | 0.586 | 0.335 | 0.396 | -0.000 [-0.002, +0.001] |
| hard | char_3gramas | char_3gramas | 0.568 | 0.310 | 0.351 | +0.018 [+0.014, +0.022] |
| hard | longitud | longitud | 0.488 | 0.190 | 0.167 | +0.099 [+0.093, +0.104] |
| hard | predict_0 | predict_0 | 0.441 | 0.000 | 0.000 | +0.145 [+0.140, +0.150] |
| hard | supervisado | supervisado | 0.631 | 0.429 | 0.394 | -0.045 [-0.050, -0.040] |

## Ablación (qué aporta cada cambio)

| nivel | paso | f1_macro | vs_v1 | vs_v1_corregida |
|---|---|---|---|---|
| easy | v1 | 0.813 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| easy | v1 corregida | 0.813 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| easy | + funcsec | 0.796 | -0.016 [-0.018, -0.015] | -0.016 [-0.018, -0.015] |
| easy | + mascara | 0.811 | -0.002 [-0.004, -0.001] | -0.002 [-0.004, -0.001] |
| easy | + pos3 | 0.804 | -0.009 [-0.010, -0.008] | -0.009 [-0.010, -0.008] |
| easy | + las tres | 0.788 | -0.025 [-0.027, -0.023] | -0.025 [-0.027, -0.023] |
| medium | v1 | 0.552 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| medium | v1 corregida | 0.552 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| medium | + funcsec | 0.550 | -0.001 [-0.003, -0.000] | -0.001 [-0.003, -0.000] |
| medium | + mascara | 0.552 | -0.000 [-0.001, +0.001] | -0.000 [-0.001, +0.001] |
| medium | + pos3 | 0.550 | -0.002 [-0.003, -0.000] | -0.002 [-0.003, -0.000] |
| medium | + las tres | 0.550 | -0.002 [-0.003, +0.000] | -0.002 [-0.003, +0.000] |
| hard | v1 | 0.586 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| hard | v1 corregida | 0.586 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| hard | + funcsec | 0.582 | -0.005 [-0.006, -0.003] | -0.005 [-0.006, -0.003] |
| hard | + mascara | 0.586 | -0.000 [-0.002, +0.001] | -0.000 [-0.002, +0.001] |
| hard | + pos3 | 0.583 | -0.003 [-0.005, -0.002] | -0.003 [-0.005, -0.002] |
| hard | + las tres | 0.580 | -0.006 [-0.008, -0.004] | -0.006 [-0.008, -0.004] |

## Diagnóstico de señales en desarrollo (hard, ventana 1 y 3)

AUC 0.5 = no separa. `spearman_long` y `spearman_car`: parecido con la longitud y con los 3-gramas de caracteres.

| nivel | senal | ventana | fraccion_sin_dato | auc | spearman_long | spearman_car |
|---|---|---|---|---|---|---|
| hard | car | 1 | 0.000 | 0.635 | -0.028 | 1.000 |
| hard | car | 3 | 0.000 | 0.614 | -0.084 | 1.000 |
| hard | pos | 1 | 0.000 | 0.599 | -0.027 | 0.425 |
| hard | pos | 3 | 0.000 | 0.590 | -0.052 | 0.481 |
| hard | func | 1 | 0.000 | 0.589 | -0.012 | 0.676 |
| hard | func | 3 | 0.000 | 0.588 | -0.039 | 0.709 |
| hard | punt | 1 | 0.000 | 0.627 | 0.038 | 0.203 |
| hard | punt | 3 | 0.000 | 0.605 | 0.037 | 0.258 |
| hard | long | 1 | 0.000 | 0.493 | 1.000 | -0.028 |
| hard | long | 3 | 0.000 | 0.486 | 1.000 | -0.084 |
| hard | lev | 1 | 0.000 | 0.562 | -0.140 | 0.252 |
| hard | lev | 3 | 0.000 | 0.555 | -0.231 | 0.338 |
| hard | funcsec | 1 | 0.000 | 0.607 | -0.017 | 0.698 |
| hard | funcsec | 3 | 0.000 | 0.604 | -0.051 | 0.747 |
| hard | mascara | 1 | 0.000 | 0.610 | -0.061 | 0.438 |
| hard | mascara | 3 | 0.000 | 0.600 | -0.102 | 0.554 |
| hard | pos3 | 1 | 0.000 | 0.590 | -0.010 | 0.409 |
| hard | pos3 | 3 | 0.000 | 0.595 | -0.045 | 0.500 |
