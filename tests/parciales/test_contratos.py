import pytest

from servicio import cadena
from servicio.contratos import ContratoIncumplido, Fragmento, exigir

HU = "Criterios: 1) Cancelación con antelación y penalización."


class ModeloQueDevuelveUnObjeto:
    def generar(self, prompt):
        return {"casos": []}


def test_un_fragmento_correcto_cumple_el_contrato():
    exigir(list[Fragmento], [{"fuente": "a.md#0", "texto": "Hola."}], "recuperar")


def test_un_campo_con_otro_nombre_nombra_al_componente():
    fragmentos = [{"fuente": "a.md#0", "contenido": "Hola."}]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], fragmentos, "recuperar")
    mensaje = str(error.value)
    assert mensaje.startswith("recuperar no cumple su contrato")
    assert "0.texto: Field required" in mensaje
    assert "0.contenido: Extra inputs are not permitted" in mensaje


def test_el_mensaje_no_incluye_el_contenido_recibido():
    fragmentos = [{"fuente": "a.md#0", "contenido": "DATO-PRIVADO"}]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], fragmentos, "recuperar")
    assert "DATO-PRIVADO" not in str(error.value)


def test_la_cadena_rechaza_un_recuperador_con_otro_contrato(monkeypatch):
    monkeypatch.setattr(cadena, "recuperar", lambda texto: [{"contenido": "x"}])
    with pytest.raises(ContratoIncumplido, match="recuperar"):
        cadena.ejecutar(HU)


def test_la_cadena_rechaza_un_modelo_que_devuelve_un_objeto():
    with pytest.raises(ContratoIncumplido, match="generar"):
        cadena.ejecutar(HU, modelo=ModeloQueDevuelveUnObjeto())
