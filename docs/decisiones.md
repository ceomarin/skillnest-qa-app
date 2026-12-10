# Decisiones de arquitectura

Cada decisión dice qué se decidió, por qué, qué se descartó y qué cuesta. El README las resume; aquí está el detalle. Un identificador no se reutiliza: si una decisión cambia, se marca `reemplazada` y se crea otra.

## D-01 Los criterios se extraen por código, no con el modelo

- **Estado:** vigente
- **Contexto:** Los criterios CA-01 y CA-02 de la ficha exigen un resultado repetible: los mismos criterios, con los mismos ids, cada vez que se envía la misma HU. Los casos y los hallazgos se refieren a esos ids.
- **Decisión:** `extraer_criterios` en servicio/cadena.py reconoce los criterios escritos como `1) ...` después de `Criterios:`, normaliza el texto a NFC y el servicio asigna los ids `CA-n`. Una HU sin criterios devuelve listas vacías y no llama al modelo.
- **Alternativas descartadas:** Pedir al modelo que estructure la HU (el prompt `estructurar_hu` del banco): no es repetible, puede separar un criterio compuesto en dos y gasta una llamada por HU. Aceptar cualquier formato con una expresión más amplia: confunde listas que no son criterios.
- **Costo:** Solo se reconoce un formato. Con `1.` o con viñetas, la lista sale vacía sin error. Lo declara LIM-01.

## D-02 El servicio recupera por palabras, sin embeddings

- **Estado:** vigente
- **Contexto:** El servicio debe poder probarse sin red ni clave y dar el mismo resultado en cada corrida. El índice Chroma del Módulo 2 exige un embedding por consulta, es decir, una llamada a la API.
- **Decisión:** `recuperar` en servicio/cadena.py compara raíces de palabras, sin tildes, contra los 25 fragmentos de corpus/reservas, con una lista corta de sinónimos escrita a mano, y devuelve como máximo 3 fragmentos por criterio.
- **Alternativas descartadas:** Reutilizar el índice Chroma (src/indexar_corpus.py): cada HU gastaría embeddings y el índice tendría que vivir en un volumen del contenedor. Búsqueda de texto completo con una librería: agrega una dependencia y sigue sin entender el sentido.
- **Costo:** No entiende el sentido ni los sinónimos que no estén en la lista. Con pocos términos en común, un caso puede citar un fragmento que lo respalda poco (registrado en docs/bitacora_ajustes.md).

## D-03 Modelo simulado por omisión, y falla a la vista

- **Estado:** vigente
- **Contexto:** Las pruebas y la demostración no pueden depender de un servicio externo, y un modelo caído no debe ser reemplazado por otro sin que nadie lo sepa.
- **Decisión:** MODELO vale simulado por omisión. Con MODELO=real, la cadena llama a Gemini. Si el modelo pedido no está disponible, el servicio responde 503 `modelo_no_disponible`; el respaldo solo actúa con PERMITIR_RESPALDO=1, y /salud dice quién atiende.
- **Alternativas descartadas:** Caer siempre al simulado: oculta la falla y entrega casos que nadie pidió. Exigir siempre el modelo real: impide ejecutar el proyecto sin clave y hace que cada prueba gaste cuota.
- **Costo:** El simulado solo propone casos válidos, así que la demostración no muestra la calidad del modelo real. Quien pide el modelo real sin clave recibe un error en vez de casos. Lo declara LIM-02.

## D-04 Todo caso necesita una fuente que lo respalde, o se descarta entero

- **Estado:** vigente
- **Contexto:** Un resultado esperado inventado produce una prueba que pasa sin probar nada: es el riesgo central del producto. Cada caso debe poder revisarse contra la documentación que cita.
- **Decisión:** `problemas_de_respaldo` en servicio/fundamentacion.py descarta el caso sin fragmentos, el que cita una fuente que no se recuperó y el que trae en el resultado esperado una cifra que no está en el criterio ni en los fragmentos. Un criterio sin contexto no recibe casos.
- **Alternativas descartadas:** Entregar el caso con una marca de advertencia: quien aprueba puede no verla. Corregir la cita en silencio: oculta que el modelo se equivocó. Pedir al modelo que se revise a sí mismo: gasta otra llamada y no es determinista.
- **Costo:** Son reglas mecánicas: no ven una afirmación agregada sin cifras ni una cifra escrita en letras, y se pierden casos que una persona habría podido corregir. Lo declaran LIM-06 y LIM-07.

