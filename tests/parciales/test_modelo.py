import json

from servicio.cadena import SIN_INFORMACION, ModeloSimulado
from servicio.contratos import RespuestaModelo, exigir_json

PROMPT = (
    "Instrucción.\n"
    '<criterio id="CA-1">\n'
    "Texto: Cancelar con 2 horas suma 1 punto.\n"
    "Contexto:\n- [a.md#0] Suma 1 punto.\n"
    "</criterio>"
)
VAGO = (
    "Instrucción.\n"
    '<criterio id="CA-1">\n'
    "Texto: La cancelación debe ser rápida.\n"
    "Contexto:\n</criterio>"
)


def generar(prompt):
    return json.loads(ModeloSimulado().generar(prompt))


def test_propone_un_caso_con_lo_que_dice_el_contexto():
    (caso,) = generar(PROMPT)["casos"]
    assert caso["criterio_id"] == "CA-1"
    assert caso["fuentes"] == ["a.md#0"]
    assert "Suma 1 punto." in caso["resultado_esperado"]


def test_senala_un_termino_que_no_se_puede_medir():
    (hallazgo,) = generar(VAGO)["hallazgos"]
    assert hallazgo["criterio_id"] == "CA-1"
    assert "rápida" in hallazgo["descripcion"]


def test_sin_contexto_no_propone_casos():
    assert generar(VAGO)["casos"] == []


def test_contrato_devuelve_un_texto_con_hallazgos_y_casos():
    for prompt in (PROMPT, VAGO, ""):
        respuesta = ModeloSimulado().generar(prompt)
        assert isinstance(respuesta, str)
        exigir_json(RespuestaModelo, respuesta, "generar")
    assert ModeloSimulado().generar("") == SIN_INFORMACION


def test_atiende_cada_criterio_por_separado():
    prompt = PROMPT + "\n" + VAGO.replace("CA-1", "CA-2").removeprefix("Instrucción.\n")
    respuesta = generar(prompt)
    assert [c["criterio_id"] for c in respuesta["casos"]] == ["CA-1"]
    assert [h["criterio_id"] for h in respuesta["hallazgos"]] == ["CA-2"]


def test_con_la_instruccion_de_todo_el_contexto_cita_cada_fragmento():
    prompt = (
        "Usa todo el contexto.\n"
        '<criterio id="CA-1">\nTexto: Algo.\n'
        "Contexto:\n- [a.md#0] Uno.\n- [b.md#0] Dos.\n"
        "</criterio>"
    )
    (caso,) = generar(prompt)["casos"]
    assert caso["fuentes"] == ["a.md#0", "b.md#0"]
    assert "Uno. Dos." in caso["resultado_esperado"]
