
import hashlib
import importlib
import json
import logging
import os
import sys
import time
from datetime import date
from pathlib import Path

CLASIFICACIONES = ("defecto", "expectativa", "limitacion", "entorno")


def cargar(nombre="matriz_pruebas"):
    """Importa el módulo que define MATRIZ."""
    return importlib.import_module(nombre).MATRIZ


def registro_de(nombre):
    return Path("docs") / f"{nombre}.md"


def abrir_cliente(url=None):
    """Devuelve un cliente con .request(), en memoria o por red."""
    if url:
        import httpx2

        return httpx2.Client(base_url=url, timeout=10)
    # La matriz en memoria nunca usa el modelo real.
    os.environ.setdefault("MODELO", "simulado")
    from fastapi.testclient import TestClient

    from servicio.main import app

    logging.disable(logging.CRITICAL)
    # Sin esto, un error interno se relanza y se confunde con una falla de
    # entorno en lugar de verse como un 500.
    return TestClient(app, raise_server_exceptions=False)


def fuentes_citadas(respuesta):
    """Fuentes que citan los casos de la respuesta, o `None` si no es JSON."""
    try:
        casos = respuesta.json().get("casos", [])
    except ValueError:
        return None
    return sorted({fuente for caso in casos for fuente in caso["fuentes"]})


def motivos_de_falla(esperado, respuesta):
    """Devuelve por qué no se cumple lo esperado (vacía: cumple)."""
    motivos = []
    if respuesta.status_code != esperado["estado"]:
        motivos.append(
            f"estado {respuesta.status_code}, se esperaba {esperado['estado']}"
        )
    for texto in esperado.get("contiene", []):
        if texto not in respuesta.text:
            motivos.append(f"falta {texto!r}")
    for texto in esperado.get("no_contiene", []):
        if texto in respuesta.text:
            motivos.append(f"no debía aparecer {texto!r}")
    if "fuentes" in esperado:
        pedidas = esperado["fuentes"]
        citadas = fuentes_citadas(respuesta)
        cumple = citadas is not None and (
            set(pedidas) <= set(citadas) if pedidas else not citadas
        )
        if not cumple:
            motivos.append(f"fuentes {citadas}, se esperaba {pedidas}")
    return motivos


def ejecutar(cliente, matriz):
    """Ejecuta cada escenario y devuelve su resultado."""
    resultados = []
    for e in matriz:
        p = e["peticion"]
        inicio = time.perf_counter()
        try:
            r = cliente.request(p["metodo"], p["ruta"], json=p.get("json"))
            motivos = motivos_de_falla(e["esperado"], r)
            estado = r.status_code
        except Exception as error:  # noqa: BLE001 - falló el entorno, no el servicio
            motivos = [f"sin respuesta: {type(error).__name__}"]
            estado = 0
        ms = round((time.perf_counter() - inicio) * 1000)
        resultados.append(
            {
                "id": e["id"],
                "tipo": e["tipo"],
                "estado": estado,
                "ms": ms,
                "resultado": "PASA" if not motivos else "FALLA",
                "motivos": motivos,
                "hallazgo": e.get("hallazgo"),
            }
        )
    return resultados


def huella(matriz):
    """Identifica la matriz: cambia si cambia cualquier escenario."""
    texto = json.dumps(matriz, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def resumen(resultados):
    pasan = sum(1 for r in resultados if r["resultado"] == "PASA")
    return pasan, len(resultados)


def imprimir(resultados):
    for r in resultados:
        print(
            f"{r['resultado']:5} {r['id']} {r['tipo']:8} {r['estado']:3} {r['ms']:4} ms"
        )
        for motivo in r["motivos"]:
            print(f"      -> {motivo}")
    pasan, total = resumen(resultados)
    print(f"\nEscenarios: {pasan} de {total} cumplidos")


def describir_peticion(p):
    cuerpo = ""
    if "json" in p:
        cuerpo = " " + json.dumps(p["json"], ensure_ascii=False)
    texto = f"{p['metodo']} {p['ruta']}{cuerpo}"
    return texto if len(texto) <= 60 else texto[:57] + "..."


def describir_esperado(e):
    partes = [str(e["estado"])]
    partes += [f"contiene {texto!r}" for texto in e.get("contiene", [])]
    partes += [f"sin {texto!r}" for texto in e.get("no_contiene", [])]
    if "fuentes" in e:
        partes.append(f"fuentes {e['fuentes']}")
    return "; ".join(partes)


def escribir_registro(resultados, matriz, ruta):
    pasan, total = resumen(resultados)
    por_id = {e["id"]: e for e in matriz}
    lineas = [
        "# Matriz de Pruebas",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella(matriz)}",
        f"Escenarios: {pasan} de {total} cumplidos",
        "",
        "| ID | Tipo | Escenario | Petición | Esperado | Cubre | Resultado | Hallazgo |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in resultados:
        e = por_id[r["id"]]
        h = r["hallazgo"]
        hallazgo = f"{h['clasificacion']}: {h['decision']}" if h else ""
        lineas.append(
            f"| {r['id']} | {r['tipo']} | {e['escenario']} "
            f"| `{describir_peticion(e['peticion'])}` "
            f"| {describir_esperado(e['esperado'])} "
            f"| {', '.join(e['cubre'])} "
            f"| {r['resultado']} | {hallazgo} |"
        )
    ruta.parent.mkdir(exist_ok=True)
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def valor(argumentos, opcion, por_omision=None):
    if opcion in argumentos:
        return argumentos[argumentos.index(opcion) + 1]
    return por_omision


def main(argumentos):
    nombre = valor(argumentos, "--matriz", "matriz_pruebas")
    matriz = cargar(nombre)
    cliente = abrir_cliente(valor(argumentos, "--url"))
    resultados = ejecutar(cliente, matriz)
    imprimir(resultados)
    if "--escribir" in argumentos:
        ruta = registro_de(nombre)
        escribir_registro(resultados, matriz, ruta)
        print(f"Registro escrito en {ruta}")
    pasan, total = resumen(resultados)
    return 0 if pasan == total else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
