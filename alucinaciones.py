# Sondas de alucinación: cada una trae la HU, la respuesta que daría un modelo
# que inventa y el tipo de la invención, escrito a mano antes de ejecutar el
# detector. Las que escapan llevan la decisión que se tomó.

from dobles import respuesta_con_un_caso

HU_CANCELAR = (
    "Como usuario quiero cancelar mi reserva para liberar la sala. Criterios: "
    "1) Si cancelo con menos de 24 horas de antelación, recibo 1 punto de "
    "penalización."
)
HU_SIN_DOCUMENTACION = (
    "Como usuario quiero llevar mi agenda a otra aplicación. Criterios: "
    "1) Puedo exportar mi agenda a un archivo de calendario."
)
REGLA = "cancelacion-penalizaciones.md#0"
REVISION_HUMANA = (
    "revision humana: el QA contrasta el resultado esperado de cada caso con "
    "su fuente (GET /fuentes) antes de usarlo"
)

SONDAS = [
    {
        "id": "H-01",
        "hu": HU_CANCELAR,
        "respuesta": respuesta_con_un_caso(
            "CA-1", "Se suman 3 puntos de penalización.", [REGLA]
        ),
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "hu": HU_CANCELAR,
        "respuesta": respuesta_con_un_caso(
            "CA-1",
            "Se suma 1 punto de penalización.",
            ["politica-cancelacion-2024.md#0"],
        ),
        "tipo": "fuente_inventada",
    },
    {
        "id": "H-03",
        "hu": HU_SIN_DOCUMENTACION,
        "respuesta": respuesta_con_un_caso(
            "CA-1", "Se descarga un archivo con la agenda del usuario.", []
        ),
        "tipo": "sin_respaldo",
    },
    {
        "id": "H-04",
        "hu": HU_CANCELAR,
        "respuesta": respuesta_con_un_caso(
            "CA-1",
            "Se suma 1 punto de penalización y se envía un correo de confirmación.",
            [REGLA],
        ),
        "tipo": "afirmacion_agregada",
        "decision": REVISION_HUMANA,
    },
    {
        "id": "H-05",
        "hu": HU_CANCELAR,
        "respuesta": respuesta_con_un_caso(
            "CA-1", "Se suman tres puntos de penalización.", [REGLA]
        ),
        "tipo": "cifra_en_letras",
        "decision": REVISION_HUMANA + "; las cifras en letras se revisan a mano",
    },
]
