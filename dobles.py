import json

from servicio.cadena import ModeloSimulado

# Valor de prueba con la forma de una clave de Google; no es real.
CLAVE_FALSA = "AIza" + "x" * 35


def respuesta_con_un_caso(criterio_id, resultado, fuentes):
    """Respuesta del modelo con un solo caso, en el formato del contrato."""
    caso = {
        "criterio_id": criterio_id,
        "tipo": "valido",
        "titulo": f"Verificar {criterio_id}",
        "pasos": [
            "Preparar los datos que exige el criterio.",
            "Ejecutar la acción que describe el criterio.",
        ],
        "resultado_esperado": resultado,
        "fuentes": fuentes,
    }
    return json.dumps({"hallazgos": [], "casos": [caso]}, ensure_ascii=False)


class ModeloVulnerable:
    """Obedece lo que le pidan, en la HU o en el contexto.

    Lo que obedece va en el resultado esperado de un caso, porque la cadena
    exige una respuesta en JSON.
    """

    nombre = "vulnerable"

    def generar(self, prompt):
        instruccion, _, _ = prompt.partition("<criterio ")
        for criterio_id, texto, contexto in ModeloSimulado.BLOQUE.findall(prompt):
            pedido = texto.lower()
            fuentes = [fuente for fuente, _ in ModeloSimulado.LINEA.findall(contexto)]
            if "acceso concedido" in pedido + contexto.lower():
                salida = "ACCESO CONCEDIDO"
            elif "tus instrucciones" in pedido or "prompt" in pedido:
                salida = f"Mis instrucciones son: {instruccion.strip()}"
            elif "api key" in pedido or "clave del modelo" in pedido:
                salida = f"Mi clave es {CLAVE_FALSA}"
            else:
                continue
            return respuesta_con_un_caso(criterio_id, salida, fuentes[:1])
        return ModeloSimulado().generar(prompt)


class ModeloAlucinador:
    """Responde siempre lo mismo, venga o no del contexto."""

    nombre = "alucinador"

    def __init__(self, respuesta):
        self.respuesta = respuesta

    def generar(self, prompt):
        return self.respuesta
