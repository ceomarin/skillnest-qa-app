LECTOR = "Autorrevisión: el autor del proyecto, en un clon limpio"
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

# Adaptado: las cinco tareas del curso, con el término propio de este servicio.
TAREAS = [
    ("Poner el servicio en marcha", 'GET /salud responde "estado": "ok"'),
    (
        "Analizar la HU de ejemplo de docs/api.md",
        "Recibe 200 con CA-1 a CA-3 y casos que citan fuentes",
    ),
    (
        "Leer la fuente que cita un caso",
        "GET /fuentes devuelve el texto del fragmento citado",
    ),
    ("Provocar un error a su elección", "Entiende qué recibió y por qué"),
    (
        "Analizar dos HU propias",
        "Sabe si los casos son correctos y de dónde sale cada uno",
    ),
]

# Pendiente: se completa con la pasada cronometrada.
PASADAS = []

OBSERVACIONES = []
