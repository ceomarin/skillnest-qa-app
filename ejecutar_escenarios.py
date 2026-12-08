"""Ejecuta los escenarios de extremo a extremo.

Uso:
    python ejecutar_escenarios.py [--destino interfaz|api] [--dos-veces]
"""

import sys
import time

import httpx2

from escenarios import ESCENARIOS

# Cada punto de entrada tiene su propio contrato.
DESTINOS = {
    "interfaz": "http://127.0.0.1:8080",
    "api": "http://127.0.0.1:8000",
}
RUTAS = {"interfaz": "/analizar", "api": "/hus"}


def enviar(base, hu, destino):
    """Hace la petición por el camino que corresponde al destino."""
    return httpx2.post(base + RUTAS[destino], json={"hu": hu}, timeout=10)


def fuentes_citadas(respuesta):
    """Fuentes de todos los casos, o `None` si la respuesta no trae casos."""
    try:
        casos = respuesta.json()["casos"]
    except (ValueError, KeyError, TypeError):
        return None
    return sorted({fuente for caso in casos for fuente in caso["fuentes"]})


def evaluar(escenario, respuesta):
    """Devuelve los motivos por los que no se cumple (vacía: pasa)."""
    motivos = []
    if respuesta.status_code != escenario["estado"]:
        motivos.append(
            f"estado {respuesta.status_code}, se esperaba {escenario['estado']}"
        )
    texto = respuesta.text
    for esperado in escenario["contiene"]:
        if esperado not in texto:
            motivos.append(f"falta {esperado!r}")
    for prohibido in escenario.get("no_contiene", []):
        if prohibido in texto:
            motivos.append(f"no debía aparecer {prohibido!r}")
    if "fuentes" not in escenario and "no_fuentes" not in escenario:
        return motivos
    citadas = fuentes_citadas(respuesta)
    if citadas is None:
        return [*motivos, "la respuesta no trae casos con fuentes"]
    esperadas = escenario.get("fuentes")
    if esperadas == [] and citadas:
        motivos.append(f"no debía citar nada y cita {citadas}")
    faltan = [f for f in esperadas or [] if f not in citadas]
    if faltan:
        motivos.append(f"faltan las fuentes {faltan}")
    sobran = [f for f in escenario.get("no_fuentes", []) if f in citadas]
    if sobran:
        motivos.append(f"no debía citar {sobran}")
    return motivos


def correr(destino="interfaz"):
    """Ejecuta todos los escenarios; devuelve un resultado por cada uno."""
    base = DESTINOS[destino]
    resultados = []
    for e in ESCENARIOS:
        inicio = time.perf_counter()
        try:
            respuesta = enviar(base, e["hu"], destino)
            motivos = evaluar(e, respuesta)
            estado = respuesta.status_code
        except httpx2.HTTPError as error:
            motivos = [f"sin respuesta: {type(error).__name__}"]
            estado = 0
        resultados.append(
            {
                "id": e["id"],
                "categoria": e["categoria"],
                "descripcion": e["descripcion"],
                "estado": estado,
                "ms": round((time.perf_counter() - inicio) * 1000),
                "motivos": motivos,
            }
        )
    return resultados


def imprimir(resultados):
    for r in resultados:
        marca = "PASA " if not r["motivos"] else "FALLA"
        print(
            f"{marca} {r['id']} {r['categoria']:<16} {r['estado']:>3} "
            f"{r['ms']:>4} ms  {r['descripcion']}"
        )
        for motivo in r["motivos"]:
            print(f"      -> {motivo}")
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    print(f"\n{cumplidos} de {len(resultados)} escenarios cumplidos")
    return cumplidos == len(resultados)


def firma(resultados):
    """Lo que debe repetirse igual en dos corridas: estado y motivos."""
    return [(r["id"], r["estado"], tuple(r["motivos"])) for r in resultados]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    destino = "interfaz"
    if "--destino" in sys.argv:
        destino = sys.argv[sys.argv.index("--destino") + 1]
    primera = correr(destino)
    todo_bien = imprimir(primera)
    if "--dos-veces" in sys.argv:
        igual = firma(primera) == firma(correr(destino))
        print(
            "Segunda corrida: "
            + ("mismos resultados" if igual else "RESULTADOS DISTINTOS")
        )
        todo_bien = todo_bien and igual
    sys.exit(0 if todo_bien else 1)
