from servicio.cadena import SIN_INFORMACION, construir_prompt, ejecutar, recuperar

HU = (
    "Como usuario quiero cancelar. Criterios: "
    "1) Si cancelo con menos de 24 horas de antelación recibo penalización."
)


class ModeloEspia:
    """Guarda el prompt que recibe y devuelve una respuesta vacía."""

    def __init__(self):
        self.prompts = []

    def generar(self, prompt):
        self.prompts.append(prompt)
        return SIN_INFORMACION


def test_recuperar_y_construir_prompt_se_entienden():
    criterios = [{"id": "CA-1", "texto": "cancelación con antelación"}]
    contextos = {"CA-1": recuperar(criterios[0]["texto"])}
    prompt = construir_prompt(criterios, contextos)
    assert "[cancelacion-penalizaciones.md#0]" in prompt


def test_el_modelo_recibe_el_contexto_recuperado():
    espia = ModeloEspia()
    ejecutar(HU, modelo=espia)
    assert "suma 1 punto de penalización" in espia.prompts[0]


def test_cadena_completa_con_el_modelo_simulado():
    (caso,) = ejecutar(HU)["casos"]
    assert "cancelacion-penalizaciones.md#0" in caso["fuentes"]
    assert "1 punto" in caso["resultado_esperado"]


def test_sin_criterios_no_se_llama_al_modelo():
    espia = ModeloEspia()
    assert ejecutar("Como usuario quiero cancelar.", modelo=espia)["casos"] == []
    assert espia.prompts == []


def test_un_criterio_con_dos_temas_recibe_las_dos_reglas():
    hu = (
        "Criterios: 1) El check-in se permite desde 10 minutos antes del inicio y "
        "con 5 puntos acumulados el usuario queda suspendido 7 días."
    )
    (caso,) = ejecutar(hu)["casos"]
    assert "10 minutos antes" in caso["resultado_esperado"]
    assert "suspendido durante 7 días" in caso["resultado_esperado"]
