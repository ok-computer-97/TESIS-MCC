# Pregunta de investigación ajustada a PAN 2026

Borrador de trabajo. **No modifica la tesis.** Redactado el 2026-11-28, antes de conocer los
resultados de la propuesta (sí se conocían los de la primera corrida de líneas base).

## Pregunta
¿En qué medida la combinación de ventanas de contexto, varias vistas estilométricas y calibración
dentro de cada documento mejora la detección **de cambios de autor entre oraciones consecutivas**,
frente a líneas base intrínsecas simples, en el corpus PAN 2026?

## Qué cambia respecto de la pregunta actual de la tesis
| | Pregunta actual | Pregunta ajustada |
|---|---|---|
| Qué se detecta | Variaciones que delatan plagio no literal | Fronteras de cambio de autor |
| Unidad | Oración anómala | Par de oraciones vecinas |
| Representación | Secuencias POS | Varias vistas; POS es una de ellas |
| Corpus | Trabajos académicos en español | PAN 2026, ficción en inglés |
| Métrica | F1 de detección | F1 macro sobre pares |

## Hipótesis
- **H1:** la propuesta supera a los 3-gramas de caracteres en `hard` (IC 95 % de la diferencia
  pareada por encima de 0).
- **H2:** usar ventanas de más de una oración mejora frente a comparar solo las dos vecinas.
- **H3:** añadir vistas POS aporta sobre usar solo caracteres.

## Cómo se decide cada hipótesis
- **H1:** diferencia propuesta − `char_3gramas` en validación (`outputs/propuesta/resumen.csv`).
- **H2:** mejor variante (elegida en ajuste) con w > 1 frente a la mejor con w = 1.
- **H3:** mejor variante `car+pos` frente a la mejor `car`.

Para H2 y H3 las variantes se eligen en ajuste y se comparan en validación, con IC 95 %.

## Límites
No se evalúa plagio, ni idioma español, ni documentos con un autor dominante y fragmentos
insertados.

## Resultados (2026-11-28, tras la corrida)

Esta sección se añadió **después** de ejecutar; lo anterior no se modificó.

| Hipótesis | easy | medium | hard |
|---|---|---|---|
| H1: propuesta > 3-gramas de caracteres | apoyada, +0.098 [+0.092, +0.103] | apoyada, +0.027 [+0.023, +0.030] | apoyada, +0.021 [+0.017, +0.024] |
| H2: ventanas > 1 frente a 1 | no apoyada, −0.090 [−0.094, −0.086] | apoyada, +0.017 [+0.014, +0.020] | no apoyada, −0.000 [−0.003, +0.002] |
| H3: car+pos frente a car | apoyada, +0.011 [+0.008, +0.014] | no apoyada, +0.000 [−0.003, +0.003] | apoyada, +0.006 [+0.003, +0.009] |

IC 95 % sin corrección por multiplicidad (9 contrastes).
