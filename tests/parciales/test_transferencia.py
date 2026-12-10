import pytest

import registrar_transferencia as reg
import transferencia as t
import verificar_transferencia as v

PASADA = {
    "numero": 1,
    "minutos": 20,
    "preguntas_al_autor": 1,
    "llego_a_respuesta": True,
}
DOCUMENTACION = {
    "id": "T-01",
    "pasada": 1,
    "momento": "usar la API",
    "que_paso": "No supo qué fuentes existen.",
    "pregunto": True,
    "causa": "documentacion",
    "arreglo": "Tabla de fragmentos en docs/api.md.",
    "verificacion": ("docs/api.md", "Fragmentos que existen"),
    "estado": "resuelta",
}
PRODUCTO = {
    "id": "T-02",
    "pasada": 1,
    "momento": "analizar una HU",
    "que_paso": "Escribió los criterios con 1. y no recibió ninguno.",
    "pregunto": False,
    "causa": "producto",
    "arreglo": "Ya estaba declarada.",
    "ref": "LIM-01",
    "estado": "declarada",
}


@pytest.fixture
def con_datos(monkeypatch):
    monkeypatch.setattr(t, "PASADAS", [PASADA])
    monkeypatch.setattr(t, "OBSERVACIONES", [DOCUMENTACION, PRODUCTO])


def test_la_meta_exige_tiempo_y_cero_preguntas():
    buena = {"llego_a_respuesta": True, "minutos": 30, "preguntas_al_autor": 0}
    assert reg.cumple(buena)
    assert not reg.cumple({**buena, "minutos": 31})
    assert not reg.cumple({**buena, "preguntas_al_autor": 1})
    assert not reg.cumple({**buena, "llego_a_respuesta": False})


def test_sin_pasadas_la_meta_no_pasa_en_vacio(monkeypatch):
    monkeypatch.setattr(t, "PASADAS", [])
    ok, evidencia = v.meta_cumplida()
    assert not ok
    assert "no hay pasadas" in evidencia


def test_las_preguntas_de_cada_pasada_coinciden(con_datos):
    ok, _ = v.preguntas_coherentes()
    assert ok


def test_una_pregunta_de_mas_se_detecta(con_datos, monkeypatch):
    monkeypatch.setattr(t, "PASADAS", [dict(PASADA, preguntas_al_autor=5)])
    ok, evidencia = v.preguntas_coherentes()
    assert not ok
    assert "pasada 1" in evidencia


def test_un_arreglo_que_no_esta_en_el_documento_falla(con_datos, monkeypatch):
    falso = dict(DOCUMENTACION, verificacion=("docs/api.md", "frase que no existe"))
    monkeypatch.setattr(t, "OBSERVACIONES", [falso])
    ok, evidencia = v.arreglos_aplicados()
    assert not ok
    assert "T-01" in evidencia


def test_un_producto_sin_limitacion_no_pasa(monkeypatch):
    monkeypatch.setattr(t, "OBSERVACIONES", [dict(PRODUCTO, ref="pendiente")])
    ok, evidencia = v.productos_declarados()
    assert not ok
    assert "T-02" in evidencia


def test_la_huella_cambia_si_cambia_una_observacion(con_datos, monkeypatch):
    antes = reg.huella()
    monkeypatch.setattr(t, "OBSERVACIONES", [dict(DOCUMENTACION, que_paso="otra cosa")])
    assert reg.huella() != antes
