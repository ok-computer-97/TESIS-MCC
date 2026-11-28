# Complemento PAN-PC-11

## Métodos por oración con oraciones consecutivas unidas

| metodo | notas | valor | ic95_inf | ic95_sup | precision | recall | granularidad |
|---|---|---|---|---|---|---|---|
| tesis_corregida_unida | global; corrección posterior | 0.036 | 0.034 | 0.038 | 0.057 | 0.403 | 5.922 |
| tesis_publicada_unida | documento; corrección posterior | 0.042 | 0.040 | 0.044 | 0.069 | 0.145 | 3.697 |

## Diagnóstico: mejor variante por conjunto de señales (optimista, no selecciona nada)

| ventana | distancia | senales | fusion | regla | plagdet |
|---|---|---|---|---|---|
| 1000 | nd1 | car | media | global | 0.242 |
| 1000 | nd1 | car+pos+func+punt+mascara | media | global | 0.241 |
| 1000 | nd1 | car+pos+func+punt | media | global | 0.240 |
| 400 | nd1 | car+func+punt | media_z | global | 0.233 |
| 400 | nd1 | todas | media_z | global | 0.225 |
