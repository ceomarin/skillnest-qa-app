"""Capa HTTP del servicio: cada endpoint llama a una sola función de `logica.py`."""

from typing import Annotated

from fastapi import FastAPI, HTTPException, Path

from servicio import logica
from servicio.errores import registrar
from servicio.esquemas import (
    LARGO_MAXIMO_DOCUMENTO,
    PATRON_DOCUMENTO,
    AnalisisHU,
    ErrorRespuesta,
    Fuente,
    Salud,
    SolicitudHU,
)

app = FastAPI(
    title="Copiloto de QA",
    version="0.3.0",
    description=(
        "Recibe una historia de usuario (HU) y devuelve sus criterios de "
        "aceptación numerados. También permite leer las fuentes de la documentación."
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


@app.get(
    "/fuentes/{documento}/{n}",
    response_model=Fuente,
    tags=["fuentes"],
    summary="Consultar una fuente",
    responses={
        404: {"model": ErrorRespuesta, "description": "La fuente no existe."},
        422: {"model": ErrorRespuesta, "description": "Entrada inválida."},
    },
)
def consultar_fuente(
    documento: Annotated[
        str,
        Path(
            pattern=PATRON_DOCUMENTO,
            max_length=LARGO_MAXIMO_DOCUMENTO,
            description="Documento de la fuente: minúsculas y guiones, con `.md`.",
            examples=["cancelacion-penalizaciones.md"],
        ),
    ],
    n: Annotated[
        int, Path(ge=0, description="Número del fragmento, desde 0.", examples=[0])
    ],
):
    """Devuelve el fragmento de la documentación con id `<documento>#<n>`.

    El id va en dos partes porque `#` no forma parte de la ruta de una URL.
    """
    fuente = logica.buscar_fuente(documento, n)
    if fuente is None:
        raise HTTPException(404, "No existe la fuente solicitada.")
    return fuente
