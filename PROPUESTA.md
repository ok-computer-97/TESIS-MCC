# Propuesta: fronteras de estilo por ventanas, multi-vista y calibradas por documento

Declarada el 2026-11-28, **antes** de ejecutar estas variantes. La carpeta no está bajo git; para
que la fecha sea verificable conviene versionarla.

**Antecedente que debe declararse:** el diseño se planteó conociendo los resultados de validación
de la primera corrida (por ejemplo, que `char_3gramas` era la mejor señal no supervisada). La
selección de variantes usa solo `ajuste`, pero la validación ya no es totalmente ciega.

## Problema que ataca
Una oración aislada trae muy poca señal de estilo. Y el flujo "anomalía frente al perfil del
documento" supone un autor dominante, algo que PAN26 (2 a 4 autores alternados) no cumple.

## Definición
Para la frontera entre las oraciones i e i+1:

1. **Ventanas:** perfil agregado de las w oraciones a la izquierda y de las w a la derecha.
2. **Vistas:** 3-gramas de caracteres, 1-2 gramas POS, palabras funcionales, signos de puntuación,
   longitud y Levenshtein POS entre ventanas.
3. **Normalización:** distancia cruda, o percentil de la frontera dentro de su documento.
4. **Fusión:** promedio de las vistas (y de las escalas, en la variante multiescala).
5. **Picos (opcional):** solo puede marcarse un máximo local.
6. **Decisión:** umbral global, o μ + kσ dentro del documento.

Es **no supervisado por documento**: no entrena un modelo. Solo el umbral (o k) y la elección de
variante usan etiquetas de ajuste.

Variante alternativa (**fragmentos**): agrupamiento de oraciones en 2 a 4 autores (k por silueta);
hay frontera donde cambia el grupo.

## Rejilla completa
| Factor | Valores |
|---|---|
| Vistas | `car`; `car+pos`; `car+pos+func+punt`; `todas` |
| Ventanas | 1; 2; 3; multiescala {1,2,3} |
| Normalización | cruda; percentil |
| Picos | no; sí |
| Regla | global; documento |
| Agrupamiento | suavizado w ∈ {1,2,3} |

## Reglas
- Todo (umbral, regla y variante ganadora) se elige por **F1 macro en ajuste**, por nivel.
- Validación se usa para reportar; se publican **todas** las variantes, incluidas las perdedoras.
- Comparadores: `char_3gramas`, `longitud` y `predict_0`, con diferencia pareada por bootstrap de
  documentos e IC 95 %.
- El análisis se centra en `hard`; `easy` puede resolverse por el tema.
- Hay mejora solo si el IC 95 % de la diferencia frente a `char_3gramas` queda por encima de 0.

## Antecedentes (leer antes de citar)
Las ventanas deslizantes, el agrupamiento de oraciones y la combinación de rasgos ya existen en la
literatura de PAN (por ejemplo, Khan 2017, *Style Breach Detection: An Unsupervised Detection
Model*; sistemas de agrupamiento de PAN 2022). No se afirma que algún componente sea nuevo. Lo que
se evalúa es su **combinación**; una búsqueda breve no encontró esta combinación exacta, lo cual no
demuestra que no exista.
