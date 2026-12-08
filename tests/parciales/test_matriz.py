

from types import SimpleNamespace

from ejecutar_matriz import huella, motivos_de_falla


def respuesta(estado, texto, datos=None):
    def json():
        if datos is None:
            raise ValueError("no es JSON")
        return datos

    return SimpleNamespace(status_code=estado, text=texto, json=json)


def test_cumple_cuando_estado_y_contenido_coinciden():
    esperado = {"estado": 200, "contiene": ["CA-1"]}
    assert motivos_de_falla(esperado, respuesta(200, "CA-1")) == []


def test_avisa_del_estado_distinto():
    esperado = {"estado": 422, "contiene": ["hu"]}
    assert motivos_de_falla(esperado, respuesta(200, "hu")) == [
        "estado 200, se esperaba 422"
    ]


def test_avisa_de_lo_que_falta_y_de_lo_que_sobra():
    esperado = {"estado": 200, "contiene": ["a"], "no_contiene": ["b"]}
    motivos = motivos_de_falla(esperado, respuesta(200, "b"))
    assert motivos == ["falta 'a'", "no debía aparecer 'b'"]


def test_compara_las_fuentes_que_citan_los_casos():
    esperado = {"estado": 200, "fuentes": []}
    datos = {"casos": [{"fuentes": ["glosario.md#0"]}]}
    assert motivos_de_falla(esperado, respuesta(200, "", datos)) == [
        "fuentes ['glosario.md#0'], se esperaba []"
    ]


def test_contrato_los_motivos_son_una_lista_de_textos():
    esperado = {"estado": 200, "contiene": ["x"], "fuentes": ["a.md#0"]}
    sin_casos = {"casos": []}
    for r in (respuesta(500, ""), respuesta(200, "x", sin_casos)):
        motivos = motivos_de_falla(esperado, r)
        assert isinstance(motivos, list)
        assert all(isinstance(m, str) for m in motivos)


def test_la_huella_cambia_si_cambia_un_escenario():
    uno = [{"id": "MP-01", "esperado": {"estado": 200}}]
    otro = [{"id": "MP-01", "esperado": {"estado": 201}}]
    assert huella(uno) == huella(list(uno))
    assert huella(uno) != huella(otro)
