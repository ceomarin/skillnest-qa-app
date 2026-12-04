"""Un único formato para todos los errores de la API: `{codigo, mensaje, campos}`."""

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from servicio import logica
from servicio.esquemas import CampoInvalido, ErrorRespuesta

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


async def error_interno(request, exc):
    """500: el cliente recibe un mensaje genérico; el log, el tipo de excepción."""
    logica.registrar_error_interno(request.method, request.url.path, type(exc).__name__)
    return error(500, "error_interno", "Ocurrió un error inesperado.")


def registrar(app):
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(HTTPException, error_http)
    app.add_exception_handler(Exception, error_interno)
