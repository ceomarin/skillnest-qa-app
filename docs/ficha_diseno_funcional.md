# Ficha de Diseño Funcional

## 1. Problema de negocio

Un equipo de unos 20 QA que prueba productos web, APIs y móviles en varias células envía al automatizador unas 8 solicitudes de automatización por semana (estimación). Prácticamente todas llegan con criterios de aceptación mal definidos, pasos de prueba incompletos y sin datos de prueba. Antes de automatizar, el automatizador debe completar esa información por chat con el QA, y cada solicitud puede tomar entre media jornada y una jornada completa de conversaciones (estimación). Se espera que el QA detecte los criterios ambiguos, los pasos incompletos y los datos que faltan antes de enviar la solicitud, señalando al menos 8 de cada 10 de los problemas que hoy se aclaran por chat.

## 2. Requerimientos y alcance (MVP)

### Requerimientos funcionales

- RF-01: El QA envía el texto de una historia de usuario (HU) a un endpoint y recibe en JSON sus criterios de aceptación numerados (CA-n).
- RF-02: La respuesta señala cada criterio ambiguo, no medible o sin resultado verificable, con su motivo y su severidad.
- RF-03: Para cada criterio, la respuesta incluye casos válidos, inválidos y de borde, con pasos ordenados, resultado esperado y la fuente que los respalda.
- RF-04: Cada dato de prueba declara su origen (HU, documentación o cálculo); el que no tiene respaldo se marca `pendiente` y se devuelve como pregunta.
- RF-05: Un criterio sin respaldo en la HU ni en la documentación no genera casos y se devuelve como pregunta.
- RF-06: El QA aprueba o rechaza cada caso en borrador, y ningún caso queda como definitivo sin aprobación.
- RF-07: Al rechazar un caso, el QA elige un motivo de una lista cerrada y el rechazo se conserva.
- RF-08: Ejecutar automáticamente los casos aprobados contra la aplicación bajo prueba.
- RF-09: Generar el código de automatización (Playwright o Selenium) de los casos aprobados.
- RF-10: Publicar los casos aprobados en Jira o Xray.
- RF-11: Interfaz web con inicio de sesión e historial de HU procesadas.
- RF-12: Página web simple donde el QA pega la HU y aprueba o rechaza los casos.

### Requerimientos no funcionales

- RNF-01: En un conjunto de 10 HU de demostración, cada una con un defecto sembrado conocido (4 criterios ambiguos, 3 pasos incompletos y 3 datos de prueba faltantes), el diagnóstico señala al menos 8 de los 10 defectos.
- RNF-02: Al revisar 10 casos generados a partir de las HU de demostración, en al menos 8 la regla citada respalda el resultado esperado del caso.
- RNF-03: En los registros generados al procesar las 10 HU de demostración, ninguna línea contiene un fragmento de 20 o más caracteres seguidos del texto de la HU ni de los casos generados; solo aparecen longitudes, conteos, identificadores y huellas.
- RNF-04: Una persona que no participó en el proyecto, siguiendo solo el README, levanta el servicio desde cero en un contenedor y obtiene respuesta del endpoint de salud en menos de 15 minutos, sin pedir ayuda al autor.
- RNF-05: Al procesar las 10 HU de demostración de a una, con 1 minuto de pausa entre ellas, al menos 9 entregan el diagnóstico y los casos en menos de 90 segundos (umbral provisional, se confirma con la primera medición).

### Alcance

Imprescindible: RF-01, RF-02, RF-03, RF-04, RF-06
Deseable: RF-05 (el diagnóstico y los datos `pendiente` ya exponen buena parte de ese hueco), RF-07 (mide la calidad, pero el problema se resuelve sin él), RF-12 (el endpoint de consulta basta para usar el servicio)
Fuera de alcance: RF-08 (requiere una aplicación real; el producto de demostración es ficticio), RF-09 (no cabe en el tiempo del programa; es la evolución futura del producto), RF-10 (requiere sistemas reales de la empresa), RF-11 (el programa no incluye una unidad de frontend completo)

Todos los requerimientos se construyen y se prueban con datos simulados: la documentación del producto de demostración (`corpus/reservas/`, reservas de salas de un centro ficticio) y HU escritas para la demostración.

## 3. Arquitectura de la solución

Diagrama: docs/diagrama_arquitectura_producto.png

![Diagrama de arquitectura del producto](diagrama_arquitectura_producto.png)

- **Modelo:** Gemini mediante API (`gemini-3.5-flash-lite` para generar y `gemini-embedding-001` para los embeddings), con la clave `GEMINI_API_KEY` en el archivo `.env`, fuera del repositorio.
- **Vector store:** Chroma persistido en la carpeta `vectorstore/`, con la documentación del producto de demostración (`corpus/reservas/`) dividida en fragmentos con identificador estable (`<archivo>#<n>`), que es el que citan los casos.
- **Orquestación:** LangChain encadena el filtro de inyección sobre la HU, la estructura y el diagnóstico de los criterios, la búsqueda de reglas en Chroma y la generación de casos. Luego el código valida las citas y marca como `pendiente` todo dato sin respaldo, y LangGraph pausa el flujo hasta que el QA aprueba o rechaza cada caso.
- **Exposición:** un servicio FastAPI con un endpoint que recibe la HU y devuelve en JSON los criterios, el diagnóstico y los casos en borrador, un endpoint para aprobar o rechazar cada caso con su motivo y un endpoint de salud; los errores tienen siempre la forma `{codigo, mensaje}`.
- **Empaquetado:** una imagen Docker que se levanta con Docker Compose; la clave llega al arrancar desde el `.env` y nunca queda dentro de la imagen, y el índice de Chroma vive en un volumen, de modo que se crea la primera vez y en los arranques siguientes solo se completa si falta algún fragmento.

## 4. Criterios de aceptación
[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]
