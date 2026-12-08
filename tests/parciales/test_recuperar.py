from servicio.cadena import MAX_FRAGMENTOS, recuperar

PENALIZACION = "Si cancelo con menos de 24 horas de antelación recibo penalización."


def test_la_penalizacion_trae_el_fragmento_de_cancelaciones():
    fuentes = [f["fuente"] for f in recuperar(PENALIZACION)]
    assert fuentes[0] == "cancelacion-penalizaciones.md#0"


def test_un_tema_ajeno_al_corpus_no_trae_nada():
    assert recuperar("Exportar el calendario a una impresora fiscal.") == []


def test_no_distingue_mayusculas_ni_tildes():
    assert recuperar("CANCELACION CON ANTELACION") == recuperar(
        "cancelación con antelación"
    )


def test_trae_como_maximo_el_limite_de_fragmentos():
    assert len(recuperar(PENALIZACION)) <= MAX_FRAGMENTOS


def test_contrato_cada_fragmento_tiene_fuente_y_texto():
    for texto in (PENALIZACION, "contraseña y correo", "tema ajeno"):
        fragmentos = recuperar(texto)
        assert isinstance(fragmentos, list)
        for fragmento in fragmentos:
            assert set(fragmento) == {"fuente", "texto"}
            assert all(isinstance(v, str) for v in fragmento.values())


def test_los_sinonimos_de_cancelar_traen_la_penalizacion():
    texto = "Si anulo con poca anticipación, el centro me penaliza."
    assert "cancelacion-penalizaciones.md#0" in [f["fuente"] for f in recuperar(texto)]


def test_las_palabras_genericas_no_bastan_para_citar_una_regla():
    assert recuperar("Quiero recibir un aviso por WhatsApp el día antes.") == []


def test_el_singular_y_el_plural_coinciden():
    texto = "Si doy de baja mi turno a última hora, me suman puntos."
    assert "cancelacion-penalizaciones.md#0" in [f["fuente"] for f in recuperar(texto)]
