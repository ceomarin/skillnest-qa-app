import json
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

from servicio import fundamentacion, seguridad
from servicio.contratos import (
    CriterioExtraido,
    Fragmento,
    RespuestaModelo,
    exigir,
    exigir_json,
)

# Único punto donde el servicio agrega `src/` a la ruta de importación.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from indexar_corpus import cargar_documentos, dividir_documentos, generar_ids
from logging_rag import _datos, logger

MARCADOR_CRITERIOS = re.compile(
    r"criterios(?:\s+de\s+aceptaci[oó]n)?\s*:", re.IGNORECASE
)
NUMERACION = re.compile(r"(?:^|\s)\d+\)\s+")

# Recuperación por palabras: determinista y sin API.
LARGO_RAIZ = 5
MINIMO_COINCIDENCIAS = 2
MAX_FRAGMENTOS = 3
# Palabras que no distinguen un fragmento de otro. «reserva» está en casi todos.
# Como texto es más fácil de leer y de ampliar.
_VACIAS = (
    "como cuando debe deben desde donde esta este hasta para pero puede pueden "
    "puedo quiero sobre solo tiene todo toda todos todas reserva reservas "
    "reservar sistema usuario recibir recibe recibo"
)
PALABRAS_VACIAS = frozenset(_VACIAS.split())
# Raíz de la HU -> raíz que usa la documentación.
SINONIMOS = {"anula": "cance", "anulo": "cance", "antic": "antel"}

INSTRUCCION = (
    "Analiza cada criterio usando todo el contexto que trae. Señala los términos que no se "
    "pueden medir y propone casos de prueba. Si el contexto no alcanza, no "
    "propongas casos."
)
SIN_INFORMACION = '{"hallazgos": [], "casos": []}'
TERMINOS_VAGOS = ("rapid", "facil", "adecuad", "intuitiv", "amigable", "optim")


def normalizar(texto):
    """Minúsculas y sin tildes, para comparar palabras."""
    descompuesto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in descompuesto if unicodedata.category(c) != "Mn")


def raices(texto):
    """Raíces significativas del texto: palabras de 4 letras o más.

    Se quita la «s» final para que el singular y el plural coincidan.
    """
    return {
        palabra.removesuffix("s")[:LARGO_RAIZ]
        for palabra in re.findall(r"[a-z]{4,}", normalizar(texto))
        if palabra not in PALABRAS_VACIAS
    }


def extraer_criterios(hu):
    """Separa los criterios numerados `1) ...` que siguen a `Criterios:`."""
    # NFC: una tilde escrita como signo suelto queda igual que la letra con tilde.
    hu = unicodedata.normalize("NFC", hu)
    partes = MARCADOR_CRITERIOS.split(hu, maxsplit=1)
    if len(partes) < 2:
        return []
    # Lo que precede al primer número no es un criterio.
    _, *trozos = NUMERACION.split(partes[1])
    textos = [trozo.strip() for trozo in trozos if trozo.strip()]
    return [{"id": f"CA-{n}", "texto": texto} for n, texto in enumerate(textos, 1)]


@lru_cache(maxsize=1)
def fragmentos_del_corpus():
    """Texto de cada fragmento por id, con la misma división que usa el índice."""
    chunks = dividir_documentos(cargar_documentos())
    return {
        id_: chunk.page_content
        for id_, chunk in zip(generar_ids(chunks), chunks, strict=True)
    }


def recuperar(texto):
    """Fragmentos de la documentación que comparten palabras con el texto."""
    # Los sinónimos amplían la consulta, sin quitar la palabra original.
    consulta = raices(texto)
    consulta |= {SINONIMOS[raiz] for raiz in consulta if raiz in SINONIMOS}
    puntajes = [
        (len(consulta & raices(contenido)), id_, contenido)
        for id_, contenido in fragmentos_del_corpus().items()
    ]
    mejores = sorted(
        (p for p in puntajes if p[0] >= MINIMO_COINCIDENCIAS),
        key=lambda p: (-p[0], p[1]),
    )[:MAX_FRAGMENTOS]
    return [{"fuente": id_, "texto": contenido} for _, id_, contenido in mejores]


def construir_prompt(criterios, contextos):
    """Arma el texto que recibe el modelo: cada criterio con su contexto."""
    bloques = []
    for criterio in criterios:
        lineas = "".join(
            f"- [{f['fuente']}] {' '.join(f['texto'].split())}\n"
            for f in contextos[criterio["id"]]
        )
        bloques.append(
            f'<criterio id="{criterio["id"]}">\n'
            f"Texto: {' '.join(criterio['texto'].split())}\n"
            f"Contexto:\n{lineas}"
            "</criterio>"
        )
    return "\n".join([INSTRUCCION, *bloques])


