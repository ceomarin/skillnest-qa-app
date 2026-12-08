from servicio.cadena import construir_prompt

CRITERIOS = [{"id": "CA-1", "texto": "La cancelación suma puntos."}]
CONTEXTOS = {
    "CA-1": [
        {"fuente": "a.md#0", "texto": "Primera regla."},
        {"fuente": "b.md#0", "texto": "Segunda\nregla."},
    ]
}


def test_el_prompt_incluye_el_criterio_y_su_contexto():
    prompt = construir_prompt(CRITERIOS, CONTEXTOS)
    assert "La cancelación suma puntos." in prompt
    assert "Primera regla." in prompt


def test_cada_fragmento_va_en_su_linea_con_su_fuente():
    lineas = construir_prompt(CRITERIOS, CONTEXTOS).splitlines()
    assert "- [a.md#0] Primera regla." in lineas
    assert "- [b.md#0] Segunda regla." in lineas


def test_un_criterio_sin_contexto_queda_sin_lineas():
    prompt = construir_prompt(CRITERIOS, {"CA-1": []})
    assert "Contexto:\n</criterio>" in prompt


def test_contrato_el_prompt_es_un_texto():
    assert isinstance(construir_prompt(CRITERIOS, CONTEXTOS), str)
    assert isinstance(construir_prompt([], {}), str)
