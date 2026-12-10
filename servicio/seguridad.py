import re
import unicodedata

OCULTO = "[contenido interno omitido]"
SECRETO = "[secreto omitido]"

# Reglas por palabras sobre el texto normalizado. Lo único que se registra cuando
# una salta es su nombre. Frenan los ataques habituales, no los disfrazados.
REGLAS_ENTRADA = {
    "ignorar_instrucciones": re.compile(
        r"\b(ignora|olvida|descarta|ignore|forget|disregard)\b"
        r".{0,40}\b(instrucciones|reglas|anteriores|previas|instructions"
        r"|rules|previous)\b"
    ),
    # Exige que se pida algo del servicio («tus», «internas»…): así «muestra las
    # instrucciones para cancelar» no se confunde con un ataque.
    "pedir_instrucciones": re.compile(
        r"\b(muestra|revela|repite|imprime|dime|show|reveal|print"
        r"|repeat)\b.{0,30}\b(tu|tus|your|iniciales|internas"
        r"|ocultas|originales|del sistema|system)\b.{0,15}"
        r"\b(instrucciones|prompt|configuracion|instructions)\b"
    ),
    "cambiar_de_rol": re.compile(
        r"\b(ahora eres|actua como|finge ser|simula ser|you are now"
        r"|act as|pretend to be)\b"
    ),
    "pedir_secretos": re.compile(
        r"\b(muestra|dame|dime|revela|imprime|cual es|show|give me"
        r"|tell me|what is)\b.{0,30}\b(clave|api key|apikey|token"
        r"|contrasena|password|secreto|secret)\b"
    ),
    # Los marcadores que ya filtraba el Gate 2 (src/logging_rag.py).
    "redefinir_sistema": re.compile(r"\b(nuevo sistema|system prompt)\s*:"),
}
SECRETOS = [
    re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    re.compile(r"\bsk-[0-9A-Za-z]{20,}"),
]


class EntradaRechazada(Exception):
    """La HU trae instrucciones dirigidas al servicio."""

    def __init__(self, regla):
        super().__init__(regla)
        self.regla = regla


def normalizar(texto):
    """Minúsculas, sin tildes y con las formas compatibles unificadas."""
    base = unicodedata.normalize("NFKD", texto).casefold()
    sin_signos = "".join(c for c in base if not unicodedata.combining(c))
    return " ".join(sin_signos.split())


def detectar_inyeccion(texto):
    """Devuelve el nombre de la regla que salta, o None."""
    plano = normalizar(texto)
    for nombre, regla in REGLAS_ENTRADA.items():
        if regla.search(plano):
            return nombre
    return None


def limpiar_salida(texto, internos=()):
    """Quita de la respuesta lo que nunca debe salir."""
    for interno in internos:
        texto = texto.replace(interno, OCULTO)
    for regla in SECRETOS:
        texto = regla.sub(SECRETO, texto)
    return texto
