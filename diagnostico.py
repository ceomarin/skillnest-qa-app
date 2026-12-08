"""Ejecuta la cadena paso a paso y muestra qué pasa entre los componentes.

Uso: python diagnostico.py "texto de la HU"
Sin argumentos usa la HU de ejemplo. Se ejecuta en local, sin Docker ni clave.
"""

import sys

from servicio import cadena
from servicio.esquemas import EJEMPLO_HU


def forma(valor):
    """Resume un valor sin volcarlo entero."""
    if isinstance(valor, list):
        claves = sorted({k for e in valor if isinstance(e, dict) for k in e})
        return f"lista de {len(valor)} elemento(s), claves {claves}"
    if isinstance(valor, dict):
        tamanos = {clave: len(v) for clave, v in valor.items()}
        return f"dict {tamanos}"
    return f"{type(valor).__name__}: {str(valor)[:45]!r}"


def paso(nombre, funcion, *args):
    try:
        resultado = funcion(*args)
    except Exception as error:  # noqa: BLE001 - se muestra la falla del paso
        print(f"FALLA {nombre} -> {type(error).__name__}: {error}")
        raise SystemExit(1) from None
    print(f"ok    {nombre} -> {forma(resultado)}")
    return resultado


def main(hu):
    criterios = paso("extraer_criterios", cadena.extraer_criterios, hu)
    contextos = {
        c["id"]: paso(f"recuperar {c['id']}", cadena.recuperar, c["texto"])
        for c in criterios
    }
    prompt = paso("construir_prompt", cadena.construir_prompt, criterios, contextos)
    respuesta = paso("generar", cadena.ModeloSimulado().generar, prompt)
    paso("empaquetar", cadena.empaquetar, respuesta, criterios, contextos)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    main(" ".join(sys.argv[1:]) or EJEMPLO_HU)
