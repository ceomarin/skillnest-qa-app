"""Elección del modelo y su componente de respaldo.

El respaldo cumple el mismo contrato que la pieza real, se activa solo si
alguien lo permite y siempre se ve en `/salud`. Ver `docs/respaldos.md`.
"""

from servicio import config
from servicio.cadena import ModeloSimulado

# Pasa a True cuando el cliente real esté integrado y probado.
CLIENTE_INTEGRADO = False


class ModeloNoDisponible(Exception):
    """El modelo pedido no puede responder ahora."""


class ModeloReal:
    """La pieza real. Hoy está incompleta."""

    nombre = "real"

    @staticmethod
    def motivo_no_disponible():
        """Devuelve por qué no se puede usar, o `None` si se puede."""
        if not config.modelo_configurado():
            return "falta GEMINI_API_KEY"
        if not CLIENTE_INTEGRADO:
            return "el cliente de Gemini aún no está integrado"
        return None

    def generar(self, prompt):
        raise ModeloNoDisponible(
            self.motivo_no_disponible() or "cliente real sin implementar"
        )


class ModeloRespaldo(ModeloSimulado):
    """Reemplaza a la pieza real mientras está incompleta."""

    nombre = "respaldo"


def elegir_modelo():
    """Devuelve el modelo que atiende ahora, o falla a la vista."""
    pedido = config.modelo_pedido()
    if pedido == "simulado":
        return ModeloSimulado()
    if pedido != "real":
        # Un error de escritura no se convierte en el modelo simulado.
        raise ModeloNoDisponible("MODELO debe ser 'simulado' o 'real'")
    motivo = ModeloReal.motivo_no_disponible()
    if motivo is None:
        return ModeloReal()
    if config.respaldo_permitido():
        return ModeloRespaldo()
    raise ModeloNoDisponible(motivo)