## D-05 Defensa en capas contra la inyección

- **Estado:** vigente
- **Contexto:** La HU es texto de un usuario y puede traer órdenes para el modelo. Los fragmentos del corpus también podrían traerlas si el corpus cambia.
- **Decisión:** servicio/seguridad.py rechaza con 422 `hu_rechazada` la HU con instrucciones dirigidas al servicio, antes de llamar al modelo; descarta los fragmentos con órdenes; y limpia de la salida las instrucciones internas y los secretos. Los registros guardan longitudes y el nombre de la regla, nunca el texto.
- **Alternativas descartadas:** Confiar solo en una instrucción del prompt: el modelo puede obedecer igual. Un clasificador con otro modelo: gasta una llamada por HU y su resultado no es repetible.
- **Costo:** Las reglas leen palabras. Una orden disfrazada con guiones pasa el filtro de entrada, y una regla demasiado amplia podría rechazar una HU legítima (R-05). Lo declara LIM-05.

## D-06 Un formato de caso estructurado y trazable

- **Estado:** vigente
- **Contexto:** El QA necesita saber de qué criterio sale cada caso, si es válido, inválido o de borde, y en qué documentación se apoya, para medir la cobertura y revisar cada caso.
- **Decisión:** Cada caso trae `criterio_id`, `tipo`, `titulo`, `pasos` como lista, `resultado_esperado` y `fuentes`. El servicio asigna los ids `TC-n` y el contrato (servicio/esquemas.py) rechaza un caso sin fuentes o con menos de dos pasos.
- **Alternativas descartadas:** Un caso en texto libre numerado: no se puede validar ni medir la cobertura por criterio. Incluir ya los datos de prueba con su origen: no cabía en las horas de esta versión.
- **Costo:** El caso todavía no trae datos de prueba ni preguntas para quien escribió la HU. Lo declara LIM-03.

## D-07 Los casos nacen en borrador y una persona decide

- **Estado:** vigente
- **Contexto:** Un caso aprobado es el que se ejecuta y se automatiza. Aprobar uno erróneo produce pruebas que pasan sin probar nada, así que la decisión es de una persona.
- **Decisión:** El contrato fija `estado: borrador` en todo caso que devuelve el servicio; ninguno sale aprobado. La aprobación con pausa y reanudación (`interrupt` y `Command`) está construida en src/grafo_supervision.py desde el Módulo 2.
- **Alternativas descartadas:** Devolver los casos como listos para ejecutar: traslada al usuario el riesgo de un caso inventado. Aprobar en forma automática los que pasan la fundamentación: las reglas tienen límites conocidos (LIM-06 y LIM-07).
- **Costo:** El servicio todavía no tiene un endpoint para aprobar o rechazar un caso: la decisión ocurre fuera de él. Lo declara LIM-04.

## D-08 Personalización por recuperación (RAG), no por fine-tuning

- **Estado:** vigente
- **Contexto:** Las reglas del sistema bajo prueba cambian con cada sprint y son distintas en cada producto. No hay presupuesto para entrenar y hay 12 ejemplos etiquetados, no 200.
- **Decisión:** El conocimiento del producto entra por los fragmentos recuperados del corpus, que se citan en cada caso. El modelo no se entrena. El puntaje está en decision_personalizacion.md: RAG 5, PEFT 1 y fine-tuning completo 0.
- **Alternativas descartadas:** PEFT: con 12 ejemplos no hay con qué entrenar y no hay presupuesto para entrenamientos. Fine-tuning completo: exige al menos 200 ejemplos de calidad, presupuesto y volver a entrenar cada vez que cambian las reglas.
- **Costo:** La calidad de los casos depende de lo que trae la recuperación y de que el corpus esté al día, y cada HU lleva el contexto en el prompt, con más tokens por llamada.
