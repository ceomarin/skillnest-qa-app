import json

import httpx
import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage

from servicio import respaldo
from servicio.cadena import SIN_INFORMACION, ModeloSimulado
from servicio.esquemas import EJEMPLO_HU
from servicio.main import app
from servicio.respaldo import (
    ModeloNoDisponible,
    ModeloReal,
    ModeloRespaldo,
    elegir_modelo,
)

PROMPT = (
    "Instrucción.\n"
    '<criterio id="CA-1">\nTexto: Cancelar suma puntos.\n'
    "Contexto:\n- [a.md#0] Suma 1 punto.\n"
    "</criterio>"
)
VACIO = (
    "Instrucción.\n"
    '<criterio id="CA-1">\nTexto: Exportar la agenda.\n'
    "Contexto:\n</criterio>"
)

cliente = TestClient(app, raise_server_exceptions=False)


def pedir_real_sin_clave(monkeypatch):
    """Pide el modelo real y quita la clave, aunque se esté probando la API."""
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


# --- Elección del modelo ---


def test_por_omision_atiende_el_modelo_simulado():
    assert elegir_modelo().nombre == "simulado"


def test_modelo_real_sin_clave_y_sin_permiso_falla_a_la_vista(monkeypatch):
    pedir_real_sin_clave(monkeypatch)
    with pytest.raises(ModeloNoDisponible, match="GEMINI_API_KEY"):
        elegir_modelo()


def test_el_respaldo_solo_entra_si_alguien_lo_permite(monkeypatch):
    pedir_real_sin_clave(monkeypatch)
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert elegir_modelo().nombre == "respaldo"


def test_permitir_el_respaldo_no_afecta_si_no_se_pide_el_real(monkeypatch):
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert elegir_modelo().nombre == "simulado"


def test_con_clave_pero_sin_cliente_integrado_sigue_sin_estar_listo(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    monkeypatch.setattr(respaldo, "CLIENTE_INTEGRADO", False)
    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo()
    assert "cliente" in str(error.value)
    assert "clave-de-prueba" not in str(error.value)


def test_con_cliente_integrado_y_clave_atiende_el_real(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    assert elegir_modelo().nombre == "real"


def test_un_modelo_mal_escrito_no_cae_en_el_simulado(monkeypatch):
    monkeypatch.setenv("MODELO", "reall")
    with pytest.raises(ModeloNoDisponible):
        elegir_modelo()


# --- Contrato: las mismas pruebas para cada implementación ---


def implementaciones():
    return [
        pytest.param(ModeloSimulado, id="simulado"),
        pytest.param(ModeloRespaldo, id="respaldo"),
        pytest.param(ModeloReal, id="real"),
    ]


@pytest.fixture
def modelo(request):
    clase = request.param
    if clase is ModeloReal:
        motivo = ModeloReal.motivo_no_disponible()
        if motivo:
            pytest.skip(f"modelo real no disponible: {motivo}")
    return clase()


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_devuelve_un_texto(modelo):
    assert isinstance(modelo.generar(PROMPT), str)


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_sin_contexto_no_inventa_casos(modelo):
    assert json.loads(modelo.generar(VACIO))["casos"] == []


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_tiene_un_nombre_que_se_puede_mostrar(modelo):
    assert modelo.nombre in {"simulado", "respaldo", "real"}


# --- Cliente real, con un doble y sin red ---


class ClienteDoble:
    """Hace de cliente de Gemini: responde un texto fijo o lanza un error."""

    def __init__(self, respuesta):
        self.respuesta = respuesta

    def invoke(self, mensajes):
        self.mensajes = mensajes
        if isinstance(self.respuesta, Exception):
            raise self.respuesta
        return AIMessage(content=self.respuesta)


def test_el_real_envia_la_instruccion_y_el_prompt_y_devuelve_el_texto():
    doble = ClienteDoble(SIN_INFORMACION)
    assert ModeloReal(doble).generar(PROMPT) == SIN_INFORMACION
    assert [rol for rol, _ in doble.mensajes] == ["system", "human"]
    assert doble.mensajes[1][1] == PROMPT


@pytest.mark.parametrize(
    "error",
    [httpx.ReadTimeout("detalle interno"), httpx.ConnectError("detalle interno")],
    ids=["timeout", "sin_red"],
)
def test_un_error_del_proveedor_se_convierte_en_modelo_no_disponible(error):
    with pytest.raises(ModeloNoDisponible) as capturado:
        ModeloReal(ClienteDoble(error)).generar(PROMPT)
    assert "detalle interno" not in str(capturado.value)


# --- La salud y el error 503 ---


def test_salud_dice_que_modelo_atiende():
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.json()["modelo_activo"] == "simulado"


def test_salud_marca_el_respaldo_cuando_atiende(monkeypatch):
    pedir_real_sin_clave(monkeypatch)
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    datos = cliente.get("/salud").json()
    assert (datos["estado"], datos["modelo_activo"]) == ("ok", "respaldo")


def test_salud_falla_con_503_si_no_hay_modelo_ni_permiso(monkeypatch):
    pedir_real_sin_clave(monkeypatch)
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 503
    datos = respuesta.json()
    assert (datos["estado"], datos["modelo_activo"]) == ("error", "ninguno")
    assert datos["motivo"] == "falta GEMINI_API_KEY"


def test_analizar_sin_modelo_ni_permiso_responde_503_claro(monkeypatch):
    pedir_real_sin_clave(monkeypatch)
    respuesta = cliente.post("/hus", json={"hu": EJEMPLO_HU})
    assert respuesta.status_code == 503
    assert respuesta.json()["codigo"] == "modelo_no_disponible"
