"""Capa HTTP del servicio: cada endpoint llama a una sola función de `logica.py`."""

from fastapi import FastAPI

from servicio import logica
from servicio.errores import registrar
from servicio.esquemas import AnalisisHU, ErrorRespuesta, Salud, SolicitudHU

app = FastAPI(
    title="Copiloto de QA",
    version="0.2.0",
    description=(
        "Recibe una historia de usuario (HU) y devuelve sus criterios de "
        "aceptación numerados."
    ),
)
registrar(app)


@app.get(
    "/salud",
    response_model=Salud,
    tags=["sistema"],
    summary="Comprobar el servicio",
)
def consultar_salud():
    """Indica que el servicio está en marcha y qué modelo atiende."""
    return logica.salud()


@app.post(
    "/hus",
    response_model=AnalisisHU,
    tags=["hus"],
    summary="Analizar una historia de usuario",
    responses={422: {"model": ErrorRespuesta, "description": "Entrada inválida."}},
)
def analizar_hu(solicitud: SolicitudHU):
    """Devuelve los criterios de la HU, numerados como CA-n.

    En modo simulado reconoce los criterios escritos como `1) ...` después de
    `Criterios:`. Una HU sin criterios devuelve una lista vacía.
    """
    return logica.analizar_hu(solicitud.hu)
