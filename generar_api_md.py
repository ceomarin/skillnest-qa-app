import contextlib
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS
from servicio.cadena import fragmentos_del_corpus
from servicio.main import app

SALIDA = Path("docs/api.md")
BASE = "http://127.0.0.1:8000"
CORRECTA = "Respuesta correcta."
# Adaptado: cada ejemplo corre con el modelo simulado y sin clave, salvo lo que
# fije su propio "entorno". Así el documento no depende de la terminal de quien
# lo genera y ningún ejemplo llama a Gemini.
ENTORNO_BASE = {
    "MODELO": "simulado",
    "GEMINI_API_KEY": None,
    "PERMITIR_RESPALDO": None,
    "ENTORNO": None,
}


def regla(esquema):
    partes = []
    # Adaptado: también resume un largo con un solo límite y un mínimo numérico.
    if "minLength" in esquema and "maxLength" in esquema:
        minimo, maximo = esquema["minLength"], esquema["maxLength"]
        partes.append(f"{minimo} a {maximo} caracteres")
    elif "maxLength" in esquema:
        partes.append(f"hasta {esquema['maxLength']} caracteres")
    if "pattern" in esquema:
        partes.append(f"formato `{esquema['pattern']}`")
    if "minimum" in esquema:
        partes.append(f"entero desde {esquema['minimum']}")
    return ", ".join(partes) or "sin restriccion"


def esquema_de(spec, ref):
    return spec["components"]["schemas"][ref.rsplit("/", 1)[1]]


def curl(ej):
    orden = f"curl -s {BASE}{ej['ruta']}"
    if "json" in ej:
        cuerpo = json.dumps(ej["json"], ensure_ascii=False)
        orden = (
            f"curl -s -X {ej['metodo']} {BASE}{ej['ruta']} \\\n"
            '  -H "Content-Type: application/json" \\\n'
            f"  -d '{cuerpo}'"
        )
    return orden


@contextlib.contextmanager
def con_entorno(entorno):
    antes = {n: os.environ.get(n) for n in entorno}
    for nombre, valor in entorno.items():
        if valor is None:
            os.environ.pop(nombre, None)
        else:
            os.environ[nombre] = valor
    try:
        yield
    finally:
        for nombre, valor in antes.items():
            if valor is None:
                os.environ.pop(nombre, None)
            else:
                os.environ[nombre] = valor


def condicion(ej):
    partes = [
        f"sin `{n}`" if v is None else f"con `{n}={v}`"
        for n, v in ej.get("entorno", {}).items()
    ]
    if not partes:
        return None
    unidas = " y ".join(
        [", ".join(partes[:-1]), partes[-1]] if len(partes) > 1 else partes
    )
    return f"Se obtiene arrancando el servicio {unidas}."


def python_de(ej):
    url = f"{BASE}{ej['ruta']}"
    if "json" in ej:
        llamada = f"httpx2.post('{url}', json={ej['json']!r})"
    else:
        llamada = f"httpx2.get('{url}')"
    return f'python -c "import httpx2; r = {llamada}; print(r.status_code, r.json())"'


def tabla_de_campos(spec, esquema, titulo):
    lineas = [titulo, "", "| Campo | Descripción |", "|-------|-------------|"]
    anidados = []
    for nombre, e in esquema["properties"].items():
        lineas.append(f"| `{nombre}` | {e.get('description', '')} |")
        ref = e.get("items", {}).get("$ref")
        if ref:
            anidados.append((nombre, esquema_de(spec, ref)))
    lineas.append("")
    for nombre, sub in anidados:
        lineas += tabla_de_campos(spec, sub, f"**Cada elemento de `{nombre}`**")
    return lineas


def fragmentos_por_documento():
    documentos = defaultdict(list)
    for id_ in fragmentos_del_corpus():
        documento, n = id_.split("#")
        documentos[documento].append(int(n))
    return {d: sorted(ns) for d, ns in sorted(documentos.items())}


def datos_extra(spec, ruta, op):
    lineas = []
    contenido = op["responses"].get("200", {}).get("content", {})
    ref = contenido.get("application/json", {}).get("schema", {}).get("$ref")
    if ref:
        lineas += tabla_de_campos(
            spec, esquema_de(spec, ref), "**Campos de la respuesta**"
        )
    if ruta.startswith("/fuentes/"):
        # Adaptado: equivale a «Pedidos que existen»; sale del corpus, no de una
        # lista escrita aparte.
        lineas += [
            "**Fragmentos que existen (corpus sintético)**",
            "",
            "| Documento | Fragmentos (`n`) |",
            "|-----------|------------------|",
        ]
        for documento, ns in fragmentos_por_documento().items():
            lineas.append(f"| `{documento}` | {ns[0]} a {ns[-1]} |")
        lineas += ["", "Cualquier otro documento o número da 404.", ""]
    return lineas


