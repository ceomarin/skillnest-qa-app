import json
import os
import socket
import subprocess
import sys
import tempfile
import textwrap
import time
import urllib.request
from pathlib import Path

from verificar_readme import README, cuerpo_de

WINDOWS = os.name == "nt"
PUERTO = 8000
# Adaptado: el servicio analiza HU, no responde preguntas sobre un manual. Es la
# HU de CA-01 de la ficha; cada caso que proponga debe citar una fuente.
HU = (
    "Como usuario quiero cancelar mi reserva para liberar la sala. Criterios: "
    "1) Puedo cancelar una reserva antes de su inicio. "
    "2) Si cancelo con menos de 24 horas de antelación, recibo 1 punto de "
    "penalización. "
    "3) La cancelación debe ser rápida."
)
CRITERIOS = ["CA-1", "CA-2", "CA-3"]
# Adaptado: la primera importación de un clon recién instalado compila todo;
# se espera hasta 60 s en vez de 20.
ESPERA_SALUD = 120
# Adaptado: el README dice cómo arranca por omisión; una variable que quedó
# exportada en la terminal no debe cambiar lo que se prueba.
VARIABLES_PROPIAS = ("MODELO", "PERMITIR_RESPALDO", "GEMINI_API_KEY", "PRUEBAS_API")


def lineas_de_codigo(texto, clave, contiene=None):
    cuerpo = cuerpo_de(texto, clave)
    for bloque in cuerpo.split("```")[1::2]:
        lineas = [x.strip() for x in bloque.splitlines()[1:]]
        lineas = [x for x in lineas if x and not x.startswith("#")]
        if contiene is None or any(contiene in x for x in lineas):
            return lineas
    return []


def ejecutar(orden, carpeta, entorno):
    r = subprocess.run(
        orden,
        check=False,
        shell=True,
        cwd=carpeta,
        env=entorno,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    texto = r.stdout + r.stderr
    salida = [x for x in texto.splitlines() if x.strip()]
    return r.returncode, (salida[-1][:110] if salida else "")


def carpeta_scripts(venv):
    return venv / ("Scripts" if WINDOWS else "bin")


def detener(proceso):
    if WINDOWS:
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proceso.pid)],
            check=False,
            capture_output=True,
        )
    else:
        proceso.terminate()
    proceso.wait()


def puerto_libre():
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", PUERTO)) != 0


def pedir(ruta, cuerpo=None):
    datos = json.dumps(cuerpo).encode() if cuerpo else None
    peticion = urllib.request.Request(
        f"http://127.0.0.1:{PUERTO}{ruta}",
        data=datos,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(peticion, timeout=5) as r:
        return json.load(r)


def esperar_salud():
    for _ in range(ESPERA_SALUD):
        try:
            return pedir("/salud")
        except OSError:
            time.sleep(0.5)
    return None


def paso(resultados, id_, nombre, ok, evidencia):
    resultados.append((id_, nombre, ok, evidencia))
    marca = "PASA " if ok else "FALLA"
    linea = f"{marca} {id_} {nombre} -> {evidencia}"
    print(textwrap.fill(linea, 70, subsequent_indent="      "))
    return ok


def analisis_respaldado(respuesta):
    ids = [c["id"] for c in respuesta.get("criterios", [])]
    casos = respuesta.get("casos", [])
    sin_fuente = [c["id"] for c in casos if not c.get("fuentes")]
    ok = ids == CRITERIOS and bool(casos) and not sin_fuente
    evidencia = f"criterios {ids}; {len(casos)} casos"
    if sin_fuente:
        evidencia += f", sin fuente: {sin_fuente}"
    elif casos:
        evidencia += ", todos con fuente"
    return ok, evidencia


def recorrido(resultados):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        clon = Path(tmp) / "proyecto"
        r = subprocess.run(
            ["git", "clone", "--quiet", ".", str(clon)],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        archivos = subprocess.run(
            ["git", "ls-files"],
            check=False,
            cwd=clon,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        ).stdout.split()
        if not paso(
            resultados,
            "FRIO-1",
            "clon limpio",
            r.returncode == 0 and bool(archivos),
            f"{len(archivos)} archivos llegan desde git",
        ):
            return
        texto = (clon / README).read_text(encoding="utf-8")
        entorno = dict(os.environ)
        scripts = carpeta_scripts(clon / ".venv")
        entorno["PATH"] = f"{scripts}{os.pathsep}" + entorno["PATH"]
        entorno.pop("PYTHONPATH", None)
        entorno.pop("VIRTUAL_ENV", None)
        for nombre in VARIABLES_PROPIAS:
            entorno.pop(nombre, None)
        entorno["PYTHONUTF8"] = "1"
        pasos = [
            x
            for x in lineas_de_codigo(texto, "instalacion")
            if not x.startswith(("source", ".venv\\"))
        ]
        if not pasos:
            paso(
                resultados,
                "FRIO-2",
                "instalacion",
                False,
                "el README no trae comandos de instalacion",
            )
            return
        for orden in pasos:
            codigo, ultima = ejecutar(orden, clon, entorno)
            if codigo != 0:
                paso(
                    resultados,
                    "FRIO-2",
                    "instalacion",
                    False,
                    f"{orden!r} termina con {codigo}: {ultima}",
                )
                return
        paso(
            resultados,
            "FRIO-2",
            "instalacion",
            True,
            f"{len(pasos)} comandos del README terminaron bien",
        )

        prueba = "python -m pytest -q"
        codigo, ultima = ejecutar(prueba, clon, entorno)
        paso(resultados, "FRIO-3", "pruebas", codigo == 0, ultima)
        arranque = lineas_de_codigo(texto, "arrancar", "uvicorn")
        if not arranque:
            paso(
                resultados,
                "FRIO-4",
                "arranque",
                False,
                "el README no dice como arrancar sin Docker",
            )
            return
        if not puerto_libre():
            paso(
                resultados,
                "FRIO-4",
                "arranque",
                False,
                f"el puerto {PUERTO} esta ocupado; detiene lo que lo usa",
            )
            return
        orden = arranque[0] if WINDOWS else "exec " + arranque[0]
        servidor = subprocess.Popen(
            orden,
            shell=True,
            cwd=clon,
            env=entorno,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            salud = esperar_salud()
            paso(
                resultados,
                "FRIO-4",
                "arranque",
                salud is not None,
                f"/salud responde {salud}"
                if salud
                else f"el servicio no respondio en {ESPERA_SALUD // 2} segundos",
            )
            if salud:
                # Adaptado: la consulta del curso es POST /hus con la HU de CA-01.
                ok, evidencia = analisis_respaldado(pedir("/hus", {"hu": HU}))
                paso(resultados, "FRIO-5", "consulta", ok, evidencia)
        finally:
            detener(servidor)


def main():
    resultados = []
    recorrido(resultados)
    cumplidas = sum(ok for _, _, ok, _ in resultados)
    print(f"\n{cumplidas} de {len(resultados)} pasos cumplidos")
    return 0 if all(ok for _, _, ok, _ in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
