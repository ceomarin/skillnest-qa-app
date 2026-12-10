import json
import sys

from ejecutar_matriz import abrir_cliente

USO = """Muestra la respuesta del servicio a una petición, sin red.

Uso:
    python mirar.py GET /salud
    python mirar.py POST /hus '{"hu": "Criterios: 1) Puedo cancelar."}'
El cuerpo es JSON; admite escapes como \\u0301."""


def main(argumentos):
    if len(argumentos) < 2:
        print(USO)
        return 2
    metodo, ruta = argumentos[0].upper(), argumentos[1]
    cuerpo = json.loads(argumentos[2]) if len(argumentos) > 2 else None
    r = abrir_cliente().request(metodo, ruta, json=cuerpo)
    print(f"estado {r.status_code}")
    try:
        print(json.dumps(r.json(), ensure_ascii=False, indent=2))
    except ValueError:
        print(r.text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
