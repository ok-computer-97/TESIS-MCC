# Medidas clásicas en la prueba nueva

| variante | nivel | metodo | exactitud | sensibilidad | especificidad | precision | f1 | exactitud_balanceada | VP | FP | FN | VN |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mismo_tema | caracter | propuesta | 0.836 | 0.666 | 0.856 | 0.348 | 0.457 | 0.761 | 1133364 | 2126490 | 568040 | 12645489 |
| mismo_tema | documento | propuesta | 0.707 | 0.700 | 0.713 | 0.709 | 0.705 | 0.707 | 105 | 43 | 45 | 107 |
| mismo_tema | caracter | propuesta_sin_gramatical | 0.846 | 0.630 | 0.871 | 0.360 | 0.458 | 0.751 | 1072599 | 1908340 | 628805 | 12863639 |
| mismo_tema | documento | propuesta_sin_gramatical | 0.690 | 0.647 | 0.733 | 0.708 | 0.676 | 0.690 | 97 | 40 | 53 | 110 |
| mismo_tema | caracter | estilo_palabras (reentrenado) | 0.836 | 0.566 | 0.868 | 0.330 | 0.417 | 0.717 | 962924 | 1956966 | 738480 | 12815013 |
| mismo_tema | documento | estilo_palabras (reentrenado) | 0.683 | 0.573 | 0.793 | 0.735 | 0.644 | 0.683 | 86 | 31 | 64 | 119 |
| mismo_tema | caracter | estilo_palabras (congelado) | 0.896 | 0.302 | 0.965 | 0.498 | 0.376 | 0.634 | 514039 | 518638 | 1187365 | 14253341 |
| mismo_tema | documento | estilo_palabras (congelado) | 0.640 | 0.427 | 0.853 | 0.744 | 0.542 | 0.640 | 64 | 22 | 86 | 128 |
| mismo_tema | caracter | propuesta (adaptación) | 0.789 | 0.630 | 0.807 | 0.274 | 0.382 | 0.719 | 1072361 | 2847394 | 629043 | 11924585 |
| mismo_tema | documento | propuesta (adaptación) | 0.620 | 0.720 | 0.520 | 0.600 | 0.655 | 0.620 | 108 | 72 | 42 | 78 |
| mismo_tema | caracter | tesis_corregida | 0.550 | 0.526 | 0.553 | 0.119 | 0.195 | 0.540 | 894665 | 6599246 | 806739 | 8172733 |
| mismo_tema | documento | tesis_corregida | 0.500 | 1.000 | 0.000 | 0.500 | 0.667 | 0.500 | 150 | 150 | 0 | 0 |
| mismo_tema | caracter | tesis_publicada | 0.787 | 0.166 | 0.859 | 0.120 | 0.139 | 0.513 | 282908 | 2083652 | 1418496 | 12688327 |
| mismo_tema | documento | tesis_publicada | 0.500 | 1.000 | 0.000 | 0.500 | 0.667 | 0.500 | 150 | 150 | 0 | 0 |
| mismo_tema | caracter | tesis_corregida_unida | 0.341 | 0.781 | 0.290 | 0.112 | 0.197 | 0.536 | 1328546 | 10484030 | 372858 | 4287949 |
| mismo_tema | documento | tesis_corregida_unida | 0.500 | 1.000 | 0.000 | 0.500 | 0.667 | 0.500 | 150 | 150 | 0 | 0 |
| mismo_tema | caracter | stamatatos_2009 | 0.754 | 0.515 | 0.781 | 0.213 | 0.302 | 0.648 | 876264 | 3233097 | 825140 | 11538882 |
| mismo_tema | documento | stamatatos_2009 | 0.517 | 0.987 | 0.047 | 0.509 | 0.671 | 0.517 | 148 | 143 | 2 | 7 |
| mismo_tema | caracter | oberreuter_replica | 0.845 | 0.508 | 0.884 | 0.335 | 0.404 | 0.696 | 863997 | 1712434 | 837407 | 13059545 |
| mismo_tema | documento | oberreuter_replica | 0.563 | 0.900 | 0.227 | 0.538 | 0.673 | 0.563 | 135 | 116 | 15 | 34 |
| mismo_tema | caracter | marcar_todo | 0.103 | 1.000 | 0.000 | 0.103 | 0.187 | 0.500 | 1701404 | 14771979 | 0 | 0 |
| mismo_tema | documento | marcar_todo | 0.500 | 1.000 | 0.000 | 0.500 | 0.667 | 0.500 | 150 | 150 | 0 | 0 |
| mismo_tema | caracter | marcar_al_azar | 0.727 | 0.211 | 0.786 | 0.102 | 0.137 | 0.498 | 358385 | 3159151 | 1343019 | 11612828 |
| mismo_tema | documento | marcar_al_azar | 0.503 | 1.000 | 0.007 | 0.502 | 0.668 | 0.503 | 150 | 149 | 0 | 1 |
| mismo_tema | caracter | no_marcar_nada | 0.897 | 0.000 | 1.000 | 0.000 | 0.000 | 0.500 | 0 | 0 | 1701404 | 14771979 |
| mismo_tema | documento | no_marcar_nada | 0.500 | 0.000 | 1.000 | 0.000 | 0.000 | 0.500 | 0 | 0 | 150 | 150 |
| otro_tema | caracter | propuesta | 0.838 | 0.833 | 0.838 | 0.371 | 0.514 | 0.836 | 1410608 | 2387301 | 282776 | 12384678 |
| otro_tema | documento | propuesta | 0.747 | 0.780 | 0.713 | 0.731 | 0.755 | 0.747 | 117 | 43 | 33 | 107 |
| otro_tema | caracter | propuesta_sin_gramatical | 0.851 | 0.809 | 0.856 | 0.392 | 0.528 | 0.832 | 1369190 | 2123441 | 324194 | 12648538 |
| otro_tema | documento | propuesta_sin_gramatical | 0.753 | 0.773 | 0.733 | 0.744 | 0.758 | 0.753 | 116 | 40 | 34 | 110 |
| otro_tema | caracter | estilo_palabras (reentrenado) | 0.853 | 0.856 | 0.853 | 0.400 | 0.545 | 0.855 | 1450011 | 2174232 | 243373 | 12597747 |
| otro_tema | documento | estilo_palabras (reentrenado) | 0.790 | 0.787 | 0.793 | 0.792 | 0.789 | 0.790 | 118 | 31 | 32 | 119 |
| otro_tema | caracter | estilo_palabras (congelado) | 0.913 | 0.518 | 0.958 | 0.589 | 0.551 | 0.738 | 877776 | 613310 | 815608 | 14158669 |
| otro_tema | documento | estilo_palabras (congelado) | 0.763 | 0.673 | 0.853 | 0.821 | 0.740 | 0.763 | 101 | 22 | 49 | 128 |
| otro_tema | caracter | propuesta (adaptación) | 0.780 | 0.734 | 0.785 | 0.281 | 0.407 | 0.759 | 1242960 | 3177236 | 450424 | 11594743 |
| otro_tema | documento | propuesta (adaptación) | 0.637 | 0.793 | 0.480 | 0.604 | 0.686 | 0.637 | 119 | 78 | 31 | 72 |
| otro_tema | caracter | tesis_corregida | 0.646 | 0.427 | 0.671 | 0.130 | 0.199 | 0.549 | 723577 | 4862246 | 969807 | 9909733 |
| otro_tema | documento | tesis_corregida | 0.500 | 1.000 | 0.000 | 0.500 | 0.667 | 0.500 | 150 | 150 | 0 | 0 |
| otro_tema | caracter | tesis_publicada | 0.810 | 0.148 | 0.886 | 0.130 | 0.138 | 0.517 | 251041 | 1680877 | 1442343 | 13091102 |
| otro_tema | documento | tesis_publicada | 0.500 | 1.000 | 0.000 | 0.500 | 0.667 | 0.500 | 150 | 150 | 0 | 0 |
| otro_tema | caracter | tesis_corregida_unida | 0.352 | 0.813 | 0.300 | 0.117 | 0.205 | 0.556 | 1376463 | 10346103 | 316921 | 4425876 |
| otro_tema | documento | tesis_corregida_unida | 0.500 | 1.000 | 0.000 | 0.500 | 0.667 | 0.500 | 150 | 150 | 0 | 0 |
| otro_tema | caracter | stamatatos_2009 | 0.771 | 0.613 | 0.789 | 0.250 | 0.355 | 0.701 | 1038088 | 3116879 | 655296 | 11655100 |
| otro_tema | documento | stamatatos_2009 | 0.520 | 0.993 | 0.047 | 0.510 | 0.674 | 0.520 | 149 | 143 | 1 | 7 |
| otro_tema | caracter | oberreuter_replica | 0.855 | 0.606 | 0.883 | 0.373 | 0.462 | 0.745 | 1026919 | 1726757 | 666465 | 13045222 |
| otro_tema | documento | oberreuter_replica | 0.580 | 0.933 | 0.227 | 0.547 | 0.690 | 0.580 | 140 | 116 | 10 | 34 |
| otro_tema | caracter | marcar_todo | 0.103 | 1.000 | 0.000 | 0.103 | 0.187 | 0.500 | 1693384 | 14771979 | 0 | 0 |
| otro_tema | documento | marcar_todo | 0.500 | 1.000 | 0.000 | 0.500 | 0.667 | 0.500 | 150 | 150 | 0 | 0 |
| otro_tema | caracter | marcar_al_azar | 0.727 | 0.210 | 0.786 | 0.101 | 0.136 | 0.498 | 355671 | 3164076 | 1337713 | 11607903 |
| otro_tema | documento | marcar_al_azar | 0.500 | 1.000 | 0.000 | 0.500 | 0.667 | 0.500 | 150 | 150 | 0 | 0 |
| otro_tema | caracter | no_marcar_nada | 0.897 | 0.000 | 1.000 | 0.000 | 0.000 | 0.500 | 0 | 0 | 1693384 | 14771979 |
| otro_tema | documento | no_marcar_nada | 0.500 | 0.000 | 1.000 | 0.000 | 0.000 | 0.500 | 0 | 0 | 150 | 150 |
