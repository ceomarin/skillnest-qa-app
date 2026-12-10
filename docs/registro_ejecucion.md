# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-10 23:51:28 |
| Commit del código | 21603e4 (sin cambios) |
| Python | 3.13.16 |
| Imágenes | copiloto-qa/api:0.3 (healthy), copiloto-qa/interfaz:0.1 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor copiloto-qa/interfaz |
| API | real | contenedor copiloto-qa/api |
| Recuperación | simulado | palabras sobre el corpus, sin embeddings ni Chroma |
| Documentación | simulado | corpus sintético de corpus/reservas |
| Modelo | simulado | ModeloSimulado, sin red ni clave |

## Resultados

- Escenarios: 15 de 15 cumplidos (por la interfaz).
- Pruebas automáticas: 227 pasan, 0 fallan.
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

La línea de base fue de 8 de 13 escenarios: la recuperación traía el fragmento correcto, pero el caso usaba solo el primero, y bastaban dos palabras genéricas para citar una regla ajena. Al usar todo el contexto, un caso puede citar fragmentos que lo respaldan poco. Con MODELO=real y sin clave, la API queda sin modelo y responde 503.

## Qué no se probó

El modelo real. Esta ejecución corrió con el modelo simulado, sin red ni clave: los escenarios demuestran el recorrido y los contratos, no la calidad de los hallazgos ni de los casos. Las corridas con Gemini del 2026-12-09 se hicieron aparte, y en 4 de 5 faltó el caso de borde de CA-06. La recuperación es por palabras, sin embeddings. Tampoco se probó con varios usuarios a la vez.

## Siguiente paso

Probar con el modelo real la instrucción que pide dos casos de borde por límite numérico (CA-06), que está escrita y sin probar.
