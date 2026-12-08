from servicio.cadena import extraer_criterios

HU = "Como usuario quiero cancelar. Criterios: 1) Antes del inicio. 2) Es rápida."


def test_separa_los_criterios_numerados():
    assert extraer_criterios(HU) == [
        {"id": "CA-1", "texto": "Antes del inicio."},
        {"id": "CA-2", "texto": "Es rápida."},
    ]


def test_sin_el_marcador_no_hay_criterios():
    assert extraer_criterios("Como usuario quiero 1) cancelar.") == []


def test_acepta_el_marcador_largo():
    hu = "Criterios de aceptación: 1) Antes del inicio."
    assert [c["id"] for c in extraer_criterios(hu)] == ["CA-1"]


def test_la_tilde_como_signo_suelto_se_trata_como_tilde():
    suelta = "Criterios de aceptación: 1) Antes del inicio."
    unida = "Criterios de aceptación: 1) Antes del inicio."
    assert extraer_criterios(suelta) == extraer_criterios(unida) != []


def test_contrato_cada_criterio_tiene_id_y_texto():
    for hu in (HU, "Sin criterios", "Criterios: 1) Uno."):
        for criterio in extraer_criterios(hu):
            assert set(criterio) == {"id", "texto"}
            assert all(isinstance(v, str) for v in criterio.values())
