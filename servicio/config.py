import os


class ConfiguracionIncompleta(Exception):
    """Falta una variable de entorno obligatoria."""


def entorno() -> str:
    """Dato de configuración: no es secreto y tiene valor por omisión."""
    return os.environ.get("ENTORNO", "desarrollo")


def modelo_pedido() -> str:
    """Qué modelo se quiere usar: `simulado` (por omisión) o `real`."""
    return os.environ.get("MODELO") or "simulado"


def respaldo_permitido() -> bool:
    """El respaldo solo se activa si alguien lo permite a propósito."""
    return os.environ.get("PERMITIR_RESPALDO") == "1"


def modelo_configurado() -> bool:
    """Indica si hay clave, sin revelarla."""
    return bool(os.environ.get("GEMINI_API_KEY"))


def clave_modelo() -> str:
    """Devuelve la clave solo cuando se necesita. Sin valor por omisión."""
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    return clave
