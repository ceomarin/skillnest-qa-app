# Ficha de Diseño Funcional

## 1. Problema de negocio

Un equipo de unos 20 QA que prueba productos web, APIs y móviles en varias células envía al automatizador unas 8 solicitudes de automatización por semana (estimación). Prácticamente todas llegan con criterios de aceptación mal definidos, pasos de prueba incompletos y sin datos de prueba. Antes de automatizar, el automatizador debe completar esa información por chat con el QA, y cada solicitud puede quedar abierta entre media jornada y una jornada completa en conversaciones que se solapan con las de otras solicitudes (estimación). Se espera que el QA detecte los criterios ambiguos, los pasos incompletos y los datos que faltan antes de enviar la solicitud, señalando al menos 8 de cada 10 de los problemas que hoy se aclaran por chat.

## 2. Requerimientos y alcance (MVP)

### Requerimientos funcionales

- RF-01: El QA envía el texto de una historia de usuario (HU) a un endpoint y recibe en JSON sus criterios de aceptación numerados (CA-n).
- RF-02: La respuesta señala cada criterio ambiguo, no medible, sin resultado verificable o con pasos incompletos, con su motivo y su severidad.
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
- **Exposición:** un servicio FastAPI con un endpoint que recibe la HU y devuelve en JSON los criterios, el diagnóstico y los casos en borrador, un endpoint para aprobar o rechazar cada caso (elegir el motivo de una lista cerrada es RF-07, deseable), un endpoint para leer el fragmento de la documentación que cita un caso y un endpoint de salud; los errores tienen siempre la forma `{codigo, mensaje}`.
- **Empaquetado:** una imagen Docker que se levanta con Docker Compose; la clave llega al arrancar desde el `.env` y nunca queda dentro de la imagen, y el índice de Chroma vive en un volumen, de modo que se crea la primera vez y en los arranques siguientes solo se completa si falta algún fragmento.

## 4. Criterios de aceptación

