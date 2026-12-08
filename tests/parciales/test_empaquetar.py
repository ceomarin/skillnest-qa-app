import json

from servicio.cadena import empaquetar

CRITERIOS = [{"id": "CA-1", "texto": "Uno."}]
CONTEXTOS = {"CA-1": [{"fuente": "a.md#0", "texto": "Regla."}]}


def respuesta(fuentes, criterio_id="CA-1"):
    caso = {
        "criterio_id": criterio_id,
        "tipo": "valido",
        "titulo": "Título",
        "pasos": ["Uno.", "Dos."],
        "resultado_esperado": "Algo observable.",
        "fuentes": fuentes,
    }
    return json.dumps({"hallazgos": [], "casos": [caso]})


def casos(fuentes, criterio_id="CA-1"):
    return empaquetar(respuesta(fuentes, criterio_id), CRITERIOS, CONTEXTOS)["casos"]


def test_asigna_el_id_y_deja_el_caso_en_borrador():
    (caso,) = casos(["a.md#0"])
    assert (caso["id"], caso["estado"]) == ("TC-1", "borrador")


def test_no_repite_fuentes():
    assert casos(["a.md#0", "a.md#0"])[0]["fuentes"] == ["a.md#0"]


def test_quita_una_fuente_que_no_se_recupero():
    assert casos(["a.md#0", "inventada.md#9"])[0]["fuentes"] == ["a.md#0"]


def test_descarta_un_caso_sin_respaldo_o_de_otro_criterio():
    assert casos(["inventada.md#9"]) == []
    assert casos(["a.md#0"], criterio_id="CA-9") == []


def test_contrato_devuelve_criterios_hallazgos_y_casos():
    for fuentes in (["a.md#0"], []):
        resultado = empaquetar(respuesta(fuentes), CRITERIOS, CONTEXTOS)
        assert set(resultado) == {"criterios", "hallazgos", "casos"}
        assert all(isinstance(v, list) for v in resultado.values())
