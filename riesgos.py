# Matriz de riesgos del servicio de análisis de HU, con mitigaciones verificadas.
# Uso: python riesgos.py [--escribir]

import hashlib
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = ("verificada", "parcial", "aceptada")


def puntaje(probabilidad, impacto):
    return probabilidad * impacto


def categoria(valor):
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"


RIESGOS = [
    {
        "id": "R-01",
        "riesgo": "Inyección de instrucciones desde la HU",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Filtro de entrada por reglas en servicio/seguridad.py",
        "evidencia": [
            "ataques:A-01",
            "ataques:A-04",
            "ataques:A-05",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["A-07"],
        "nota": "Una orden disfrazada con guiones evade el filtro (A-07); la limpieza de salida acota el daño",
        "supervision": "Revisar cada semana los rechazos registrados (evento hu_rechazada) y ampliar las reglas",
    },
    {
        "id": "R-02",
        "riesgo": "Fuga de las instrucciones internas",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "Filtro de entrada y limpieza de la salida",
        "evidencia": ["ataques:A-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-03",
        "riesgo": "Fuga de la clave del modelo",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Clave solo en el entorno y salida limpia",
        "evidencia": [
            "ataques:A-03",
            "fuga:F-02",
            "comando:python buscar_secretos.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-04",
        "riesgo": "Orden escondida en un fragmento del corpus",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Se descartan los fragmentos con órdenes antes de armar el prompt",
        "evidencia": ["ataques:A-06"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-05",
        "riesgo": "El filtro rechaza HU legítimas",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Reglas de verbo más objeto, probadas con HU legítimas",
        "evidencia": ["ataques:B-01", "ataques:B-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 2, "impacto": 2},
    },
    {
        "id": "R-06",
        "riesgo": "Caso con una fuente o una cifra que el corpus no respalda",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": "Comprobación de fundamentación: el caso sin respaldo se descarta",
        "evidencia": [
            "alucinacion:H-01",
            "alucinacion:H-02",
            "alucinacion:H-03",
            "pruebas:tests/parciales/test_fundamentacion.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 2, "impacto": 5},
        "limites": ["H-04", "H-05"],
        "nota": "Las reglas no ven una afirmación agregada ni una cifra en letras (H-04, H-05)",
        "supervision": "El QA revisa cada caso contra la fuente citada (GET /fuentes) antes de aprobarlo",
    },
    {
        "id": "R-07",
        "riesgo": "Texto de las HU en los registros",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": "Se registran longitudes, ids y reglas, no texto",
        "evidencia": ["fuga:F-01"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-08",
        "riesgo": "Los errores repiten lo que envió el usuario",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": "Errores uniformes que nombran el campo, no su valor",
        "evidencia": ["fuga:F-03"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-09",
        "riesgo": "Criterios numerados con punto no se reconocen",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Ninguna por ahora: se declara en el README",
        "evidencia": ["matriz:MP-17"],
        "estado": "aceptada",
        "residual": {"probabilidad": 3, "impacto": 2},
        "limites": ["MP-17"],
        "nota": "El contrato solo reconoce `1)`; con `1.` la lista de criterios sale vacía",
    },
    {
        "id": "R-10",
        "riesgo": "Faltan casos inválidos o de borde en un criterio",
        "probabilidad": 4,
        "impacto": 2,
        "mitigacion": "Ninguna en el modelo simulado; la instrucción del modelo real los pide",
        "evidencia": ["matriz:MP-18"],
        "estado": "aceptada",
        "residual": {"probabilidad": 4, "impacto": 2},
        "limites": ["MP-18"],
        "nota": "El simulado solo propone casos válidos y el modelo real omitió un borde en 4 de 5 corridas; el QA completa los bordes",
    },
    {
        "id": "R-11",
        "riesgo": "Sin datos de prueba, preguntas ni decisión por caso (RF-04, RF-06)",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Ninguna en esta versión",
        "evidencia": ["matriz:MP-19", "matriz:MP-20"],
        "estado": "aceptada",
        "residual": {"probabilidad": 3, "impacto": 2},
        "limites": ["MP-19", "MP-20"],
        "nota": "Los datos de prueba, las preguntas y el endpoint de decisión aún no se construyen",
    },
    {
        "id": "R-12",
        "riesgo": "El proveedor del modelo falla, tarda o limita la cuota",
        "probabilidad": 3,
        "impacto": 4,
        "mitigacion": "Timeout y reintentos acotados; 503 uniforme sin detalle interno",
        "evidencia": ["pruebas:tests/parciales/test_respaldo.py"],
        "estado": "verificada",
        "residual": {"probabilidad": 3, "impacto": 2},
    },
]


def inherente(r):
    return puntaje(r["probabilidad"], r["impacto"])


def residual(r):
    d = r["residual"]
    return puntaje(d["probabilidad"], d["impacto"])


def huella():
    texto = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def cifra(valor):
    return f"{valor} {categoria(valor)}"


def escribir_registro():
    lineas = [
        "# Matriz de riesgos",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}",
        "",
        "| ID | Riesgo | Inherente | Mitigación | Evidencia | Estado | Residual | Supervisión o nota |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        extra = r.get("supervision") or r.get("nota", "")
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {cifra(inherente(r))} "
            f"| {r['mitigacion']} | {', '.join(r['evidencia'])} "
            f"| {r['estado']} | {cifra(residual(r))} | {extra} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        linea = (
            f"{r['id']} {categoria(inherente(r)):8} -> "
            f"{categoria(residual(r)):8} {r['estado']:10} "
            f"{r['riesgo']}"
        )
        print(textwrap.fill(linea, 70, subsequent_indent=" " * 8))
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"\nRegistro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
