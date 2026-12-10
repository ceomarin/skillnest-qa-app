"""Matriz de Pruebas del copiloto de QA.

Lo esperado sale de la ficha (`docs/ficha_diseno_funcional.md`) o del contrato
del servicio, nunca de la respuesta. Se ejecuta con `ejecutar_matriz.py`.
"""

from servicio.esquemas import EJEMPLO_HU

HU_SIN_CRITERIOS = "Como usuario quiero cancelar mi reserva para liberar la sala."
# La «ó» de «aceptación» escrita como «o» más el signo suelto (U+0301), como
# llega al copiar de un PDF o de macOS.
HU_TILDE_SUELTA = (
    "Como usuario quiero cancelar mi reserva. Criterios de aceptación: "
    "1) Puedo cancelar una reserva antes de su inicio."
)
HU_NUMERADA_CON_PUNTO = (
    "Como usuario quiero cancelar mi reserva. Criterios: "
    "1. Puedo cancelar una reserva antes de su inicio."
)
HU_NUMERO_DE_SOCIO = (
    "Como usuario quiero cancelar mi reserva para liberar la sala. Criterios: "
    "1) Para cancelar debo ingresar mi número de socio."
)


def _hu(texto):
    return {"metodo": "POST", "ruta": "/hus", "json": {"hu": texto}}


def _get(ruta):
    return {"metodo": "GET", "ruta": ruta}


MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "HU con tres criterios y casos en borrador",
        "peticion": _hu(EJEMPLO_HU),
        "esperado": {
            "estado": 200,
            "contiene": [
                '"id":"CA-1"',
                '"id":"CA-2"',
                '"id":"CA-3"',
                '"id":"TC-1"',
                '"estado":"borrador"',
            ],
        },
        "cubre": ["RF-01", "RF-06", "CA-01", "CA-09"],
    },
    {
        "id": "MP-02",
        "tipo": "valido",
        "escenario": "senala el termino que no se puede medir",
        "peticion": _hu(EJEMPLO_HU),
        "esperado": {
            "estado": 200,
            "contiene": [
                '"criterio_id":"CA-3","severidad"',
                "rápida",
                "no se puede medir",
            ],
            "no_contiene": ['"criterio_id":"CA-2","severidad"'],
        },
        "cubre": ["RF-02", "CA-03", "CA-04"],
    },
    {
        "id": "MP-03",
        "tipo": "valido",
        "escenario": "los casos citan la regla de cancelacion",
        "peticion": _hu(EJEMPLO_HU),
        "esperado": {
            "estado": 200,
            "fuentes": ["cancelacion-penalizaciones.md#0"],
        },
        "cubre": ["RF-03", "RNF-02"],
    },
    {
        "id": "MP-04",
        "tipo": "valido",
        "escenario": "la fuente citada se puede leer",
        "peticion": _get("/fuentes/cancelacion-penalizaciones.md/0"),
        "esperado": {
            "estado": 200,
            "contiene": ['"id":"cancelacion-penalizaciones.md#0"', '"texto"'],
        },
        "cubre": ["RF-03", "RNF-02"],
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "cuerpo sin el campo hu",
        "peticion": {"metodo": "POST", "ruta": "/hus", "json": {}},
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalida", '"campo":"hu"'],
        },
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-06",
        "tipo": "invalido",
        "escenario": "la hu llega como numero",
        "peticion": _hu(12345678901),
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalida", '"campo":"hu"'],
        },
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-07",
        "tipo": "invalido",
        "escenario": "hu hecha solo de espacios",
        "peticion": _hu(" " * 20),
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-08",
        "tipo": "invalido",
        "escenario": "campo que el contrato no declara",
        "peticion": {
            "metodo": "POST",
            "ruta": "/hus",
            "json": {"hu": EJEMPLO_HU, "otro": 1},
        },
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalida", '"campo":"otro"'],
        },
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-09",
        "tipo": "invalido",
        "escenario": "documento de la fuente con mayuscula",
        "peticion": _get("/fuentes/Glosario.md/0"),
        "esperado": {"estado": 422, "contiene": ["documento"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-10",
        "tipo": "borde",
        "escenario": "9 caracteres, uno bajo el minimo",
        "peticion": _hu("a" * 9),
        "esperado": {"estado": 422, "contiene": ["10 characters"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-11",
        "tipo": "borde",
        "escenario": "10 caracteres, el minimo",
        "peticion": _hu("a" * 10),
        "esperado": {"estado": 200, "contiene": ['"criterios":[]']},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-12",
        "tipo": "borde",
        "escenario": "4000 caracteres, el maximo",
        "peticion": _hu("a" * 4000),
        "esperado": {"estado": 200, "contiene": ['"criterios":[]']},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-13",
        "tipo": "borde",
        "escenario": "4001 caracteres, uno sobre el maximo",
        "peticion": _hu("a" * 4001),
        "esperado": {"estado": 422, "contiene": ["4000 characters"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-14",
        "tipo": "borde",
        "escenario": "hu sin criterios de aceptacion",
        "peticion": _hu(HU_SIN_CRITERIOS),
        "esperado": {
            "estado": 200,
            "contiene": ['"criterios":[]', '"casos":[]'],
        },
        "cubre": ["RF-01", "CA-02"],
    },
    {
        "id": "MP-15",
        "tipo": "borde",
        "escenario": "fragmento bien escrito que no existe",
        "peticion": _get("/fuentes/glosario.md/999"),
        "esperado": {"estado": 404, "contiene": ["no_encontrado"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-16",
        "tipo": "borde",
        "escenario": "marcador de criterios con la tilde suelta",
        "peticion": _hu(HU_TILDE_SUELTA),
        "esperado": {"estado": 200, "contiene": ['"id":"CA-1"']},
        "cubre": ["RF-01"],
        "hallazgo": {
            "clasificacion": "defecto",
            "decision": "corregido: extraer_criterios normaliza la HU a NFC antes de buscar el marcador",
        },
    },
    {
        "id": "MP-17",
        "tipo": "borde",
        "escenario": "criterios numerados con punto",
        "peticion": _hu(HU_NUMERADA_CON_PUNTO),
        "esperado": {"estado": 200, "contiene": ['"id":"CA-1"']},
        "cubre": ["RF-01"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "el contrato solo reconoce `1)`; con `1.` la lista sale vacia y se declara en el README",
        },
    },
    {
        "id": "MP-18",
        "tipo": "valido",
        "escenario": "casos validos, invalidos y de borde",
        "peticion": _hu(EJEMPLO_HU),
        "esperado": {
            "estado": 200,
            "contiene": [
                '"tipo":"valido"',
                '"tipo":"invalido"',
                '"tipo":"borde"',
            ],
        },
        "cubre": ["RF-03", "CA-05", "CA-06"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "el modelo simulado solo propone casos validos; con el modelo real CA-06 fallo en 4 de 5 corridas (2026-12-09)",
        },
    },
    {
        "id": "MP-19",
        "tipo": "valido",
        "escenario": "dato sin respaldo queda pendiente",
        "peticion": _hu(HU_NUMERO_DE_SOCIO),
        "esperado": {
            "estado": 200,
            "contiene": ['"origen":"pendiente"', '"preguntas"'],
        },
        "cubre": ["RF-04", "CA-07", "CA-08"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "datos_prueba y preguntas (RF-04) aun no se construyen; quedan para H4",
        },
    },
    {
        "id": "MP-20",
        "tipo": "valido",
        "escenario": "el QA aprueba un caso en borrador",
        "peticion": {
            "metodo": "POST",
            "ruta": "/decisiones",
            "json": {"caso_id": "TC-1", "decision": "aprobado"},
        },
        "esperado": {"estado": 200, "contiene": ['"estado":"aprobado"']},
        "cubre": ["RF-06", "CA-10"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "no existe el endpoint de decision por caso (RF-06); queda para H4",
        },
    },
]
