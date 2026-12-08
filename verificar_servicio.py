"""Comprueba el servicio: su documentación y los criterios CA-01 y CA-02 de la ficha.

Se ejecuta desde la raíz con `python verificar_servicio.py`. No levanta un servidor
ni gasta API. Termina con código 0 si todo se cumple y con 1 si algo falla.
"""

import os

os.environ.setdefault("MODELO", "simulado")

from fastapi.testclient import TestClient

from servicio.esquemas import EJEMPLO_HU
from servicio.main import app

cliente = TestClient(app)
HU_SIN_CRITERIOS = "Como usuario quiero cancelar mi reserva para liberar la sala."
MODELOS = (
    "SolicitudHU",
    "AnalisisHU",
    "Criterio",
    "Hallazgo",
    "CasoPrueba",
    "Fuente",
    "Salud",
    "CampoInvalido",
    "ErrorRespuesta",
)


def esquema():
    return cliente.get("/openapi.json").json()


def docs_navegables():
    respuesta = cliente.get("/docs")
    if respuesta.status_code != 200:
        return False, f"/docs responde {respuesta.status_code}"
    return True, f"rutas documentadas: {sorted(esquema()['paths'])}"


def campos_documentados():
    esquemas = esquema()["components"]["schemas"]
    sin = [
        f"{nombre}.{campo}"
        for nombre in MODELOS
        for campo, datos in esquemas[nombre]["properties"].items()
        if "description" not in datos
    ]
    if sin:
        return False, f"sin descripción: {sin}"
    return True, "todos los campos tienen descripción"


def ca_01():
    respuesta = cliente.post("/hus", json={"hu": EJEMPLO_HU})
    criterios = respuesta.json()["criterios"]
    ids = [criterio["id"] for criterio in criterios]
    ok = (
        respuesta.status_code == 200
        and ids == ["CA-1", "CA-2", "CA-3"]
        and "24 horas" in criterios[1]["texto"]
        and "1 punto" in criterios[1]["texto"]
    )
    texto_ca_2 = criterios[1]["texto"] if len(criterios) > 1 else "(no existe)"
    return ok, f"estado {respuesta.status_code}, ids {ids}, CA-2: {texto_ca_2}"


def ca_02():
    respuesta = cliente.post("/hus", json={"hu": HU_SIN_CRITERIOS})
    datos = respuesta.json()
    ok = respuesta.status_code == 200 and datos.get("criterios") == []
    return ok, f"estado {respuesta.status_code}, respuesta {datos}"


COMPROBACIONES = [
    ("DOC-1", "documentación en /docs", docs_navegables),
    ("DOC-2", "campos documentados", campos_documentados),
    ("CA-01", "HU con 3 criterios numerados", ca_01),
    ("CA-02", "HU sin criterios: lista vacía", ca_02),
]


def ejecutar(comprobaciones):
    cumplidas = 0
    for id_, descripcion, prueba in comprobaciones:
        # Una excepción cuenta como fallo y se muestra como evidencia.
        try:
            ok, evidencia = prueba()
        except Exception as error:  # noqa: BLE001
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)
