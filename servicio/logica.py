"""Funcionalidad del servicio: analiza una historia de usuario. Sin HTTP."""

import uuid

from servicio import cadena, config, respaldo
from servicio.esquemas import AnalisisHU, Fuente, Salud

# isort: split
# `cadena` ya agregó `src/` a la ruta de importación: este import va después.
from logging_rag import _datos, logger, trace_id_var


def analizar_hu(hu: str) -> AnalisisHU:
    """Ejecuta la cadena sobre la HU con el modelo que atiende ahora."""
    modelo = respaldo.elegir_modelo()
    token = trace_id_var.set("trace-" + uuid.uuid4().hex[:8])
    try:
        analisis = AnalisisHU.model_validate(cadena.ejecutar(hu, modelo))
        # Se registran solo tamaños y conteos: nunca el texto de la HU.
        logger.info(
            "hu analizada",
            extra=_datos(
                evento="hu_analizada",
                modelo=modelo.nombre,
                hu_len=len(hu),
                n_criterios=len(analisis.criterios),
                n_hallazgos=len(analisis.hallazgos),
                n_casos=len(analisis.casos),
            ),
        )
        return analisis
    finally:
        trace_id_var.reset(token)


def buscar_fuente(documento: str, n: int) -> Fuente | None:
    """Devuelve el fragmento citado, o `None` si no existe.

    Busca en memoria: la entrada nunca se usa como ruta de un archivo.
    """
    id_ = f"{documento}#{n}"
    texto = cadena.fragmentos_del_corpus().get(id_)
    return None if texto is None else Fuente(id=id_, texto=texto)


def registrar_error_interno(
    metodo: str, ruta: str, tipo: str, detalle: str | None = None
) -> None:
    """Registra una falla imprevista sin el mensaje de la excepción.

    `detalle` solo se usa con mensajes que no llevan datos del usuario.
    """
    campos = {"evento": "error_interno", "metodo": metodo, "ruta": ruta, "tipo": tipo}
    if detalle:
        campos["detalle"] = detalle
    logger.error("error interno", extra=_datos(**campos))


def salud() -> Salud:
    """Estado del servicio, quién atiende, entorno y si hay clave (nunca cuál)."""
    try:
        activo, motivo = respaldo.elegir_modelo().nombre, None
    except respaldo.ModeloNoDisponible as error:
        activo, motivo = "ninguno", str(error)
    return Salud(
        estado="error" if motivo else "ok",
        modelo=config.modelo_pedido(),
        modelo_activo=activo,
        entorno=config.entorno(),
        clave="configurada" if config.modelo_configurado() else "sin clave",
        motivo=motivo,
    )
