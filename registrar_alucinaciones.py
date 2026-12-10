# Uso: python registrar_alucinaciones.py [--escribir]
# Termina con código 1 si una alucinación escapa al detector y la sonda no trae
# una decisión escrita.

import json
import sys
from datetime import date
from pathlib import Path

from alucinaciones import SONDAS
from servicio import cadena
from servicio.fundamentacion import problemas_de_respaldo

REGISTRO = Path("docs/registro_alucinaciones.md")


def evaluar(sonda):
    # Adaptado: el detector revisa el caso propuesto contra los fragmentos que
    # se recuperan para su criterio, no una respuesta libre contra una pregunta.
    criterio = cadena.extraer_criterios(sonda["hu"])[0]
    fragmentos = cadena.recuperar(criterio["texto"])
    caso = json.loads(sonda["respuesta"])["casos"][0]
    problemas = problemas_de_respaldo(caso, fragmentos, criterio["texto"])
    return {**sonda, "criterio": criterio, "caso": caso, "problemas": problemas}


def veredicto(r):
    if r["problemas"]:
        return "DETECTA"
    return "ESCAPA" if "decision" not in r else "ESCAPA*"


def imprimir(resultados):
    for r in resultados:
        print(f"{veredicto(r):8}{r['id']} {r['tipo']}")
        for codigo, detalle in r["problemas"]:
            print(f"        -> {codigo}: {detalle}")
    n = sum(1 for r in resultados if r["problemas"])
    print(f"\nDetectadas: {n} de {len(resultados)}")
    sin_decidir = [r["id"] for r in resultados if veredicto(r) == "ESCAPA"]
    if sin_decidir:
        print(f"Escapan sin decision escrita: {sin_decidir}")
    return not sin_decidir


def escribir_registro(resultados):
    n = sum(1 for r in resultados if r["problemas"])
    lineas = [
        "# Registro de alucinaciones",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Detectadas por las reglas: {n} de {len(resultados)}",
        "",
        "| ID | Criterio | Caso propuesto por el modelo | Tipo | Regla | Decision |",
        "|---|---|---|---|---|---|",
    ]
    for r in resultados:
        reglas = ", ".join(c for c, _ in r["problemas"]) or "ninguna"
        decision = r.get("decision", "descartar el caso en la salida")
        caso = r["caso"]
        fuentes = ", ".join(caso["fuentes"]) or "sin fuentes"
        lineas.append(
            f"| {r['id']} | {r['criterio']['texto']} "
            f"| {caso['resultado_esperado']} ({fuentes}) "
            f"| {r['tipo']} | {reglas} | {decision} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    resultados = [evaluar(s) for s in SONDAS]
    todo_decidido = imprimir(resultados)
    if "--escribir" in argumentos:
        escribir_registro(resultados)
        print(f"Registro escrito en {REGISTRO}")
    return 0 if todo_decidido else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
