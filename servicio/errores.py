"""Un único formato para todos los errores de la API: `{codigo, mensaje, campos}`."""

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from servicio import logica
from servicio.contratos import ContratoIncumplido
from servicio.esquemas import CampoInvalido, ErrorRespuesta
from servicio.respaldo import ModeloNoDisponible
from servicio.seguridad import EntradaRechazada

CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido"}


def error(estado, codigo, mensaje, campos=None, headers=None):
    """Molde común de las respuestas de error."""
    contenido = ErrorRespuesta(codigo=codigo, mensaje=mensaje, campos=campos)
    return JSONResponse(
        status_code=estado,
        content=contenido.model_dump(exclude_none=True),
        headers=headers,
    )


async def entrada_invalida(request, exc):
    """422: nombra el campo y la regla, sin copiar el valor recibido."""
    campos = []
    for detalle in exc.errors():
        # Sin la zona (`body`) ni las posiciones numéricas de un JSON mal formado.
        partes = [parte for parte in detalle["loc"][1:] if isinstance(parte, str)]
        campos.append(
            CampoInvalido(campo=".".join(partes) or "cuerpo", problema=detalle["msg"])
        )
    return error(
        422,
        "entrada_invalida",
        "La petición no cumple el formato esperado.",
        campos=campos,
    )


async def error_http(request, exc):
    """404, 405 y cualquier `HTTPException`; conserva cabeceras como `Allow`."""
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return error(exc.status_code, codigo, str(exc.detail), headers=exc.headers)


async def modelo_no_disponible(request, exc):
    """503: se pidió un modelo que no puede atender; no se inventa respuesta."""
    return error(503, "modelo_no_disponible", f"El modelo no está disponible: {exc}.")


async def hu_rechazada(request, exc):
    """422: la HU trae órdenes para el servicio. No dice qué regla saltó."""
    return error(
        422,
        "hu_rechazada",
        "La HU contiene instrucciones dirigidas al servicio y no se analiza.",
    )


async def error_interno(request, exc):
    """500: el cliente recibe un mensaje genérico; el log, el tipo de excepción.

    Un contrato incumplido deja además su mensaje, que no incluye valores.
    """
    detalle = str(exc) if isinstance(exc, ContratoIncumplido) else None
    logica.registrar_error_interno(
        request.method, request.url.path, type(exc).__name__, detalle
    )
    return error(500, "error_interno", "Ocurrió un error inesperado.")


def registrar(app):
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(HTTPException, error_http)
    app.add_exception_handler(ModeloNoDisponible, modelo_no_disponible)
    app.add_exception_handler(EntradaRechazada, hu_rechazada)
    app.add_exception_handler(Exception, error_interno)
