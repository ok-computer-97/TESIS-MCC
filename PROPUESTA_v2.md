# Propuesta v2: señales de orden de palabras

Declarada el 2026-11-28, antes de ejecutar v2 sobre `ajuste` o `reserva`. La carpeta no está bajo
git; conviene versionarla para que la fecha sea verificable.

**Antecedente:** las señales se eligieron conociendo los resultados de la primera propuesta.

## Cambios respecto de v1
1. **Defecto corregido:** si un lado de una ventana no tiene ningún rasgo de una vista, esa distancia
   se omite (antes valía 1). Se promedian las disponibles; si no hay ninguna, vale 0.
2. **Señales nuevas** (cada una con 1-3 gramas):
   - `funcsec`: secuencias de palabras de clases cerradas (ADP, AUX, CCONJ, DET, PART, PRON, SCONJ).
   - `mascara`: texto con las clases abiertas (NOUN, PROPN, VERB, ADJ, ADV, INTJ, NUM, X) como `*`.
   - `pos3`: solo tríos de categorías POS.

Las clases se definen con UPOS, por lo que el mismo código sirve con un modelo spaCy en español.

## Particiones (por documento, semilla 42)
| Partición | Origen | Uso |
|---|---|---|
| ajuste | `train` [3000:5000], igual que v1 | Elegir variante y umbral |
| desarrollo | `train` [5000:7000] | Diagnóstico de cada señal; no selecciona |
| reserva | `train` [7000:9250], no usada antes | Evaluación final, **una sola vez** |

`train` [0:3000] entrenó el modelo supervisado. La validación ya se miró y no se usa aquí.

## Rejilla (20 variantes por nivel)
- Base: `car+pos+func+punt` o `todas`.
- Extra: ninguno; `funcsec`; `mascara`; `pos3`; los tres.
- Ventana: `w1` o multiescala {1,2,3}.
- Fijos: distancia cruda, sin picos, umbral global.

Se descartan percentil, picos, regla por documento y agrupamiento porque ninguno ganó en **ajuste**
en v1.

## Reglas
- Variante y umbral: máximo F1 macro en ajuste, por nivel.
- **Contraste principal:** ganadora v2 menos ganadora v1 (sin cambios) en `reserva`, nivel `hard`,
  bootstrap pareado por documento. Hay mejora solo si el IC 95 % queda por encima de 0.
- Comparadores en reserva: v1, `char_3gramas`, `longitud`, `predict_0` y el supervisado.
- Ablación en reserva (con la base y ventana de v1): v1, v1 corregida, + cada señal, + las tres.
- Diagnóstico en desarrollo: AUC cambio / no cambio por señal y correlación de Spearman con la
  diferencia de longitud y con los 3-gramas de caracteres.

## Resultados (2026-11-28, tras la única evaluación en reserva)

Esta sección se añadió después de ejecutar; lo anterior no se modificó.

- **Contraste principal (`hard`): sin mejora.** v2 menos v1 = −0.000 [−0.002, +0.001].
- En `easy` y `medium` ajuste eligió no añadir ninguna señal: v2 coincide con v1.
- Ablación: ninguna señal nueva mejora de forma que el IC 95 % quede por encima de 0.
- La corrección de ventanas sin datos no cambió ningún resultado reportado: casi nunca ocurre
  (como máximo 0.004 % de las fronteras con ventana 1 en el diagnóstico).
- v1 se confirmó en documentos no usados: easy 0.813, medium 0.552, hard 0.586
  (en validación: 0.814, 0.549, 0.585).

Detalle en `outputs/propuesta_v2/`. La reserva ya está usada.

**Referencia de azar (analítica):** marcar cambios al azar con la misma frecuencia real p da F1(cambio) = p y F1(sin cambio) = 1 − p, es decir, F1 macro = 0.5 para cualquier p. El piso útil de comparación es 0.50, no el de «nunca marcar».
