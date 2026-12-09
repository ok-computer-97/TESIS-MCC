# Controles de procedencia (C7)

Enmienda 5 de `PROPUESTA_ES.md`. **Exploratorio**: modelo final congelado, sin elegir nada en estos datos.

C7a: 107 documentos; 43 excluidos por falta de texto fuera del tramo.

C7b: 127 anfitrionas (1 excluidas); donante de otro autor de la misma área de dos niveles en 125.

## resultados

| control | variante | documentos | casos | plagdet | precision | recall | granularidad | cobertura_media_caso | casos_tocados | documentos_marcados | similitud_donante_media |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C7a | mismo_documento | 107 | 272 | 0.156 | 0.184 | 0.135 | 1.000 | 0.135 | 0.176 | 0.439 | nan |
| C7a | mismo_tema (otro autor) | 107 | 272 | 0.451 | 0.463 | 0.439 | 1.000 | 0.439 | 0.463 | 0.710 | nan |
| C7a | sin inserción (prueba) | 150 | 0 | 0.000 | 0.000 | 0.000 | 1.000 | nan | nan | 0.287 | nan |
| C7b | mismo_autor | 127 | 335 | 0.308 | 0.437 | 0.238 | 1.000 | 0.238 | 0.275 | 0.441 | 0.339 |
| C7b | otro_autor | 127 | 335 | 0.379 | 0.507 | 0.303 | 1.000 | 0.303 | 0.346 | 0.559 | 0.262 |
| C7b | ninguna | 127 | 0 | 0.000 | 0.000 | 0.000 | 1.000 | nan | nan | 0.181 | nan |

## contrastes

| control | contraste | casos_tocados_dif | casos_tocados_inf | casos_tocados_sup | cobertura_media_caso_dif | cobertura_media_caso_inf | cobertura_media_caso_sup |
|---|---|---|---|---|---|---|---|
| C7a | otro autor − misma tesis | 0.287 | 0.223 | 0.355 | 0.304 | 0.239 | 0.371 |
| C7b | otro autor − mismo autor | 0.072 | 0.019 | 0.121 | 0.065 | 0.021 | 0.110 |

## similitud_tfidf_prueba

| variante | mean | median | count |
|---|---|---|---|
| mismo_tema | 0.183 | 0.180 | 399 |
| otro_tema | 0.082 | 0.076 | 399 |

Nota: la corrida 20261209-181305 repite esta con el mismo modelo y los mismos documentos, y añade la diferencia pareada en documentos marcados (que la enmienda 5 incluye en la lectura). Sus resultados son idénticos a los de esta.
