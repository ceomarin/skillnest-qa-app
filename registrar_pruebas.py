"""Comprueba la cobertura de los casos y escribe `docs/registro_pruebas.md`.

Uso, desde la raíz y con el servicio arrancado:
    python registrar_pruebas.py [http://127.0.0.1:8000]

El registro se sobrescribe en cada ejecución. Termina con código 0 si todos los
casos se cumplen y con 1 si falta cobertura o algún caso falla.
"""

import json
import sys
from datetime import date
from pathlib import Path

import httpx2

from casos import CASOS, ejecutar_caso

URL_POR_OMISION = "http://127.0.0.1:8000"
RUTA = Path("docs/registro_pruebas.md")
MINIMO_VALIDOS = 3
MINIMO_INVALIDOS = 5
ESTADOS_OBLIGATORIOS = (404, 405, 422)
LARGO_CUERPO = 40
COLUMNAS = ("Caso", "Descripción", "Petición", "Esperado", "Obtenido", "Resultado")


def verificar_cobertura(casos):
    """Devuelve los mínimos que la tabla de casos no cumple."""
    errores = []
    validos = [caso for caso in casos if caso["id"].startswith("V-")]
    invalidos = [caso for caso in casos if caso["id"].startswith("I-")]
    if len(validos) < MINIMO_VALIDOS:
        errores.append(f"hay {len(validos)} casos válidos y se piden {MINIMO_VALIDOS}")
    if len(invalidos) < MINIMO_INVALIDOS:
        errores.append(
            f"hay {len(invalidos)} casos inválidos y se piden {MINIMO_INVALIDOS}"
        )
    esperados = {caso["estado"] for caso in invalidos}
    errores.extend(
        f"ningún caso inválido espera el estado {estado}"
        for estado in ESTADOS_OBLIGATORIOS
        if estado not in esperados
    )
    return errores


def describir(caso):
    """Resume la petición en una celda de la tabla."""
    cuerpo = caso.get("contenido")
    if cuerpo is None and "json" in caso:
        cuerpo = json.dumps(caso["json"], ensure_ascii=False)
    texto = f"{caso['metodo']} {caso['ruta']}"
    if cuerpo:
        corto = cuerpo if len(cuerpo) <= LARGO_CUERPO else cuerpo[:LARGO_CUERPO] + "..."
        texto += f" {corto}"
    return texto.replace("|", "/")


def registrar(base_url):
    """Ejecuta los casos y escribe el registro; devuelve (cumplidos, total)."""
    filas = []
    with httpx2.Client(base_url=base_url, timeout=10) as cliente:
        modelo = cliente.get("/salud").json()["modelo"]
        for caso in CASOS:
            ok, estado, _ = ejecutar_caso(cliente, caso)
            filas.append((caso, ok, estado))
    cumplidos = sum(1 for _, ok, _ in filas if ok)
    lineas = [
        "# Registro de pruebas de la API",
        "",
        f"- Fecha: {date.today()}",
        f"- Servicio probado: {base_url} (cliente: httpx2)",
        f"- Modelo: {modelo}",
        f"- Resultado: {cumplidos} de {len(filas)} casos cumplidos",
        "",
        "| " + " | ".join(COLUMNAS) + " |",
        "|" + "---|" * len(COLUMNAS),
    ]
    for caso, ok, estado in filas:
        veredicto = "PASA" if ok else "FALLA"
        lineas.append(
            f"| {caso['id']} | {caso['descripcion']} | {describir(caso)} "
            f"| {caso['estado']} | {estado} | {veredicto} |"
        )
    RUTA.parent.mkdir(exist_ok=True)
    RUTA.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return cumplidos, len(filas)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else URL_POR_OMISION
    errores = verificar_cobertura(CASOS)
    for error in errores:
        print("ERROR:", error)
    if errores:
        sys.exit(1)
    try:
        cumplidos, total = registrar(base)
    except httpx2.ConnectError:
        sys.exit(f"No se pudo conectar a {base}. Arranca el servicio.")
    except httpx2.HTTPError as error:
        sys.exit(f"La petición a {base} falló: {type(error).__name__}.")
    print(f"Registro escrito en {RUTA.as_posix()}: {cumplidos} de {total} casos")
    sys.exit(0 if cumplidos == total else 1)
