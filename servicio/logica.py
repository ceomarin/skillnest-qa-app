"""Funcionalidad del servicio: analiza una historia de usuario. Sin HTTP."""

import os
import re
import sys
import uuid
from functools import lru_cache
from pathlib import Path
from typing import Literal

from servicio import config
from servicio.esquemas import AnalisisHU, Criterio, Fuente, Salud

# Único punto donde el servicio accede a los módulos de `src/`.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from indexar_corpus import cargar_documentos, dividir_documentos, generar_ids
from logging_rag import _datos, logger, trace_id_var

MARCADOR_CRITERIOS = re.compile(
    r"criterios(?:\s+de\s+aceptaci[oó]n)?\s*:", re.IGNORECASE
)
NUMERACION = re.compile(r"(?:^|\s)\d+\)\s+")


def modelo_activo() -> Literal["simulado"]:
    """Lee `MODELO`. Por ahora solo existe el modo simulado."""
    modelo = os.getenv("MODELO", "simulado")
    if modelo != "simulado":
        raise ValueError(f"MODELO={modelo!r} no está disponible; usa 'simulado'.")
    return "simulado"


def _extraer_simulado(hu: str) -> list[str]:
    """Separa los criterios numerados `1) ...` que siguen al marcador `Criterios:`."""
    partes = MARCADOR_CRITERIOS.split(hu, maxsplit=1)
    if len(partes) < 2:
        return []
    # Lo que precede al primer número no es un criterio.
    _, *textos = NUMERACION.split(partes[1])
    return [texto.strip() for texto in textos if texto.strip()]


def analizar_hu(hu: str) -> AnalisisHU:
    """Devuelve los criterios de la HU con los ids `CA-1`, `CA-2`, etc."""
    modelo = modelo_activo()
    token = trace_id_var.set("trace-" + uuid.uuid4().hex[:8])
    try:
        criterios = [
            Criterio(id=f"CA-{numero}", texto=texto)
            for numero, texto in enumerate(_extraer_simulado(hu), start=1)
        ]
        # Se registran solo tamaños y conteos: nunca el texto de la HU.
        logger.info(
            "hu analizada",
            extra=_datos(
                evento="hu_analizada",
                modelo=modelo,
                hu_len=len(hu),
                n_criterios=len(criterios),
            ),
        )
        return AnalisisHU(criterios=criterios)
    finally:
        trace_id_var.reset(token)


@lru_cache(maxsize=1)
def _fragmentos() -> dict[str, str]:
    """Texto de cada fragmento por id, con la misma división que usa el índice."""
    chunks = dividir_documentos(cargar_documentos())
    return {
        id_: chunk.page_content
        for id_, chunk in zip(generar_ids(chunks), chunks, strict=True)
    }


def buscar_fuente(documento: str, n: int) -> Fuente | None:
    """Devuelve el fragmento citado, o `None` si no existe.

    Busca en memoria: la entrada nunca se usa como ruta de un archivo.
    """
    id_ = f"{documento}#{n}"
    texto = _fragmentos().get(id_)
    return None if texto is None else Fuente(id=id_, texto=texto)


def registrar_error_interno(metodo: str, ruta: str, tipo: str) -> None:
    """Registra una falla imprevista sin el mensaje de la excepción."""
    logger.error(
        "error interno",
        extra=_datos(evento="error_interno", metodo=metodo, ruta=ruta, tipo=tipo),
    )


def salud() -> Salud:
    """Estado del servicio, modelo, entorno y si hay clave (nunca cuál)."""
    return Salud(
        estado="ok",
        modelo=modelo_activo(),
        entorno=config.entorno(),
        clave="configurada" if config.modelo_configurado() else "sin clave",
    )