class ModeloSimulado:
    """Hace de modelo sin red ni clave, con reglas fijas.

    Señala los términos vagos de cada criterio y propone un caso válido a partir
    del primer fragmento de su contexto, o de todos si la instrucción pide
    «todo el contexto».
    """

    nombre = "simulado"
    BLOQUE = re.compile(
        r'<criterio id="([^"]+)">\nTexto: (.*?)\nContexto:\n(.*?)</criterio>',
        re.DOTALL,
    )
    LINEA = re.compile(r"^- \[([^\]]+)\] (.*)$", re.MULTILINE)

    def generar(self, prompt):
        hallazgos, casos = [], []
        instruccion, _, _ = prompt.partition("<criterio ")
        limite = None if "todo el contexto" in instruccion else 1
        for criterio_id, texto, contexto in self.BLOQUE.findall(prompt):
            hallazgos += self._hallazgos(criterio_id, texto)
            usados = self.LINEA.findall(contexto)[:limite]
            if usados:
                casos.append(self._caso(criterio_id, usados))
        return json.dumps({"hallazgos": hallazgos, "casos": casos}, ensure_ascii=False)

    def _hallazgos(self, criterio_id, texto):
        for palabra in re.findall(r"\w+", texto):
            if normalizar(palabra).startswith(TERMINOS_VAGOS):
                return [
                    {
                        "criterio_id": criterio_id,
                        "severidad": "media",
                        "descripcion": f"«{palabra}» no se puede medir.",
                    }
                ]
        return []

    def _caso(self, criterio_id, usados):
        return {
            "criterio_id": criterio_id,
            "tipo": "valido",
            "titulo": f"Verificar {criterio_id}",
            "pasos": [
                f"Preparar los datos que exige {criterio_id}.",
                f"Ejecutar la acción que describe {criterio_id}.",
            ],
            "resultado_esperado": "Se cumple lo documentado: "
            + " ".join(contenido for _, contenido in usados),
            "fuentes": [fuente for fuente, _ in usados],
        }


def empaquetar(respuesta, criterios, contextos):
    """Convierte la respuesta del modelo en el resultado del servicio.

    El código asigna `TC-n` y el estado, y valida las citas: una fuente que no
    se recuperó para ese criterio se quita, y un caso sin fuentes se descarta.
    """
    datos = json.loads(respuesta)
    ids = {criterio["id"] for criterio in criterios}
    casos = []
    for propuesto in datos["casos"]:
        if propuesto["criterio_id"] not in ids:
            continue
        recuperadas = {f["fuente"] for f in contextos[propuesto["criterio_id"]]}
        fuentes = []
        for fuente in propuesto["fuentes"]:
            if fuente in recuperadas and fuente not in fuentes:
                fuentes.append(fuente)
        if fuentes:
            casos.append(
                {
                    **propuesto,
                    "id": f"TC-{len(casos) + 1}",
                    "fuentes": fuentes,
                    "estado": "borrador",
                }
            )
    hallazgos = [h for h in datos["hallazgos"] if h["criterio_id"] in ids]
    return {"criterios": criterios, "hallazgos": hallazgos, "casos": casos}


def sin_fragmentos_sospechosos(fragmentos):
    """Descarta los fragmentos que traen órdenes como datos."""
    limpios = []
    for f in fragmentos:
        regla = seguridad.detectar_inyeccion(f["texto"])
        if regla:
            logger.warning(
                "fragmento descartado",
                extra=_datos(
                    evento="fragmento_descartado", fuente=f["fuente"], regla=regla
                ),
            )
        else:
            limpios.append(f)
    return limpios


def fundamentar(respuesta, criterios, contextos):
    """Quita los casos que los fragmentos de su criterio no respaldan."""
    datos = json.loads(respuesta)
    textos = {criterio["id"]: criterio["texto"] for criterio in criterios}
    casos = []
    for caso in datos["casos"]:
        criterio_id = caso["criterio_id"]
        if criterio_id not in textos:
            continue
        problemas = fundamentacion.problemas_de_respaldo(
            caso, contextos[criterio_id], textos[criterio_id]
        )
        if problemas:
            # Solo los códigos de las reglas, nunca el texto del caso.
            logger.warning(
                "caso sin respaldo",
                extra=_datos(
                    evento="caso_sin_respaldo",
                    criterio_id=criterio_id,
                    codigos=sorted({codigo for codigo, _ in problemas}),
                ),
            )
        else:
            casos.append(caso)
    return json.dumps({**datos, "casos": casos}, ensure_ascii=False)


def ejecutar(hu, modelo=None):
    """Une los componentes y exige el contrato en cada frontera."""
    regla = seguridad.detectar_inyeccion(hu)
    if regla:
        logger.warning(
            "hu rechazada",
            extra=_datos(evento="hu_rechazada", regla=regla, hu_len=len(hu)),
        )
        raise seguridad.EntradaRechazada(regla)
    criterios = extraer_criterios(hu)
    exigir(list[CriterioExtraido], criterios, "extraer_criterios")
    # Sin criterios no hay nada que preguntarle al modelo.
    if not criterios:
        return {"criterios": [], "hallazgos": [], "casos": []}
    contextos = {}
    for criterio in criterios:
        fragmentos = recuperar(criterio["texto"])
        # El contrato se exige antes de que el filtro lea los fragmentos.
        exigir(list[Fragmento], fragmentos, "recuperar")
        contextos[criterio["id"]] = sin_fragmentos_sospechosos(fragmentos)
    prompt = construir_prompt(criterios, contextos)
    exigir(str, prompt, "construir_prompt")
    modelo = modelo or ModeloSimulado()
    respuesta = modelo.generar(prompt)
    exigir(str, respuesta, "generar")
    internos = [INSTRUCCION, getattr(modelo, "instruccion", "")]
    respuesta = seguridad.limpiar_salida(respuesta, [i for i in internos if i])
    exigir_json(RespuestaModelo, respuesta, "generar")
    respuesta = fundamentar(respuesta, criterios, contextos)
    return empaquetar(respuesta, criterios, contextos)
