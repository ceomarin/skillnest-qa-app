"""Contrato del servicio: qué entra y qué sale. Sin HTTP y sin lógica de negocio."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

EJEMPLO_HU = (
    "Como usuario quiero cancelar mi reserva para liberar la sala. Criterios: "
    "1) Puedo cancelar una reserva antes de su inicio. "
    "2) Si cancelo con menos de 24 horas de antelación, recibo 1 punto de "
    "penalización. "
    "3) La cancelación debe ser rápida."
)


class SolicitudHU(BaseModel):
    """Lo que envía el QA. Un campo que no está declarado se rechaza."""

    model_config = ConfigDict(extra="forbid")

    hu: str = Field(
        description="Texto de la historia de usuario, con sus criterios de aceptación.",
        examples=[EJEMPLO_HU],
    )


class Criterio(BaseModel):
    id: str = Field(
        pattern=r"^CA-[1-9]\d*$",
        description="Identificador del criterio: CA-1, CA-2, etc. Lo asigna el servicio.",
    )
    texto: str = Field(description="Texto del criterio, tal como está en la HU.")


class AnalisisHU(BaseModel):
    criterios: list[Criterio] = Field(
        description="Criterios de la HU, en orden; vacía si la HU no tiene."
    )


class Salud(BaseModel):
    estado: Literal["ok"] = Field(description="El servicio está en marcha.")
    modelo: Literal["simulado", "real"] = Field(
        description="Modelo que atiende las solicitudes."
    )


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Código estable del error.")
    mensaje: str = Field(description="Explicación legible, sin detalles internos.")
