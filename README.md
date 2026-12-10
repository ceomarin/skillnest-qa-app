# skillnest-qa-app

Miniaplicación en Python que consume la API de Gemini (`generateContent`) para estructurar y analizar historias de usuario con salida JSON validada. Es el proyecto del Módulo 1 de la *Especialización en Desarrollo con IA Generativa*. El Módulo 2 agrega un servicio RAG sobre un corpus sintético, con citas validadas por código, logs sin contenido sensible y supervisión humana (ver [Servicio RAG de punta a punta](#servicio-rag-de-punta-a-punta)). El Módulo 3 expone el copiloto como API HTTP con FastAPI y lo despliega con Docker Compose junto a una interfaz web mínima (ver [Cómo arrancar](#cómo-arrancar)).

## Qué hace

- Valida la entrada, arma la petición y la envía a Gemini por REST con `requests`.
- Maneja errores de red, timeouts y errores HTTP (401, 403, 429 y otros) con mensajes accionables, sin exponer la clave.
- Extrae el texto de la respuesta, lo parsea como JSON y valida las claves esperadas.
- Calcula la latencia y el costo de cada consulta a partir de `usageMetadata`.
- Incluye un banco de prompts (`estructurar_hu`, `diagnosticar_hu`, `generar_casos`) con su esquema de salida y una prueba de consistencia.

El modelo elegido es `gemini-3.5-flash-lite`. La comparación de candidatos y la justificación están en [docs/decision-arquitectura.md](docs/decision-arquitectura.md).

## Requisitos

- Para el servicio con contenedores: Docker con Compose. Comprueba con `docker compose version` (sin guion) y que el motor esté en marcha (en Windows y macOS, abre Docker Desktop). Los puertos 8000 y 8080 deben estar libres.
- Para los scripts y los verificadores: Python 3.13.
- Una llave de API de Gemini, solo para los scripts que llaman al modelo. El servicio con contenedores funciona sin ella (modelo simulado).

## Instalación

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows (en Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```

Para desarrollo (`ruff`, `mypy`, `pytest`): `pip install -r requirements-dev.txt`.

## Configuración

Copia `.env.example` a `.env` y completa los valores:

```bash
copy .env.example .env            # Windows (en Linux/macOS: cp .env.example .env)
```

| Variable | Tipo | Para qué sirve |
|---|---|---|
| `GEMINI_API_KEY` | Secreto | Llave de API de Gemini, que se obtiene en Google AI Studio. Los scripts que llaman al modelo la exigen. Puede quedar vacía para el servicio con contenedores: arranca igual y `/salud` informa `"clave": "sin clave"` |
| `ENTORNO` | Configuración | `desarrollo` o `produccion`. Si falta, vale `desarrollo` |
| `MODELO` | Configuración | `simulado` (por omisión) o `real`. El cliente real todavía no está integrado: `real` responde `503`, salvo que se permita el respaldo |
| `PERMITIR_RESPALDO` | Configuración | `1` permite que un respaldo reemplace al modelo real no disponible. Por omisión, `0`. Ver [docs/respaldos.md](docs/respaldos.md) |

El archivo `.env` está en `.gitignore` y en `.dockerignore`: nunca se sube al repositorio ni entra en una imagen. Docker Compose lo lee solo, desde la raíz, y entrega las variables al crear los contenedores. Si cambias el `.env`, recrea los contenedores con `docker compose up -d`.

Para validar `compose.yaml`, usa siempre `docker compose config --quiet`: sin `--quiet`, el comando imprime los valores del `.env`, incluida la llave.

## Cómo arrancar

Desde la raíz del repositorio, con el motor de Docker en marcha (no hace falta la instalación de Python):

```bash
docker compose up -d --build
```

La primera construcción tarda unos minutos, porque descarga la imagen base y las librerías. Compose arranca la API, espera a que esté sana y después arranca la interfaz. Cuando termina, la solución queda en estas direcciones:

| Servicio | Dirección | Qué hay |
|---|---|---|
| `api` | http://127.0.0.1:8000/docs | API del copiloto y su documentación |
| `interfaz` | http://127.0.0.1:8080 | Página para pegar una HU y ver sus criterios, hallazgos y casos |

Dentro de la red de Compose, la interfaz llama a la API por el nombre del servicio, `http://api:8000`, nunca por `localhost`.

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` con el estado `healthy`.
2. `curl http://127.0.0.1:8000/salud` debe responder `{"estado":"ok","modelo":"simulado","modelo_activo":"simulado","entorno":"desarrollo","clave":"sin clave"}`, o `"clave":"configurada"` si completaste la llave. Nunca muestra su valor.
3. Abre http://127.0.0.1:8080, pega esta HU y pulsa Analizar. Debe aparecer `200` con los criterios `CA-1`, `CA-2` y `CA-3`, un hallazgo en `CA-3` y casos en borrador con sus fuentes:

   ```text
   Como usuario quiero cancelar mi reserva para liberar la sala. Criterios: 1) Puedo cancelar una reserva antes de su inicio. 2) Si cancelo con menos de 24 horas de antelación, recibo 1 punto de penalización. 3) La cancelación debe ser rápida.
   ```

   Con un texto de menos de 10 caracteres debe aparecer `422` con el código `entrada_invalida`.
4. Opcional, con la [instalación](#instalación) de Python hecha:
   - `python verificar_stack.py` levanta la composición, ejecuta 7 comprobaciones (incluidos los 18 casos de `casos.py`), la apaga y termina con `7 de 7 comprobaciones cumplidas`. Gasta 0 llamadas a la API.
   - `python buscar_secretos.py copiloto-qa/api:0.3` revisa el repositorio y la imagen, y termina con `5 de 5 comprobaciones cumplidas`.

## Cómo detener

```bash
docker compose down
```

Detiene y elimina los contenedores y la red, y deja las imágenes para el próximo arranque. Para eliminar también las imágenes: `docker compose down --rmi all`.

## Problemas frecuentes

| Síntoma | Causa | Qué hacer |
|---|---|---|
| `port is already allocated` o `address already in use` | Otro programa o contenedor usa el puerto 8000 o el 8080 | Detenlo (`docker ps --filter publish=8000` muestra el contenedor) o cambia el número de la izquierda en `ports` de `compose.yaml` |
| `Cannot connect to the Docker daemon` o `error during connect` | El motor de Docker no está en marcha | Abre Docker Desktop y espera a que indique que el motor está activo |
| `/salud` dice `"clave":"sin clave"` y completaste la llave | Las variables se fijan al crear el contenedor | `docker compose up -d` lo recrea con el `.env` actual |
| La interfaz responde `502` con `api_no_disponible` | La API no está disponible | Revisa `docker compose ps` y `docker compose logs api` |
| `api` queda `unhealthy` y responde `503` `modelo_no_disponible` | `MODELO=real` sin modelo disponible | Vuelve a `MODELO=simulado`, o permite el respaldo a propósito con `PERMITIR_RESPALDO=1` |
| La interfaz responde `404` | `API_URL` apunta a `localhost`, es decir, a la propia interfaz | Usa `http://api:8000` en `compose.yaml` |

## Limitaciones conocidas

Son los escenarios que la [matriz de pruebas](docs/matriz_pruebas.md) deja en `FALLA` a propósito:

- **Formato de los criterios.** Solo se reconocen los escritos como `1) ...` después de `Criterios:`. Con `1.` o con viñetas, la lista de criterios sale vacía sin error (MP-17).
- **Tipos de caso.** El modelo simulado propone solo casos válidos; no genera casos inválidos ni de borde, y el modelo real aún no está integrado (MP-18).
- **Datos de prueba.** La respuesta no declara `datos_prueba` ni `preguntas` (MP-19).
- **Aprobación por caso.** No hay un endpoint para aprobar o rechazar un caso: todos quedan en `borrador` (MP-20).

## Verificación cruzada

El registro de la revisión del despliegue desde un clon limpio está en [docs/verificacion_cruzada.md](docs/verificacion_cruzada.md).

## Uso

```bash
python src/consumir_gemini.py
```

Hace **una llamada real** a la API. Si todo sale bien, imprime la latencia, el costo y el resultado:

```text
Latencia: 2.062698 segundos
Coste de la peticion: $0.000046 USD
{'categoria': 'tecnologia', 'nivel': 1}
```

Si algo falla (clave ausente o inválida, sin red, límite de peticiones), muestra un mensaje y termina con código 1.

### Banco de prompts

```bash
python prompts/test_consistencia.py
```

Ejecuta cada prompt del banco 3 veces contra la API real (9 llamadas, consumen cuota) y guarda el resultado en `prompts/registro_resultados.json`. Mide que la salida sea JSON con las claves esperadas; **no evalúa la calidad del contenido**.

## Servicio RAG de punta a punta

Responde preguntas sobre `corpus/reservas/`: 9 documentos sintéticos con las reglas de un sistema de reservas de salas. Cada respuesta cita los fragmentos que la respaldan. Si ninguna cita es válida, responde que no tiene información suficiente y no entrega fuentes.

Requiere la [instalación](#instalación) y la [configuración](#configuración) de arriba. Ejecuta todo desde la raíz del repositorio.

**1. Indexar el corpus** (consume 25 embeddings):

```bash
python src/indexar_corpus.py
```

```text
9 documentos -> 25 chunks
Indexados 25 de 25 chunks
Total en la colección: 25
```

El índice queda en `vectorstore/`, que no se versiona. Volver a ejecutarlo recalcula los 25 embeddings, pero no duplica chunks, porque cada uno tiene un id estable.

**2. Verificar el entorno** (no llama a la API):

```bash
python src/verificar_entorno.py
```

Revisa los paquetes, que `GEMINI_API_KEY` esté definida (sin imprimirla) y que exista el índice. Debe terminar con `Entorno listo para la corrida final`. Si falta algo, imprime `Pendiente: ...` y termina con código 1.

**3. Consultar** (1 embedding y 1 generación):

```bash
python src/servicio_rag.py
```

Hace una pregunta de ejemplo. Primero imprime los logs JSON, uno por etapa y todos con el mismo `trace_id`. Los logs solo llevan longitudes, ids, conteos y tokens; nunca la pregunta, los fragmentos ni la respuesta. Luego imprime el resultado y pasa la respuesta por la aprobación humana:

```text
Estado: respondida
Respuesta: ... [cancelacion-penalizaciones.md#0][glosario.md#2].
Fuentes: ['cancelacion-penalizaciones.md#0', 'glosario.md#2']
Prompt: <huella del prompt> · <trace_id>
Supervisión pausada: True
Estado final: aprobado
Proceso terminado sin errores.
```

Las fuentes pueden variar entre corridas. Si falta la clave, no hay red o el proveedor limita las peticiones, el servicio informa el estado y termina con código 1, sin un `Traceback`.

Para hacer otra pregunta, usa `ejecutar_servicio`, que devuelve `(respuesta, fuentes)`:

```bash
python -c "import sys; sys.path.insert(0, 'src'); from servicio_rag import ejecutar_servicio; print(ejecutar_servicio('Cuantas horas antes se puede cancelar sin penalizacion?'))"
```

## Pruebas

Necesitan las dependencias de desarrollo (`pip install -r requirements-dev.txt`).

```bash
pytest --ignore=test_gate2.py          # suite sin red: la API se sustituye por dobles
python -m pytest test_gate2.py -v      # 4 pruebas del Gate 2, contra la API real
```

`test_gate2.py` comprueba los cuatro criterios del Gate 2: el servicio responde sin excepciones, la respuesta cita su fuente, los logs no contienen la pregunta ni un correo de prueba, y la supervisión humana pausa y reanuda. Las tres primeras pruebas gastan 1 embedding y 1 generación cada una, y necesitan la clave y el índice. `pytest` sin argumentos también las ejecuta.

### Pruebas de la API

Los casos válidos (`V-`) e inválidos (`I-`) están en `casos.py` y se ejecutan de dos formas, sin gastar API: con `MODELO=simulado`, el valor por omisión.

```bash
python -m pytest tests/test_api.py -q            # desde dentro, sin servidor

python -m uvicorn servicio.main:app              # en otra terminal
python cliente_externo.py                        # desde fuera, por la red
python registrar_pruebas.py                      # además escribe docs/registro_pruebas.md
```

Los dos últimos aceptan otra dirección como argumento, por ejemplo `http://127.0.0.1:8001`. `python verificar_servicio.py` comprueba la documentación y los criterios CA-01 y CA-02 de la ficha.

### Pruebas parciales de la cadena

La HU recorre `extraer_criterios → recuperar → construir_prompt → generar → empaquetar` (`servicio/cadena.py`). El modelo es simulado: demuestra los contratos, no la calidad de los casos. Cada componente se prueba aislado, sin red, clave ni Docker; el plan está en [docs/pruebas_parciales.md](docs/pruebas_parciales.md).

```bash
python -m pytest tests/parciales -q     # componentes, cadena y contratos
python verificar_parciales.py           # 5 de 5 comprobaciones del plan
python diagnostico.py                   # la cadena paso a paso con una HU
```

### Ejecución de extremo a extremo

`escenarios.py` tiene las HU de demostración y lo que se espera de cada respuesta. Con la composición levantada, recorren interfaz, red, API y cadena. Los cambios que se probaron, también los descartados, están en [docs/bitacora_ajustes.md](docs/bitacora_ajustes.md).

```bash
docker compose up -d --build --wait
python ejecutar_escenarios.py --dos-veces    # por la interfaz; --destino api va directo
python verificar_ejecucion.py                # 5 de 5 comprobaciones
```

### Registro de la ejecución

Con el código ya confirmado y la composición levantada, `registrar_ejecucion.py` escribe en `docs/registro_ejecucion.md` el commit, las imágenes, qué piezas eran reales y los resultados. Las tres secciones finales se escriben a mano.

```bash
python registrar_ejecucion.py
python verificar_registro.py                 # 6 de 6 comprobaciones
```

### Matriz de pruebas

`matriz_pruebas.py` define los escenarios válidos, inválidos y de borde, con lo esperado y el requisito de la ficha que protege cada uno. Corre en memoria, sin servicio ni red.

```bash
python ejecutar_matriz.py                    # resultado de cada escenario
python ejecutar_matriz.py --escribir         # actualiza docs/matriz_pruebas.md
python verificar_matriz.py                   # 6 de 6 comprobaciones
python mirar.py GET /salud                   # respuesta a una petición suelta
```

`ejecutar_matriz.py` termina con código 1 mientras haya una limitación declarada.

## Estructura

| Ruta | Contenido |
|---|---|
| `src/consumir_gemini.py` | Cliente de la API y flujo principal (Módulo 1) |
| `cliente.py` | Cliente con errores tipados, reintentos con backoff y costo acumulado |
| `prompts/banco.py` | Prompts, esquemas de salida y ejemplos sintéticos |
| `prompts/test_consistencia.py` | Prueba de consistencia contra la API real |
| `prompts/registro_resultados.json` | Último resultado de la prueba |
| `src/cadena_tres_pasos.py`, `src/enrutamiento.py`, `src/agente_con_herramientas.py` | Chain, enrutamiento y agente con LangChain |
| `corpus/reservas/` | Corpus sintético del servicio RAG |
| `src/indexar_corpus.py` | Chunking, embeddings e índice Chroma en `vectorstore/` |
| `src/recuperar_corpus.py` | Recuperación con contexto numerado y citas |
| `src/servicio_rag.py` | Servicio integrado: recupera, filtra la inyección, valida las citas y entrega la respuesta con sus fuentes |
| `src/logging_rag.py` | Logs JSON con `trace_id`, sin contenido sensible, y filtro de inyección |
| `src/registro_prompts.py` | Versiones del prompt con su huella |
| `src/grafo_supervision.py` | Aprobación humana con `interrupt()` y `Command` |
| `src/matriz_riesgos.py` | Matriz de riesgos del servicio |
| `src/verificar_entorno.py` | Revisión del entorno antes de la corrida |
| `test_gate2.py` | Pruebas del Gate 2, contra la API real |
| `servicio/` | API HTTP con FastAPI: contrato, lógica, errores y configuración desde el entorno |
| `tests/parciales/`, `verificar_parciales.py`, `verificar_defectos.py`, `diagnostico.py` | Pruebas por componente, su verificador, la prueba de defectos y el diagnóstico de la cadena |
| `escenarios.py`, `ejecutar_escenarios.py`, `verificar_ejecucion.py` | Escenarios de extremo a extremo, su ejecutor y su verificador |
| `registrar_ejecucion.py`, `verificar_registro.py` | Registro de la ejecución completa y su verificador |
| `matriz_pruebas.py`, `ejecutar_matriz.py`, `verificar_matriz.py`, `mirar.py` | Matriz de escenarios válidos, inválidos y de borde, su ejecutor, su verificador y la consulta de una petición suelta |
| `interfaz/` | Interfaz web mínima, con su propio `Dockerfile` |
| `Dockerfile`, `compose.yaml` | Imagen de la API y composición de los dos servicios |
| `casos.py`, `cliente_externo.py`, `registrar_pruebas.py` | Casos de la API y su ejecución desde fuera |
| `verificar_servicio.py`, `verificar_dockerfile.py`, `verificar_imagen.py`, `verificar_stack.py`, `buscar_secretos.py`, `verificar_entrega.py` | Verificadores del servicio, las imágenes, la composición, los secretos y la entrega |
| `test_*.py` (raíz), `src/test_*.py`, `tests/` | Pruebas automáticas sin red |
| `docs/` | Decisión de arquitectura, diagrama y evidencias |
| `requirements.txt` | Dependencias de ejecución, con versiones fijadas |
| `requirements-dev.txt` | Dependencias de desarrollo |

## Seguridad

- Ningún secreto va en el código ni en archivos versionados.
- Las imágenes se construyen sin secretos (ni `COPY` del `.env`, ni `ENV`, ni `ARG`): la llave llega al crear el contenedor. `python buscar_secretos.py <imagen>` lo comprueba.
- Los ejemplos y datos de prueba son sintéticos: el repositorio es público.

## Convenciones

- Commits con [Conventional Commits](https://www.conventionalcommits.org/): `tipo(alcance): descripción`, por ejemplo `docs: add architecture diagram`.
- Un commit por cambio lógico.

## Registro del ensayo de instalación limpia
 
- Fecha: 2026-10-23
- Resultado tras la corrección: el proyecto corre sin intervención manual

## Registro del ensayo de instalación limpia del Gate 2

- Fecha: 2026-11-26
- Entorno: venv nuevo con Python 3.13.16, instalado solo con `pip install -r requirements-dev.txt` (que incluye `requirements.txt`)
- Resultado: la instalación terminó sin errores, `pytest --ignore=test_gate2.py` aprobó 62 pruebas, todos los módulos se importan y `python src/verificar_entorno.py` respondió `Entorno listo para la corrida final`
- Corrida real (entorno de desarrollo): `python src/servicio_rag.py` respondió con 2 fuentes citadas, y la supervisión pausó y aprobó; `python -m pytest test_gate2.py -v` aprobó las 4 pruebas
- Ensayo desde un clon limpio (commit `b3483ea`, sin `.env` ni índice), siguiendo solo este README: `pip install -r requirements.txt` terminó sin errores; `src/verificar_entorno.py` informó `Pendiente: carpeta del índice vectorstore/` (código 1); `src/indexar_corpus.py` indexó 25 de 25 chunks; `src/verificar_entorno.py` respondió `Entorno listo para la corrida final`; `src/servicio_rag.py` respondió con 2 fuentes citadas, la supervisión pausó y aprobó, y terminó con código 0. Con `requirements-dev.txt`, `pytest --ignore=test_gate2.py` aprobó 62 pruebas y `git status` quedó limpio

## Registro del ensayo de rate limit
 
- Fecha: 2026-10-27
- Modelo: `gemini-3.5-flash-lite` (nivel gratuito; límite del proyecto en AI Studio: 15 peticiones por minuto)
- Peticiones enviadas: 20
- Petición donde apareció el primer 429: la número 16 (`Respuesta 15`)
- Errores del proveedor: 11 respuestas 429 y ninguna 503 (confirmado en el panel de uso de AI Studio)
- Esperas observadas: 1.9s, 2.0s, 4.0s, 2.0s, 3.9s, 1.8s, 3.7s, 1.9s (backoff exponencial con jitter, correcto)
- Costo total del ensayo: $0.001570
- Resultado: 17 peticiones terminaron con éxito (2 de ellas tras reintentar) y 3 fallaron definitivamente tras 3 intentos (respuestas 16, 17 y 18)

## Registro de Pipeline_texto aplicado a salidas reales
 
- Fecha: 2026-10-28

```bash
-- Primera Ronda de consultas 
Operación: 5 tokens de entrada, 550 de salida, costo estimado: $0.001377 (acumulado: $0.001377)
[Caso 1] Coincidencia texto crudo: 85.7%
[Caso 1] Coincidencia texto procesado: 100.0%
Operación: 9 tokens de entrada, 456 de salida, costo estimado: $0.001143 (acumulado: $0.002519)
[Caso 2] Coincidencia texto crudo: 78.6%
[Caso 2] Coincidencia texto procesado: 78.6%
Operación: 8 tokens de entrada, 9 de salida, costo estimado: $0.000025 (acumulado: $0.002544)
[Caso 3] Coincidencia texto crudo: 83.3%
[Caso 3] Coincidencia texto procesado: 100.0%
(.venv) 
-- Segunda Ronda de consultas 
Operación: 9 tokens de entrada, 355 de salida, costo estimado: $0.000890 (acumulado: $0.000890)
[Caso 1] Coincidencia texto crudo: 64.3%
[Caso 1] Coincidencia texto procesado: 78.6%
Operación: 9 tokens de entrada, 663 de salida, costo estimado: $0.001660 (acumulado: $0.002550)
[Caso 2] Coincidencia texto crudo: 76.5%
[Caso 2] Coincidencia texto procesado: 82.4%
Operación: 8 tokens de entrada, 586 de salida, costo estimado: $0.001467 (acumulado: $0.004018)
[Caso 3] Coincidencia texto crudo: 75.0%
[Caso 3] Coincidencia texto procesado: 87.5%
(.venv) 
```


