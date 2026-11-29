from pan_estilo.es_limpieza import es_encabezado, limpiar_parrafo

PROSA = (
    "El presente trabajo analiza la gestión del agua en la cuenca y describe los resultados " * 3
)


def test_citas_se_sustituyen_por_el_mismo_marcador():
    p = limpiar_parrafo(PROSA + "(García & Pérez, 2015, p. 3) según otros [4, 5] autores.")
    assert "García" not in p and "(CITA)" in p and "[CITA]" in p


def test_descarta_tablas_indices_y_fragmentos():
    assert limpiar_parrafo("Pocas palabras.") is None
    assert limpiar_parrafo("12 45 67 89 10 " * 20 + ".") is None
    assert limpiar_parrafo(PROSA) is None  # no termina en puntuación
    indice = "1.1 Ingeniería 1.2 Almidones 1.3 Materiales " + PROSA + "."
    assert limpiar_parrafo(indice) is None


def test_encabezados():
    assert es_encabezado("3.2 Gestión integrada de recursos hídricos")
    assert es_encabezado("MARCO TEÓRICO")
    assert not es_encabezado("Los resultados muestran una tendencia clara en la zona")
    assert not es_encabezado("El valor fue de 3.2 metros.")


def test_citas_entre_corchetes_con_anio_y_formulas():
    p = limpiar_parrafo(PROSA + "según se indica [Scheffer, 1996].")
    assert "Scheffer" not in p and "[CITA]" in p
    assert limpiar_parrafo(PROSA + "donde x = 1 y por tanto z = 2.") is None
