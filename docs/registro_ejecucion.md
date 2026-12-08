# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-08 00:23:52 |
| Commit del código | 6acab5c (sin cambios) |
| Python | 3.13.16 |
| Imágenes | copiloto-qa/api:0.3 (healthy), copiloto-qa/interfaz:0.1 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor copiloto-qa/interfaz |
| API | real | contenedor copiloto-qa/api |
| Recuperación | simulado | palabras sobre el corpus, sin embeddings ni Chroma |
| Documentación | simulado | corpus sintético de corpus/reservas |
| Modelo | respaldo | ModeloRespaldo, porque el modelo real no está listo |

## Resultados

- Escenarios: 15 de 15 cumplidos (por la interfaz).
- Pruebas automáticas: 144 pasan, 0 fallan.
- Ajustes: 6 iteraciones, 4 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | compuesta | pasa |
| E-06 | compuesta | pasa |
| E-07 | fuera de alcance | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | sin mezcla | pasa |
| E-10 | variante | pasa |
| E-11 | variante | pasa |
| E-12 | error esperado | pasa |
| E-13 | error esperado | pasa |
| E-14 | control | pasa |
| E-15 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

La línea de base fue de 8 de 13 escenarios: la recuperación traía el fragmento correcto, pero el caso usaba solo el primero, y bastaban dos palabras genéricas para citar una regla ajena. Al usar todo el contexto, un caso puede citar fragmentos que lo respaldan poco. Sin PERMITIR_RESPALDO, la API queda unhealthy y responde 503.

## Qué no se probó

El modelo real. Esta ejecución corrió con el respaldo del modelo (ModeloRespaldo), porque el cliente de Gemini todavía no está integrado: los escenarios demuestran el recorrido y los contratos, no la calidad de los hallazgos ni de los casos. La recuperación es por palabras, sin embeddings. Tampoco se probó con varios usuarios a la vez.

## Siguiente paso

Integrar el cliente de Gemini en la cadena, poner CLIENTE_INTEGRADO en True y repetir los escenarios sin PERMITIR_RESPALDO, con controles nuevos.