- CA-01 (RF-01): Al enviar al endpoint de consulta la HU "Como usuario quiero cancelar mi reserva para liberar la sala. Criterios: 1) Puedo cancelar una reserva antes de su inicio. 2) Si cancelo con menos de 24 horas de antelación, recibo 1 punto de penalización. 3) La cancelación debe ser rápida.", la respuesta es un JSON cuyo campo "criterios" tiene exactamente 3 elementos, con "id" CA-1, CA-2 y CA-3, y el "texto" de CA-2 menciona las 24 horas y 1 punto.
- CA-02 (RF-01): Al enviar al endpoint de consulta la HU "Como usuario quiero cancelar mi reserva para liberar la sala.", que no tiene criterios de aceptación, el servicio responde sin error y el campo "criterios" del JSON es una lista vacía.
- CA-03 (RF-02): Para la HU de CA-01, el campo "hallazgos" del JSON incluye un elemento con "criterio_id" CA-3, "severidad" alta, media o baja, y una "descripcion" que indica que "rápida" no se puede medir.
- CA-04 (RF-02): Para la HU de CA-01, ningún elemento de "hallazgos" tiene "criterio_id" CA-2, que ya indica un plazo de 24 horas y un resultado de 1 punto.
- CA-05 (RF-03): Para la HU de CA-01, el campo "casos" del JSON incluye, con "criterio_id" CA-2, al menos un caso de "tipo" valido, uno invalido y uno borde, y cada uno tiene una lista "pasos" con 2 o más elementos, un "resultado_esperado" no vacío y una lista "fuentes" no vacía.
- CA-06 (RF-03): Para la HU de CA-01, al menos un caso de "tipo" borde de CA-2 cancela con exactamente 24 horas de antelación, su "resultado_esperado" indica 0 puntos de penalización y sus "fuentes" incluyen "cancelacion-penalizaciones.md#0".
- CA-07 (RF-04): Para la HU de CA-01, los casos de CA-2 incluyen al menos 1 elemento en "datos_prueba", y cada elemento tiene un "origen" igual a "hu", "documentacion", "calculado" o "pendiente"; los de origen "documentacion" tienen una "fuente" no vacía.
- CA-08 (RF-04): Al enviar al endpoint de consulta la HU "Como usuario quiero cancelar mi reserva para liberar la sala. Criterios: 1) Para cancelar debo ingresar mi número de socio.", el dato del número de socio tiene "origen" "pendiente", "valor" nulo y "fuente" nula, y el campo "preguntas" del JSON incluye una sobre el número de socio.
- CA-09 (RF-06): Al enviar al endpoint de consulta la HU de CA-01, todos los elementos de "casos" tienen un "id" distinto y "estado" "borrador".
- CA-10 (RF-06): Al aprobar un caso y rechazar otro en el endpoint de decisión, la respuesta muestra el primero con "estado" "aprobado", el segundo con "rechazado" y todos los demás con "borrador".
- CA-11 (RF-06): Al enviar al endpoint de decisión una aprobación para el caso inexistente "TC-999", la respuesta es un error con los campos "codigo" y "mensaje", y ningún caso cambia de "estado".
- CA-12 (RNF-01): Al procesar las 10 HU de demostración, cada una con 1 defecto sembrado y anotado antes de ejecutar (4 criterios ambiguos, 3 pasos incompletos y 3 datos de prueba faltantes), al menos 8 defectos aparecen en "hallazgos" o en "preguntas" con el "criterio_id" donde se sembraron y mencionando el término, paso o dato defectuoso.
- CA-13 (RNF-02): Al tomar de cada una de las 10 HU de demostración el primer caso cuyas "fuentes" citan un fragmento de la documentación, en al menos 8 de esos 10 casos el fragmento citado enuncia la regla de la que se obtiene el "resultado_esperado"; una HU sin ningún caso con esa cita cuenta como fallo.
- CA-14 (RNF-03): Tras procesar las 10 HU de demostración, una comprobación por código encuentra en los registros 0 fragmentos de 20 o más caracteres seguidos del texto de cada HU y de sus casos generados, y hay al menos 1 línea de registro con el "trace_id" de cada una de las 10 HU.
- CA-15 (RNF-04): En un equipo con Docker y Git instalados y una clave de Gemini disponible, una persona ajena al proyecto, siguiendo solo el README y sin ayuda del autor, obtiene una respuesta 200 del endpoint de salud en menos de 15 minutos contados desde que ejecuta "git clone".
- CA-16 (RNF-05): Al enviar de a una las 10 HU de demostración al servicio con el modelo real, con 1 minuto de pausa entre ellas, al menos 9 devuelven un JSON con "hallazgos" y "casos" en menos de 90 segundos cada una, medidos desde el envío hasta la respuesta; una respuesta de error cuenta como fallo.

## 5. Plan de construcción por hitos

Horas disponibles: 22 h
Margen de imprevistos: 4.4 h

- H1 (3 h): Servicio FastAPI que recibe una HU y devuelve en JSON sus criterios numerados, con un endpoint de salud. Cubre: RF-01. Se comprueba con: CA-01, CA-02.
- H2 (3 h): Servicio de H1 empaquetado en una imagen Docker que se levanta con Docker Compose siguiendo el README, con la clave leída del .env. Cubre: RNF-04. Se comprueba con: CA-15.
- H3 (3 h): El servicio rechaza la HU que contiene instrucciones sospechosas, diagnostica los criterios y genera para cada uno casos válidos, inválidos y de borde con pasos, resultado esperado y la regla de la documentación que los respalda. Cubre: RF-02, RF-03. Se comprueba con: CA-03, CA-04, CA-05, CA-06.
- H4 (2 h): El servicio declara el origen de cada dato de prueba, devuelve como pregunta el que no tiene respaldo y permite aprobar o rechazar cada caso en borrador. Cubre: RF-04, RF-06. Se comprueba con: CA-07, CA-08, CA-09, CA-10, CA-11.
- H5 (6.6 h): Reserva de pruebas, documentación y defensa: el servicio procesa las 10 HU de demostración y se registran la detección, las citas, los registros y los tiempos, se repite la instalación con la imagen final y se entregan el README, la documentación de endpoints y el ensayo de la defensa. Cubre: RNF-01, RNF-02, RNF-03, RNF-04, RNF-05. Se comprueba con: CA-12, CA-13, CA-14, CA-15, CA-16.
