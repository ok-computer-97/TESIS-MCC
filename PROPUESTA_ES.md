# Propuesta reformulada para tesis en español

Reglas escritas **antes** de construir los documentos nuevos y de calcular puntuaciones.

## Qué es

Cada ventana de texto se compara con el resto de su documento (rasgos gramaticales, de caracteres,
palabras funcionales, puntuación, longitud de oración, estilometría y palabras poco repetidas) y un
clasificador (gradient boosting) entrenado con tesis en español estima si es ajena. La salida son
fragmentos sospechosos **para revisión humana**. Parte de `estilo_palabras (reentrenado)` de
`ES.md`; no usa redes neuronales profundas.

## Datos

- **Desarrollo:** las 877 tesis usadas en `ES.md` (adaptación y prueba juntas). La única cifra
  fuera de muestra de la versión anterior sigue siendo 0.423 (`20261129-095030-es-final`).
- Las tesis se reparten en **5 grupos disjuntos**, proporcionales por área. Cada tesis es
  anfitriona una vez y sus donantes son otras tesis **de su grupo**; los grupos son los pliegues de
  validación, así que ningún autor aparece en entrenamiento y validación a la vez.
- **Prueba nueva:** solo tesis descargadas después (autores no usados), limpiadas igual y
  depuradas de repetidos entre sí, sin cambiar los textos anteriores. 300 anfitrionas; el resto,
  donantes. Se evalúa una sola vez.
- Construcción de documentos como en `ES.md`: dos variantes, mitad sin inserciones.

## Desarrollo (CV de 5 grupos, `mismo_tema`)

Se entrena y se decide **solo con `mismo_tema`**. Un cambio se acepta si mejora plagdet al menos
0.005 y el IC 95 % de la diferencia pareada queda sobre 0.

| Paso | Configuración |
|---|---|
| P0 | ventanas de 400 palabras, rasgos de PAN-11, estilometría y palabras |
| P1 | tamaño base 200 y 1 000 frente a 400 (se informa la cobertura por longitud de caso) |
| P2 | añadir rasgos de las otras escalas (`multi`) |
| P3 | añadir clases de frecuencia de trigramas (`clases`) |

Umbral y posprocesado de cada grupo se eligen con los otros cuatro.

## Aporte de cada grupo de rasgos

Sobre el diseño elegido se mide **quitar un grupo** y **usar solo ese grupo**. Es informativo: no
cambia el modelo.

| Grupo | Rasgos |
|---|---|
| gramatical | `pos`, `pos3` |
| funcionales | `func`, `funcsec`, `mascara` (las dos últimas usan el etiquetador para elegir palabras) |
| caracteres | `car` |
| puntuacion | `punt` |
| oraciones | `long` |
| estilometria | `estilo` (y `clases` si se acepta) |
| palabras | `palabras` |

## Evaluación final

El diseño se entrena con todo el desarrollo (`mismo_tema`), con umbral y posprocesado elegidos en
su validación cruzada. En las dos variantes de la prueba nueva se comparan: la propuesta, la
propuesta sin el grupo gramatical, `estilo_palabras` reentrenado y congelado de `ES.md` (modelos y
umbrales de cada variante), `propuesta` por distancias, el método de la tesis (elecciones de
`ES.md`), `stamatatos_2009`, `oberreuter_replica`, `marcar_todo` y `marcar_al_azar`.

- **Criterio principal:** en `mismo_tema`, el IC 95 % de la diferencia de plagdet de la propuesta
  frente a `stamatatos_2009`, `marcar_todo` y el `estilo_palabras` reentrenado anterior queda sobre
  0 en los tres casos.
- **Aporte gramatical en prueba (secundario):** propuesta menos propuesta sin gramaticales.
- Se informan los mismos desgloses que en `ES.md`.
- La comparación con la versión anterior mezcla dos cambios: el diseño y tener más datos.

Los textos y modelos quedan en `data/` o fuera de git. Sigue pendiente la autorización para usar
trabajos de estudiantes (OBS-020).
