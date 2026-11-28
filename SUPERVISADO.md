# Experimento supervisado (PAN26)

Reglas escritas **antes** de ejecutar el experimento. Los resultados se añaden al final.

## Pregunta

¿Aprender el peso de las señales con etiquetas mejora frente a (a) promediarlas sin
entrenamiento (propuesta v1) y (b) el supervisado anterior?

## Datos (por nivel, semilla 42, orden barajado de `train`)

| Uso | Documentos |
|---|---|
| Entrenar modelos | `train[0:5000]` |
| Elegir umbral y modelo | `train[5000:7000]` |
| **Evaluación final (una sola vez)** | `train[9250:10500]` (1 250 documentos, nunca usados) |
| Referencia secundaria (**ya vista**) | `validation` (2 250) |

`train[7000:9250]` no se usa (fue la reserva de v2).

## Candidatos

| Nombre | Rasgos | Modelo |
|---|---|---|
| `lr_distancias` | 27 distancias de frontera (9 señales × ventanas 1, 2, 3) | Regresión logística (estandarizada) |
| `gbm_distancias` | las mismas 27 | HistGradientBoosting (300, 0.05) |
| `gbm_basico` | rasgos del supervisado anterior | HistGradientBoosting (300, 0.05) |
| `gbm_completo` | 27 distancias + su puntaje z por documento + rasgos del anterior | HistGradientBoosting (300, 0.05) |

No se ajustan hiperparámetros. Se elige el candidato con mayor F1 macro en
`train[5000:7000]`.

## Comparadores

`supervisado_anterior` (modelo guardado, entrenado con 3 000), `v1` (sin entrenamiento) y
`char_3gramas`. Todos los umbrales se fijan en `train[5000:7000]`.

## Contrastes (bootstrap pareado por documento, IC 95 %)

- **Principal:** elegido − `supervisado_anterior`, en `hard`, evaluación final.
- Secundarios: `lr_distancias` − `v1` (pesos aprendidos frente a promedio); elegido − `v1`;
  `gbm_basico` − `supervisado_anterior` (efecto de tener más documentos).
- «Mejora» = el IC 95 % queda por encima de 0. Azar: 0.50.

## Resultados (corrida `20261128-101848-supervisado-pan26`, ≈ 25 min, ≈ 3.9 GB)

`gbm_completo` fue elegido en los tres niveles. F1 macro en la evaluación final
(`train[9250:10500]`); azar = 0.50:

| Sistema | Tipo | easy | medium | hard |
|---|---|---|---|---|
| gbm_completo | supervisado | 0.968 | 0.597 | 0.638 |
| gbm_basico | supervisado | 0.962 | 0.585 | 0.631 |
| supervisado_anterior | supervisado | 0.961 | 0.585 | 0.630 |
| gbm_distancias | supervisado | 0.924 | 0.556 | 0.603 |
| lr_distancias | supervisado | 0.905 | 0.557 | 0.598 |
| v1 | no supervisado | 0.813 | 0.550 | 0.583 |
| char_3gramas | no supervisado | 0.719 | 0.523 | 0.564 |

- **Principal** (`hard`, elegido − anterior): +0.008 [+0.005, +0.011]. Hay mejora, pequeña.
- Pesos aprendidos frente a promedio (`lr_distancias` − v1): `easy` +0.092, `medium` +0.007,
  `hard` +0.015 [+0.011, +0.019].
- Más documentos por sí solos no aportan (`gbm_basico` − anterior ≈ 0): la ganancia viene de
  añadir las distancias de frontera.
- Reproducir: `uv run pan-estilo supervisado --verificar 20261128-101848-supervisado-pan26`.
