# Resultados de la propuesta (validación)

Variante, regla y umbral elegidos **solo en ajuste**. Ver `PROPUESTA.md`.

## Resumen

| nivel | sistema | variante | regla | f1_macro | ic95 |
|---|---|---|---|---|---|
| easy | propuesta (fronteras) | todas · w1 · cruda | global | 0.814 | [0.810, 0.818] |
| easy | propuesta (agrupamiento) | grupos · w1 | global | 0.559 | [0.549, 0.569] |
| easy | char_3gramas | char_3gramas | global | 0.716 | [0.711, 0.721] |
| easy | longitud | longitud | global | 0.788 | [0.783, 0.794] |
| easy | predict_0 | predict_0 | fija | 0.411 | [0.407, 0.415] |
| medium | propuesta (fronteras) | car+pos+func+punt · multi · cruda | global | 0.549 | [0.545, 0.552] |
| medium | propuesta (agrupamiento) | grupos · w3 | global | 0.524 | [0.521, 0.527] |
| medium | char_3gramas | char_3gramas | global | 0.522 | [0.519, 0.525] |
| medium | longitud | longitud | documento | 0.499 | [0.497, 0.501] |
| medium | predict_0 | predict_0 | fija | 0.489 | [0.488, 0.489] |
| hard | propuesta (fronteras) | car+pos+func+punt · multi · cruda | global | 0.585 | [0.581, 0.589] |
| hard | propuesta (agrupamiento) | grupos · w1 | global | 0.512 | [0.507, 0.517] |
| hard | char_3gramas | char_3gramas | global | 0.564 | [0.561, 0.568] |
| hard | longitud | longitud | documento | 0.485 | [0.482, 0.488] |
| hard | predict_0 | predict_0 | fija | 0.441 | [0.438, 0.443] |

## Diferencias pareadas (IC 95 %, bootstrap por documento)

| nivel | sistema | dif_vs_char_3gramas | dif_vs_longitud | dif_vs_predict_0 |
|---|---|---|---|---|
| easy | propuesta (fronteras) | +0.098 [+0.092, +0.103] | +0.026 [+0.020, +0.032] | +0.403 [+0.397, +0.409] |
| easy | propuesta (agrupamiento) | -0.158 [-0.169, -0.147] | -0.230 [-0.240, -0.219] | +0.148 [+0.139, +0.157] |
| easy | char_3gramas | +0.000 [+0.000, +0.000] | -0.072 [-0.080, -0.064] | +0.306 [+0.299, +0.312] |
| easy | longitud | +0.072 [+0.064, +0.080] | +0.000 [+0.000, +0.000] | +0.378 [+0.371, +0.384] |
| easy | predict_0 | -0.306 [-0.312, -0.299] | -0.378 [-0.384, -0.371] | +0.000 [+0.000, +0.000] |
| medium | propuesta (fronteras) | +0.027 [+0.023, +0.030] | +0.049 [+0.045, +0.053] | +0.060 [+0.057, +0.063] |
| medium | propuesta (agrupamiento) | +0.002 [-0.002, +0.006] | +0.025 [+0.022, +0.028] | +0.035 [+0.033, +0.038] |
| medium | char_3gramas | +0.000 [+0.000, +0.000] | +0.023 [+0.019, +0.026] | +0.033 [+0.030, +0.036] |
| medium | longitud | -0.023 [-0.026, -0.019] | +0.000 [+0.000, +0.000] | +0.010 [+0.008, +0.012] |
| medium | predict_0 | -0.033 [-0.036, -0.030] | -0.010 [-0.012, -0.008] | +0.000 [+0.000, +0.000] |
| hard | propuesta (fronteras) | +0.021 [+0.017, +0.024] | +0.100 [+0.095, +0.105] | +0.145 [+0.140, +0.149] |
| hard | propuesta (agrupamiento) | -0.052 [-0.058, -0.046] | +0.027 [+0.020, +0.033] | +0.072 [+0.067, +0.076] |
| hard | char_3gramas | +0.000 [+0.000, +0.000] | +0.079 [+0.074, +0.084] | +0.124 [+0.120, +0.128] |
| hard | longitud | -0.079 [-0.084, -0.074] | +0.000 [+0.000, +0.000] | +0.045 [+0.042, +0.048] |
| hard | predict_0 | -0.124 [-0.128, -0.120] | -0.045 [-0.048, -0.042] | +0.000 [+0.000, +0.000] |

## F1 según número de autores

| nivel | sistema | f1_2_autores | f1_3_autores | f1_4_autores |
|---|---|---|---|---|
| easy | propuesta (fronteras) | 0.783 | 0.819 | 0.813 |
| easy | propuesta (agrupamiento) | 0.692 | 0.636 | 0.494 |
| easy | char_3gramas | 0.671 | 0.714 | 0.718 |
| easy | longitud | 0.790 | 0.803 | 0.777 |
| easy | predict_0 | 0.460 | 0.420 | 0.389 |
| medium | propuesta (fronteras) | 0.529 | 0.549 | 0.554 |
| medium | propuesta (agrupamiento) | 0.516 | 0.525 | 0.522 |
| medium | char_3gramas | 0.505 | 0.521 | 0.529 |
| medium | longitud | 0.501 | 0.499 | 0.494 |
| medium | predict_0 | 0.496 | 0.489 | 0.480 |
| hard | propuesta (fronteras) | 0.556 | 0.592 | 0.583 |
| hard | propuesta (agrupamiento) | 0.559 | 0.543 | 0.482 |
| hard | char_3gramas | 0.535 | 0.565 | 0.566 |
| hard | longitud | 0.488 | 0.486 | 0.480 |
| hard | predict_0 | 0.472 | 0.448 | 0.423 |

## Variantes evaluadas

408 filas en `todas_las_variantes.csv`.

## Hipótesis

Contraste de H2 y H3 (definidas en `PREGUNTA.md`): [hipotesis.md](hipotesis.md). H1 es la columna
`dif_vs_char_3gramas` de la tabla de diferencias.
