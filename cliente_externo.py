"""Ejecuta los casos contra el servicio en marcha, por la red.

Uso, desde la raíz y con el servicio arrancado:
    python cliente_externo.py [http://127.0.0.1:8000]

Termina con código 0 si todos los casos se cumplen y con 1 si algo falla.
"""

import sys

import httpx2

from casos import CASOS, ejecutar_caso

URL_POR_OMISION = "http://127.0.0.1:8000"


def main(base_url):
    cumplidos = 0
    with httpx2.Client(base_url=base_url, timeout=10) as cliente:
        # Si el servicio no está sano, no tiene sentido ejecutar los casos.
        salud = cliente.get("/salud")
        if salud.status_code != 200:
            print(f"El servicio respondió con estado {salud.status_code} en /salud.")
            return False
        for caso in CASOS:
            ok, estado, _ = ejecutar_caso(cliente, caso)
            veredicto = "PASA " if ok else "FALLA"
            print(
                f"{veredicto} {caso['id']} {caso['metodo']} {caso['ruta']} "
                f"-> esperado {caso['estado']}, obtenido {estado}"
            )
            cumplidos += 1 if ok else 0
    print(f"\n{cumplidos} de {len(CASOS)} casos cumplidos")
    return cumplidos == len(CASOS)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else URL_POR_OMISION
    try:
        resultado = main(base)
    except httpx2.ConnectError:
        sys.exit(f"No se pudo conectar a {base}. Arranca el servicio.")
    except httpx2.HTTPError as error:
        sys.exit(f"La petición a {base} falló: {type(error).__name__}.")
    sys.exit(0 if resultado else 1)
