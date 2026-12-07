
import re
import subprocess
import sys
from pathlib import Path

CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")
NOMBRE = r"(?<![A-Z0-9_])[A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*"
NOMBRE_SECRETO = re.compile(NOMBRE)
# El valor debe parecer un valor y no una referencia: se descartan los que
# empiezan por $ o llevan llaves, como ${GEMINI_API_KEY}.
VALOR = r"([^\s\"'${}][^\s\"'${}]{5,})"
ASIGNACION = re.compile(NOMBRE + r"\s*[:=]\s*" + VALOR)
ASIGNACION_PY = re.compile(NOMBRE + r"\s*[:=]\s*[\"']" + VALOR + r"[\"']")
# Variables de la imagen base que tienen nombre de secreto y no lo son.
# GPG_KEY: huella pública con la que la imagen oficial de Python verifica su
# descarga; la declara `python:3.13-slim`, no el Dockerfile del proyecto.
NOMBRES_PUBLICOS = {"GPG_KEY"}


def ocultar(valor):
    """Deja visibles los tres primeros caracteres."""
    return valor[:3] + "***"


def archivos():
    """Archivos que ve git, sin el .env."""
    _, listado = git("ls-files", "--cached", "--others", "--exclude-standard")
    for nombre in sorted(set(listado.splitlines())):
        ruta = Path(nombre)
        if ruta.name == ".env" or not ruta.is_file():
            continue
        yield ruta


def buscar_en_archivos():
    hallazgos = []
    for ruta in archivos():
        texto = ruta.read_text(encoding="utf-8", errors="ignore")
        for n, linea in enumerate(texto.splitlines(), start=1):
            for m in CLAVE_GOOGLE.finditer(linea):
                hallazgos.append(f"{ruta}:{n} {ocultar(m.group())}")
            regla = ASIGNACION_PY if ruta.suffix == ".py" else ASIGNACION
            for m in regla.finditer(linea):
                valor = ocultar(m.group(1))
                hallazgos.append(f"{ruta}:{n} valor {valor}")
    return hallazgos


def correr(*comando):
    # utf-8 explícito: en Windows, `text=True` decodifica con cp1252 y falla.
    r = subprocess.run(
        comando,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return r.returncode, r.stdout.strip()


def git(*args):
    return correr("git", *args)


def archivos_limpios():
    hallazgos = buscar_en_archivos()
    if hallazgos:
        return False, f"{len(hallazgos)} hallazgos: {hallazgos[:3]}"
    return True, "ningun valor con forma de secreto"


def env_ignorado():
    codigo, _ = git("check-ignore", "-q", ".env")
    if codigo == 0:
        return True, ".env figura en .gitignore"
    return False, ".env no figura en .gitignore"


def env_no_versionado():
    _, listado = git("ls-files", ".env")
    if listado == "":
        return True, "git no sigue el archivo .env"
    return False, "git sigue el archivo .env"


def ejemplo_sin_valores():
    ruta = Path(".env.example")
    if not ruta.exists():
        return False, "no existe .env.example"
    con_valor = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        nombre, _, valor = linea.partition("=")
        if NOMBRE_SECRETO.search(nombre) and valor.strip():
            con_valor.append(nombre)
    if con_valor:
        return False, f"secretos con valor: {con_valor}"
    return True, ".env.example existe y no trae secretos"


def imagen_limpia():
    if len(sys.argv) < 2:
        return True, "sin imagen indicada: no se reviso"
    imagen = sys.argv[1]
    codigo, entorno = docker_salida(
        "image", "inspect", "-f", "{{range .Config.Env}}{{println .}}{{end}}", imagen
    )
    if codigo != 0:
        return False, f"no existe la imagen {imagen}"
    _, historial = docker_salida(
        "history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen
    )
    sospechosos = []
    for linea in (entorno + "\n" + historial).splitlines():
        m = ASIGNACION.search(linea)
        if m and NOMBRE_SECRETO.match(m.group(0)).group() not in NOMBRES_PUBLICOS:
            sospechosos.append(ocultar(m.group(1)))
    if sospechosos:
        return False, f"{imagen} guarda {len(sospechosos)} valores"
    return True, f"{imagen} no guarda valores de secretos"


def docker_salida(*args):
    return correr("docker", *args)


COMPROBACIONES = [
    ("SEC-1", "archivos sin secretos", archivos_limpios),
    ("SEC-2", ".env ignorado por git", env_ignorado),
    ("SEC-3", ".env fuera del repositorio", env_no_versionado),
    ("SEC-4", ".env.example sin secretos", ejemplo_sin_valores),
    ("SEC-5", "imagen sin secretos", imagen_limpia),
]


def ejecutar():
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        ok, evidencia = prueba()
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
