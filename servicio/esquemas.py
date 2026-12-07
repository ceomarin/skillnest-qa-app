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
LARGO_MINIMO_HU = 10
# Estimación sin medir: acota el costo de cada llamada al modelo.
LARGO_MAXIMO_HU = 4000
PATRON_DOCUMENTO = r"^[a-z][a-z-]*\.md$"
LARGO_MAXIMO_DOCUMENTO = 80


class SolicitudHU(BaseModel):
    """Lo que envía el QA. Un campo que no está declarado se rechaza."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    hu: str = Field(
        min_length=LARGO_MINIMO_HU,
        max_length=LARGO_MAXIMO_HU,
        description=(
            "Texto de la historia de usuario, con sus criterios de aceptación. "
            f"Entre {LARGO_MINIMO_HU} y {LARGO_MAXIMO_HU} caracteres, sin contar "
            "los espacios de los extremos."
        ),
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


class Fuente(BaseModel):
    id: str = Field(
        description="Identificador del fragmento: `<documento>#<n>`, como en las citas."
    )
    texto: str = Field(description="Texto del fragmento de la documentación.")


class Salud(BaseModel):
    estado: Literal["ok"] = Field(description="El servicio está en marcha.")
    modelo: Literal["simulado", "real"] = Field(
        description="Modelo que atiende las solicitudes."
    )
    entorno: str = Field(
        description="Entorno de ejecución (`ENTORNO`): desarrollo o produccion."
    )
    clave: Literal["configurada", "sin clave"] = Field(
        description="Si hay clave del modelo. Nunca se devuelve su valor."
    )


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla.")
    problema: str = Field(description="Regla que se incumple.")


class ErrorRespuesta(BaseModel):
    """Forma única de todos los errores. Nunca repite el valor recibido."""

    codigo: str = Field(description="Código estable del error.")
    mensaje: str = Field(description="Explicación legible, sin detalles internos.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Detalle por campo; solo en entradas inválidas."
    )
