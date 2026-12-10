import re

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(r"[\w\-]+\.(?:pdf|docx?|txt|md)(?:#\d+)?", re.IGNORECASE)
IDENTIFICADORES = re.compile(r"\b(?:CA|TC)-\d+\b")


def problemas_de_respaldo(caso, fragmentos, criterio=""):
    """Devuelve (código, detalle) por cada problema del caso; vacía si cuadra.

    Son reglas mecánicas: ven cifras en dígitos, fuentes que no se recuperaron
    y casos sin ningún fragmento. No ven una afirmación agregada sin cifras ni
    una cifra escrita con letras.

    `fragmentos` son los recuperados para el criterio del caso, y el texto del
    criterio también cuenta como respaldo. Las cifras se buscan solo en el
    resultado esperado: los pasos traen datos de prueba elegidos, no
    afirmaciones sobre el sistema.
    """
    problemas = []
    if not fragmentos:
        problemas.append(("sin_respaldo", "propone un caso sin ningun fragmento"))
    recuperadas = {f["fuente"] for f in fragmentos}
    documentos = {fuente.split("#")[0] for fuente in recuperadas}
    resultado = caso["resultado_esperado"]
    citadas = [*caso["fuentes"], *DOCUMENTOS.findall(resultado)]
    for fuente in dict.fromkeys(citadas):
        if fuente not in recuperadas and fuente not in documentos:
            problemas.append(("fuente_inventada", f"{fuente} no se recupero"))
    apoyo = " ".join([criterio, *(f["texto"] for f in fragmentos)])
    cifras_apoyo = set(CIFRAS.findall(apoyo))
    sin_nombres = IDENTIFICADORES.sub("", DOCUMENTOS.sub("", resultado))
    for cifra in dict.fromkeys(CIFRAS.findall(sin_nombres)):
        if cifra not in cifras_apoyo:
            problemas.append(("cifra_inventada", f"{cifra} no esta en el apoyo"))
    return problemas
