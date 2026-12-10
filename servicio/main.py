from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Response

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
    version="0.5.0",
    description=(
        "Recibe una historia de usuario (HU) y devuelve sus criterios, los "
        "hallazgos y casos de prueba en borrador con las fuentes que los "
        "respaldan. También permite leer esas fuentes."
    ),
)
registrar(app)


@app.get(
    "/salud",
    response_model=Salud,
    response_model_exclude_none=True,
    tags=["sistema"],
    summary="Comprobar el servicio",
    description=(
        "Indica que el servicio está en marcha y qué modelo atiende.\n\n"
        "Responde 503 si no hay modelo: así Docker marca el contenedor como no sano."
    ),
    responses={503: {"model": Salud, "description": "No hay modelo que atienda."}},
)
def consultar_salud(response: Response):
    salud = logica.salud()
    response.status_code = 503 if salud.estado == "error" else 200
    return salud


@app.post(
    "/hus",
    response_model=AnalisisHU,
    tags=["hus"],
    summary="Analizar una historia de usuario",
    description=(
        "Devuelve los criterios (CA-n), los hallazgos y los casos (TC-n).\n\n"
        "Reconoce los criterios escritos como `1) ...` después de `Criterios:`. Una\n"
        "HU sin criterios devuelve listas vacías."
    ),
    responses={
        422: {"model": ErrorRespuesta, "description": "Entrada inválida."},
        503: {"model": ErrorRespuesta, "description": "Modelo no disponible."},
    },
)
def analizar_hu(solicitud: SolicitudHU):
    return logica.analizar_hu(solicitud.hu)


@app.get(
    "/fuentes/{documento}/{n}",
    response_model=Fuente,
    tags=["fuentes"],
    summary="Consultar una fuente",
    description=(
        "Devuelve el fragmento de la documentación con id `<documento>#<n>`.\n\n"
        "El id va en dos partes porque `#` no forma parte de la ruta de una URL."
    ),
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
    fuente = logica.buscar_fuente(documento, n)
    if fuente is None:
        raise HTTPException(404, "No existe la fuente solicitada.")
    return fuente
