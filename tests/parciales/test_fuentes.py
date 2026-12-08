from servicio.logica import buscar_fuente


def test_devuelve_el_fragmento_citado():
    fuente = buscar_fuente("cancelacion-penalizaciones.md", 0)
    assert fuente is not None
    assert "24 horas" in fuente.texto


def test_un_fragmento_inexistente_devuelve_none():
    assert buscar_fuente("cancelacion-penalizaciones.md", 99) is None


def test_no_usa_la_entrada_como_ruta():
    assert buscar_fuente("../../README.md", 0) is None


def test_contrato_la_fuente_tiene_el_id_pedido_y_un_texto():
    for n in (0, 99):
        fuente = buscar_fuente("glosario.md", n)
        if fuente is not None:
            assert fuente.id == f"glosario.md#{n}"
            assert isinstance(fuente.texto, str)