def ejecutar(cliente, ej):
    with con_entorno({**ENTORNO_BASE, **ej.get("entorno", {})}):
        r = cliente.request(ej["metodo"], ej["ruta"], json=ej.get("json"))
        return r.status_code, r.json()


def ruta_de(ejemplo_ruta):
    if ejemplo_ruta.startswith("/fuentes/"):
        return "/fuentes/{documento}/{n}"
    return ejemplo_ruta


def seccion_ejemplo(cliente, ej):
    estado, cuerpo = ejecutar(cliente, ej)
    texto = json.dumps(cuerpo, ensure_ascii=False, indent=2)
    lineas = [f"#### {ej['id']}. {ej['titulo']}", ""]
    frase = condicion(ej)
    if frase:
        lineas += [frase, ""]
    return lineas + [
        "```",
        curl(ej),
        "```",
        "",
        "En Windows PowerShell, o si prefieres Python:",
        "",
        "```",
        python_de(ej),
        "```",
        "",
        f"Respuesta: estado **{estado}**.",
        "",
        "```json",
        texto,
        "```",
        "",
    ]


def seccion_operacion(cliente, spec, metodo, ruta, op):
    titulo = f"## {metodo.upper()} {ruta}"
    lineas = [titulo, "", op["summary"] + ".", ""]
    if op.get("description"):
        lineas += [op["description"], ""]
    if op.get("parameters"):
        # Adaptado: una sola tabla con todos los parámetros de la ruta.
        lineas += [
            "**Parámetros de ruta**",
            "",
            "| Nombre | Regla | Descripción |",
            "|--------|-------|-------------|",
        ]
        for p in op["parameters"]:
            lineas.append(
                f"| `{p['name']}` | {regla(p['schema'])} | {p['description']} |"
            )
        lineas.append("")
    if "requestBody" in op:
        ref = op["requestBody"]["content"]["application/json"]
        campos = esquema_de(spec, ref["schema"]["$ref"])["properties"]
        lineas += [
            "**Cuerpo (JSON)**",
            "",
            "| Campo | Regla | Descripción |",
            "|-------|-------|-------------|",
        ]
        for nombre, e in campos.items():
            lineas.append(f"| `{nombre}` | {regla(e)} | {e['description']} |")
        lineas.append("")
    lineas += ["**Respuestas**", "", "| Estado | Significado |"]
    lineas.append("|--------|-------------|")
    for codigo, r in op["responses"].items():
        texto = CORRECTA if codigo == "200" else r["description"]
        lineas.append(f"| {codigo} | {texto} |")
    lineas += [""] + datos_extra(spec, ruta, op)
    lineas += ["**Ejemplos**", ""]
    for ej in EJEMPLOS:
        es_esta = ej["metodo"] == metodo.upper()
        if es_esta and ruta_de(ej["ruta"]) == ruta:
            lineas += seccion_ejemplo(cliente, ej)
    return lineas


def seccion_errores(spec):
    campos = esquema_de(spec, "#/components/schemas/ErrorRespuesta")
    lineas = [
        "## Formato de los errores",
        "",
        "Todos los errores tienen la misma forma y nunca repiten el valor recibido:",
        "",
        "| Campo | Descripción |",
        "|-------|-------------|",
    ]
    for nombre, e in campos["properties"].items():
        lineas.append(f"| `{nombre}` | {e['description']} |")
    return lineas + [""]


def sin_ejemplos(spec):
    cubiertas = {(ej["metodo"], ruta_de(ej["ruta"])) for ej in EJEMPLOS}
    return [
        f"{metodo.upper()} {ruta}"
        for ruta, metodos in spec["paths"].items()
        for metodo in metodos
        if (metodo.upper(), ruta) not in cubiertas
    ]


def documento():
    cliente = TestClient(app, raise_server_exceptions=False)
    spec = app.openapi()
    lineas = [
        "# Referencia de la API",
        "",
        (
            "Generado por `generar_api_md.py`: cada respuesta es la que el "
            "servicio devuelve con el modelo simulado. No se edita a mano."
        ),
        "",
        f"Dirección base: {BASE}",
        "",
    ]
    for ruta, metodos in spec["paths"].items():
        for metodo, op in metodos.items():
            lineas += seccion_operacion(cliente, spec, metodo, ruta, op)
    lineas += seccion_errores(spec)
    return "\n".join(lineas)


def main(argumentos):
    faltan = sin_ejemplos(app.openapi())
    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1
    texto = documento()
    if "--comprobar" in argumentos:
        actual = SALIDA.read_text(encoding="utf-8") if SALIDA.exists() else ""
        if actual != texto:
            print(f"{SALIDA} esta desactualizado: ejecuta python generar_api_md.py")
            return 1
        print(f"{SALIDA} esta al dia con el servicio")
        return 0
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"escrito {SALIDA}: {len(EJEMPLOS)} ejemplos ejecutados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
