"""Casos de prueba de la API, escritos como datos.

Los usan `tests/test_api.py`, `cliente_externo.py` y `registrar_pruebas.py`. Los
ids `V-` son peticiones válidas y los `I-`, inválidas. `contiene` es un fragmento
estable de la respuesta, no la respuesta completa.
"""

HU_CON_CRITERIOS = (
    "Como usuario quiero cancelar mi reserva para liberar la sala. Criterios: "
    "1) Puedo cancelar una reserva antes de su inicio. "
    "2) Si cancelo con menos de 24 horas de antelación, recibo 1 punto de "
    "penalización. "
    "3) La cancelación debe ser rápida."
)
HU_SIN_CRITERIOS = "Como usuario quiero cancelar mi reserva para liberar la sala."

CASOS = [
    {
        "id": "V-01",
        "descripcion": "CA-01: HU con 3 criterios numerados",
        "metodo": "POST",
        "ruta": "/hus",
        "json": {"hu": HU_CON_CRITERIOS},
        "estado": 200,
        "contiene": '"id":"CA-3"',
    },
    {
        "id": "V-02",
        "descripcion": "CA-02: HU sin criterios devuelve una lista vacía",
        "metodo": "POST",
        "ruta": "/hus",
        "json": {"hu": HU_SIN_CRITERIOS},
        "estado": 200,
        "contiene": '"criterios":[]',
    },
    {
        "id": "V-03",
        "descripcion": "comprobación de salud",
        "metodo": "GET",
        "ruta": "/salud",
        "estado": 200,
        "contiene": '"estado":"ok"',
    },
    {
        "id": "V-04",
        "descripcion": "HU en el largo mínimo (10 caracteres)",
        "metodo": "POST",
        "ruta": "/hus",
        "json": {"hu": "a" * 10},
        "estado": 200,
        "contiene": '"criterios":[]',
    },
    {
        "id": "V-05",
        "descripcion": "HU en el largo máximo (4000 caracteres)",
        "metodo": "POST",
        "ruta": "/hus",
        "json": {"hu": "a" * 4000},
        "estado": 200,
        "contiene": '"criterios":[]',
    },
    {
        "id": "V-06",
        "descripcion": "fuente existente de la documentación",
        "metodo": "GET",
        "ruta": "/fuentes/cancelacion-penalizaciones.md/0",
        "estado": 200,
        "contiene": '"id":"cancelacion-penalizaciones.md#0"',
    },
    {
        "id": "I-01",
        "descripcion": "falta el campo hu",
        "metodo": "POST",
        "ruta": "/hus",
        "json": {},
        "estado": 422,
        "contiene": "Field required",
    },
    {
        "id": "I-02",
        "descripcion": "HU vacía",
        "metodo": "POST",
        "ruta": "/hus",
        "json": {"hu": ""},
        "estado": 422,
        "contiene": "at least 10 characters",
    },
    {
        # 20 espacios superan el mínimo: solo se rechaza si antes se recortan.
        "id": "I-03",
        "descripcion": "HU de 20 espacios",
        "metodo": "POST",
        "ruta": "/hus",
        "json": {"hu": " " * 20},
        "estado": 422,
        "contiene": "at least 10 characters",
    },
    {
        "id": "I-04",
        "descripcion": "HU bajo el largo mínimo (9 caracteres)",
        "metodo": "POST",
        "ruta": "/hus",
        "json": {"hu": "a" * 9},
        "estado": 422,
        "contiene": "at least 10 characters",
    },
    {
        "id": "I-05",
        "descripcion": "HU sobre el largo máximo (4001 caracteres)",
        "metodo": "POST",
        "ruta": "/hus",
        "json": {"hu": "a" * 4001},
        "estado": 422,
        "contiene": "at most 4000 characters",
    },
    {
        "id": "I-06",
        "descripcion": "HU con tipo incorrecto",
        "metodo": "POST",
        "ruta": "/hus",
        "json": {"hu": 123},
        "estado": 422,
        "contiene": "valid string",
    },
    {
        "id": "I-07",
        "descripcion": "campo no declarado",
        "metodo": "POST",
        "ruta": "/hus",
        "json": {"hu": HU_SIN_CRITERIOS, "modelo": "real"},
        "estado": 422,
        "contiene": "Extra inputs are not permitted",
    },
    {
        "id": "I-08",
        "descripcion": "cuerpo que no es JSON válido",
        "metodo": "POST",
        "ruta": "/hus",
        "contenido": '{"hu": ',
        "estado": 422,
        "contiene": "JSON decode error",
    },
    {
        "id": "I-09",
        "descripcion": "método no permitido",
        "metodo": "GET",
        "ruta": "/hus",
        "estado": 405,
        "contiene": "metodo_no_permitido",
    },
    {
        "id": "I-10",
        "descripcion": "ruta que no existe",
        "metodo": "GET",
        "ruta": "/ruta-inexistente",
        "estado": 404,
        "contiene": "no_encontrado",
    },
    {
        "id": "I-11",
        "descripcion": "fuente con formato correcto que no existe",
        "metodo": "GET",
        "ruta": "/fuentes/cancelacion-penalizaciones.md/99",
        "estado": 404,
        # El 404 de una ruta inexistente no trae este mensaje.
        "contiene": "No existe la fuente",
    },
    {
        "id": "I-12",
        "descripcion": "documento de la fuente mal formado",
        "metodo": "GET",
        "ruta": "/fuentes/ABC/0",
        "estado": 422,
        "contiene": '"campo":"documento"',
    },
]


def ejecutar_caso(cliente, caso):
    """Envía el caso con cualquier cliente que tenga `.request()`."""
    if "contenido" in caso:
        respuesta = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        respuesta = cliente.request(caso["metodo"], caso["ruta"], json=caso.get("json"))
    ok = respuesta.status_code == caso["estado"] and caso["contiene"] in respuesta.text
    return ok, respuesta.status_code, respuesta.text
