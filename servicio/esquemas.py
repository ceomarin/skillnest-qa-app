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
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        json_schema_extra={
            "description": "Lo que envía el QA. Un campo que no está declarado se rechaza."
        },
    )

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


class Hallazgo(BaseModel):
    criterio_id: str = Field(description="Criterio con el problema, como `CA-3`.")
    severidad: Literal["alta", "media", "baja"] = Field(
        description="Gravedad del problema."
    )
    descripcion: str = Field(description="Qué impide probar el criterio.")


class CasoPrueba(BaseModel):
    id: str = Field(
        pattern=r"^TC-[1-9]\d*$",
        description="Identificador del caso: TC-1, TC-2, etc. Lo asigna el servicio.",
    )
    criterio_id: str = Field(description="Criterio del que proviene.")
    tipo: Literal["valido", "invalido", "borde"] = Field(description="Tipo de caso.")
    titulo: str = Field(description="Título del caso.")
    pasos: list[str] = Field(min_length=2, description="Pasos, en orden.")
    resultado_esperado: str = Field(description="Lo que se debe observar.")
    fuentes: list[str] = Field(
        min_length=1,
        description="Fragmentos de la documentación que respaldan el caso.",
    )
    estado: Literal["borrador"] = Field(
        description="Todo caso nace en borrador, a la espera de aprobación."
    )


class AnalisisHU(BaseModel):
    criterios: list[Criterio] = Field(
        description="Criterios de la HU, en orden; vacía si la HU no tiene."
    )
    hallazgos: list[Hallazgo] = Field(
        description="Problemas que dificultan probar los criterios."
    )
    casos: list[CasoPrueba] = Field(
        description="Casos propuestos; solo para criterios con respaldo documentado."
    )


class Fuente(BaseModel):
    id: str = Field(
        description="Identificador del fragmento: `<documento>#<n>`, como en las citas."
    )
    texto: str = Field(description="Texto del fragmento de la documentación.")


class Salud(BaseModel):
    estado: Literal["ok", "error"] = Field(
        description="`error` si no hay ningún modelo que pueda atender."
    )
    modelo: str = Field(description="Modelo que se pidió con `MODELO`.")
    modelo_activo: Literal["simulado", "respaldo", "real", "ninguno"] = Field(
        description="Quién atiende ahora las solicitudes."
    )
    entorno: str = Field(
        description="Entorno de ejecución (`ENTORNO`): desarrollo o produccion."
    )
    clave: Literal["configurada", "sin clave"] = Field(
        description="Si hay clave del modelo. Nunca se devuelve su valor."
    )
    motivo: str | None = Field(
        default=None, description="Por qué no hay modelo; solo con `estado: error`."
    )


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla.")
    problema: str = Field(description="Regla que se incumple.")


class ErrorRespuesta(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "description": "Forma única de todos los errores. Nunca repite el valor recibido."
        }
    )

    codigo: str = Field(description="Código estable del error.")
    mensaje: str = Field(description="Explicación legible, sin detalles internos.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Detalle por campo; solo en entradas inválidas."
    )
