"""Contratos entre los componentes de la cadena y la guardia que los exige."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError


class ContratoIncumplido(Exception):
    """Un componente entregó algo distinto de lo que prometió."""


class _Estricto(BaseModel):
    # Un campo de más también es un cambio de contrato.
    model_config = ConfigDict(extra="forbid")


class CriterioExtraido(_Estricto):
    id: str
    texto: str


class Fragmento(_Estricto):
    fuente: str
    texto: str


class HallazgoPropuesto(_Estricto):
    criterio_id: str
    severidad: Literal["alta", "media", "baja"]
    descripcion: str


class CasoPropuesto(_Estricto):
    criterio_id: str
    tipo: Literal["valido", "invalido", "borde"]
    titulo: str
    pasos: list[str] = Field(min_length=2)
    resultado_esperado: str
    fuentes: list[str]


class RespuestaModelo(_Estricto):
    hallazgos: list[HallazgoPropuesto]
    casos: list[CasoPropuesto]


def exigir(tipo, valor, componente):
    """Comprueba que `valor` cumple el tipo o falla nombrando al culpable.

    El mensaje lleva la ubicación y la regla, nunca el valor recibido.
    """
    try:
        TypeAdapter(tipo).validate_python(valor)
    except ValidationError as error:
        raise _incumplimiento(componente, error) from None


def exigir_json(tipo, texto, componente):
    """Igual que `exigir`, para un componente que devuelve JSON como texto."""
    exigir(str, texto, componente)
    try:
        return TypeAdapter(tipo).validate_json(texto)
    except ValidationError as error:
        raise _incumplimiento(componente, error) from None


def _incumplimiento(componente, error):
    problemas = "; ".join(
        f"{'.'.join(str(p) for p in e['loc']) or 'valor'}: {e['msg']}"
        for e in error.errors()
    )
    return ContratoIncumplido(f"{componente} no cumple su contrato: {problemas}")
