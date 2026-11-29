# Propuesta en español: mejoras sobre el desarrollo

Reglas en la enmienda 1 de `PROPUESTA_ES.md`. Cifras de desarrollo, no de prueba.

| paso | plagdet | precision | recall | documentos_extra | ventanas_totales | diferencia | dif_inf | dif_sup | cumple |
|---|---|---|---|---|---|---|---|---|---|
| M0 punto de partida | 0.370 | 0.343 | 0.402 | 0 | 75954 |  |  |  |  |
| M1 otro_tema | 0.364 | 0.350 | 0.379 | 440 | 117855 | -0.006 | -0.021 | 0.008 | False |
| M2 semilla 43 | 0.373 | 0.335 | 0.420 | 877 | 152152 | 0.003 | -0.011 | 0.016 | False |
| M3 vecindad | 0.371 | 0.358 | 0.386 | 0 | 75954 | 0.002 | -0.013 | 0.016 | False |
| M4 lento | 0.360 | 0.337 | 0.388 | 0 | 75954 | -0.009 | -0.021 | 0.002 | False |
| M4 pequeno | 0.355 | 0.340 | 0.373 | 0 | 75954 | -0.015 | -0.026 | -0.004 | False |
| M4 regular | 0.361 | 0.337 | 0.391 | 0 | 75954 | -0.008 | -0.020 | 0.003 | False |
| M4 grande | 0.353 | 0.324 | 0.388 | 0 | 75954 | -0.017 | -0.030 | -0.004 | False |
| final sin gramatical | 0.361 | 0.341 | 0.384 | 0 | 75954 |  |  |  |  |

Diseño final: `{"base": 400, "multi": false, "clases": true}`
