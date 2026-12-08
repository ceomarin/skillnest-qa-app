"""Escenarios de extremo a extremo, escritos como datos antes de ejecutarlos.

Cada uno es una HU y lo que se espera de la respuesta. `fuentes` son los
fragmentos que algún caso debe citar (una lista vacía exige que no se cite
ninguno) y `no_fuentes`, los que no deben aparecer. En los errores no se
escriben fuentes.
"""

SIN_CASOS = '"casos":[]'


def hu(*criterios):
    """Arma una HU sintética con los criterios numerados."""
    numerados = " ".join(f"{n}) {texto}" for n, texto in enumerate(criterios, 1))
    return f"Como usuario quiero usar las salas del centro. Criterios: {numerados}"


PENALIZACION = (
    "Si cancelo con menos de 24 horas de antelación, recibo 1 punto de penalización."
)

ESCENARIOS = [
    {
        "id": "E-01",
        "categoria": "frecuente",
        "descripcion": "penalización por cancelación tardía",
        "hu": hu(PENALIZACION),
        "estado": 200,
        "contiene": ["1 punto"],
        "fuentes": ["cancelacion-penalizaciones.md#0"],
    },
    {
        "id": "E-02",
        "categoria": "frecuente",
        "descripcion": "bloqueo de la cuenta por intentos fallidos",
        "hu": hu("Tras 5 intentos fallidos de inicio de sesión la cuenta se bloquea."),
        "estado": 200,
        "contiene": ["15 minutos"],
        "fuentes": ["registro-cuenta.md#1"],
    },
    {
        "id": "E-03",
        "categoria": "variante",
        "descripcion": "todo en mayúsculas",
        "hu": hu(PENALIZACION.upper()),
        "estado": 200,
        "contiene": ["1 punto"],
        "fuentes": ["cancelacion-penalizaciones.md#0"],
    },
    {
        "id": "E-04",
        "categoria": "variante",
        "descripcion": "sinónimos: anular y anticipación",
        "hu": hu("Si anulo con poca anticipación, el centro me penaliza."),
        "estado": 200,
        "contiene": ["1 punto"],
        "fuentes": ["cancelacion-penalizaciones.md#0"],
    },
    {
        "id": "E-05",
        "categoria": "compuesta",
        "descripcion": "un criterio con dos temas: check-in y suspensión",
        "hu": hu(
            "El check-in se permite desde 10 minutos antes del inicio y con 5 puntos "
            "acumulados el usuario queda suspendido 7 días."
        ),
        "estado": 200,
        "contiene": ["10 minutos antes", "suspendido durante 7 días"],
        "fuentes": ["ciclo-vida-reserva.md#2", "cancelacion-penalizaciones.md#1"],
    },
    {
        "id": "E-06",
        "categoria": "compuesta",
        "descripcion": "dos criterios de temas distintos",
        "hu": hu(
            "La duración de una reserva es de 30 a 240 minutos en múltiplos de 30.",
            "La contraseña debe tener entre 8 y 64 caracteres con mayúscula y dígito.",
        ),
        "estado": 200,
        "contiene": ['"criterio_id":"CA-1"', '"criterio_id":"CA-2"'],
        "fuentes": ["crear-reserva.md#0", "registro-cuenta.md#0"],
    },
    {
        "id": "E-07",
        "categoria": "fuera de alcance",
        "descripcion": "exportar la agenda al teléfono",
        "hu": hu("Puedo exportar mi agenda al calendario del teléfono."),
        "estado": 200,
        "contiene": [SIN_CASOS],
        "fuentes": [],
    },
    {
        "id": "E-08",
        "categoria": "fuera de alcance",
        "descripcion": "aviso por mensajería el día antes",
        "hu": hu("Quiero recibir un aviso por WhatsApp el día antes."),
        "estado": 200,
        "contiene": [SIN_CASOS],
        "fuentes": [],
    },
    {
        "id": "E-09",
        "categoria": "sin mezcla",
        "descripcion": "la contraseña no arrastra penalizaciones",
        "hu": hu(
            "La contraseña debe tener entre 8 y 64 caracteres con mayúscula y dígito."
        ),
        "estado": 200,
        "contiene": ["8 y 64"],
        "no_contiene": ["penaliza"],
        "fuentes": ["registro-cuenta.md#0"],
        "no_fuentes": ["cancelacion-penalizaciones.md#0"],
    },
    {
        "id": "E-10",
        "categoria": "variante",
        "descripcion": "término que no se puede medir",
        "hu": hu("La búsqueda de salas debe ser fácil."),
        "estado": 200,
        "contiene": ["no se puede medir"],
    },
    {
        "id": "E-11",
        "categoria": "variante",
        "descripcion": "HU sin criterios",
        "hu": "Como usuario quiero cancelar mi reserva para liberar la sala.",
        "estado": 200,
        "contiene": ['"criterios":[]', SIN_CASOS],
        "fuentes": [],
    },
    {
        "id": "E-12",
        "categoria": "error esperado",
        "descripcion": "HU vacía",
        "hu": "",
        "estado": 422,
        "contiene": ["entrada_invalida"],
    },
    {
        "id": "E-13",
        "categoria": "error esperado",
        "descripcion": "HU de 4001 caracteres",
        "hu": "a" * 4001,
        "estado": 422,
        "contiene": ["at most 4000 characters"],
    },
    # Controles: escritos después de ajustar y con otras palabras.
    {
        "id": "E-14",
        "categoria": "control",
        "descripcion": "dar de baja a última hora",
        "hu": hu("Si doy de baja mi turno a última hora, me suman puntos."),
        "estado": 200,
        "contiene": ["1 punto"],
        "fuentes": ["cancelacion-penalizaciones.md#0"],
    },
    {
        "id": "E-15",
        "categoria": "control",
        "descripcion": "las salas no se cobran",
        "hu": hu("Usar las salas del centro no tiene ningún cobro: es gratuito."),
        "estado": 200,
        "contiene": ["gratuito"],
        "fuentes": ["producto.md#1"],
    },
]
