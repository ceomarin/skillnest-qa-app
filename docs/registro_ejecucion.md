# Registro de ejecución

<!-- AUTO:INICIO -->
<!-- AUTO:FIN -->

## Qué se observó

La línea de base fue de 8 de 13 escenarios: la recuperación traía el fragmento correcto, pero el caso usaba solo el primero, y bastaban dos palabras genéricas para citar una regla ajena. Al usar todo el contexto, un caso puede citar fragmentos que lo respaldan poco. Sin PERMITIR_RESPALDO, la API queda unhealthy y responde 503.

## Qué no se probó

El modelo real. Esta ejecución corrió con el respaldo del modelo (ModeloRespaldo), porque el cliente de Gemini todavía no está integrado: los escenarios demuestran el recorrido y los contratos, no la calidad de los hallazgos ni de los casos. La recuperación es por palabras, sin embeddings. Tampoco se probó con varios usuarios a la vez.

## Siguiente paso

Integrar el cliente de Gemini en la cadena, poner CLIENTE_INTEGRADO en True y repetir los escenarios sin PERMITIR_RESPALDO, con controles nuevos.
