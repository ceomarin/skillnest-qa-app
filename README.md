# skillnest-qa-app

Copiloto de QA: recibe una historia de usuario (HU) con sus criterios de aceptación y devuelve los criterios numerados, los hallazgos que dificultan probarlos y casos de prueba en borrador, cada uno con la fuente de la documentación que lo respalda. La documentación es un corpus sintético con las reglas de un sistema de reservas de salas (`corpus/reservas/`). Es el proyecto de la *Especialización en Desarrollo con IA Generativa*.

El servicio tiene tres operaciones. Están documentadas con ejemplos ejecutados en [docs/api.md](docs/api.md) y en http://127.0.0.1:8000/docs cuando el servicio está arriba:

- `GET /salud`: dice si el servicio está listo, qué modelo atiende y si hay clave, nunca cuál.
- `POST /hus`: recibe `{"hu": "..."}` y devuelve `criterios`, `hallazgos` y `casos`.
- `GET /fuentes/{documento}/{n}`: devuelve el fragmento que cita un caso, por ejemplo `/fuentes/cancelacion-penalizaciones.md/0`.

Los módulos 1 y 2 del curso (cliente REST de Gemini, cadenas con LangChain, agente y servicio RAG con índice Chroma) siguen en el repositorio. Su uso y sus registros están en [docs/gate2.md](docs/gate2.md).

## Requisitos

- Docker con Compose, para arrancar la solución completa. Comprueba con `docker compose version` (sin guion) y que el motor esté en marcha (en Windows y macOS, abre Docker Desktop). Los puertos 8000 y 8080 deben estar libres.
- Python 3.13, para las pruebas, los verificadores y arrancar sin Docker.
- Una clave de API de Gemini, solo para `MODELO=real` y para los scripts de [docs/gate2.md](docs/gate2.md). El servicio arranca y responde sin ella.

## Instalación

Solo hace falta para ejecutar las pruebas y los verificadores, o para arrancar el servicio sin Docker. Desde la raíz del repositorio:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

En Windows, la activación es `.venv\Scripts\activate`.

`requirements-dev.txt` incluye `requirements.txt` (lo que usa el servicio) y agrega pytest, ruff y mypy. Con `requirements.txt` solo, las pruebas no se pueden ejecutar.

## Configuración

1. Copia el archivo de ejemplo: `cp .env.example .env` (en PowerShell, `copy .env.example .env`).
2. Completa los valores en `.env`. El archivo nunca se sube al repositorio ni entra en una imagen.

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Puede quedar vacía: el servicio arranca con el modelo simulado y `/salud` dice `"clave":"sin clave"`.
- `ENTORNO` (configuración): `desarrollo` o `produccion`. Por omisión, `desarrollo`.
- `MODELO` (configuración): `simulado` (por omisión) o `real`. Con `real`, cada HU con criterios hace una llamada a Gemini y gasta cuota; sin clave, el servicio responde 503 `modelo_no_disponible`.
- `PERMITIR_RESPALDO` (configuración): `1` permite que el modelo de respaldo reemplace al real si este no está disponible. Por omisión, `0`: el servicio falla a la vista con 503. Ver [docs/respaldos.md](docs/respaldos.md).

Docker Compose lee el `.env` de la raíz y entrega las variables al crear los contenedores. Si cambias el `.env`, recréalos con `docker compose up -d`. Para validar `compose.yaml`, usa `docker compose config --quiet`: sin `--quiet`, el comando imprime los valores del `.env`, incluida la clave.

## Cómo arrancar

Con Docker, desde la raíz del repositorio (no hace falta la instalación de Python):

```bash
docker compose up -d --build
```

La primera construcción tarda unos minutos, porque descarga la imagen base y las librerías. Compose arranca la API, espera a que esté sana y después arranca la interfaz:

| Servicio | Dirección | Qué hay |
|---|---|---|
| `api` | http://127.0.0.1:8000/docs | API del copiloto y su documentación |
| `interfaz` | http://127.0.0.1:8080 | Página para pegar una HU y ver sus criterios, hallazgos y casos |

Dentro de la red de Compose, la interfaz llama a la API por el nombre del servicio, `http://api:8000`, nunca por `localhost`.

Sin Docker, con la [instalación](#instalación) hecha y el entorno activado:

```bash
python -m uvicorn servicio.main:app
```

La API queda en http://127.0.0.1:8000, sin la interfaz.

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` con el estado `healthy`.
2. `curl http://127.0.0.1:8000/salud` debe responder `{"estado":"ok","modelo":"simulado","modelo_activo":"simulado","entorno":"desarrollo","clave":"sin clave"}`, o `"clave":"configurada"` si completaste la clave. Es el estado correcto: el modelo simulado atiende a propósito (D-03), y la respuesta nunca muestra el valor de la clave.
3. Abre http://127.0.0.1:8080, pega esta HU y pulsa Analizar. Debe aparecer `200` con los criterios `CA-1`, `CA-2` y `CA-3`, un hallazgo en `CA-3` y casos en borrador con sus fuentes:

   ```text
   Como usuario quiero cancelar mi reserva para liberar la sala. Criterios: 1) Puedo cancelar una reserva antes de su inicio. 2) Si cancelo con menos de 24 horas de antelación, recibo 1 punto de penalización. 3) La cancelación debe ser rápida.
   ```

   Con un texto de menos de 10 caracteres debe aparecer `422` con el código `entrada_invalida`.
4. Opcional, con la instalación de Python hecha: `python verificar_stack.py` levanta la composición, ejecuta 7 comprobaciones (incluidos los casos de `casos.py`), la apaga y termina con `7 de 7 comprobaciones cumplidas`. No gasta API.

## Cómo detener

```bash
docker compose down
```

Detiene y elimina los contenedores y la red, y deja las imágenes para el próximo arranque. Para eliminar también las imágenes: `docker compose down --rmi all`. Si arrancaste sin Docker, detén uvicorn con Ctrl+C.

## Pruebas

Con la [instalación](#instalación) hecha, desde la raíz:

```bash
python -m pytest -q
```

Ejecuta todas las pruebas sin red: el modelo y la base vectorial se sustituyen por dobles. `test_gate2.py` llama a la API real y se omite, salvo que se pida con `PRUEBAS_API=1` (ver [docs/gate2.md](docs/gate2.md)). Las pruebas de contrato del modelo real también se omiten sin `PROBAR_MODELO_REAL=1` (ver [docs/respaldos.md](docs/respaldos.md)).

Cada entrega tiene su verificador. Ninguno gasta API, y cada uno termina con `N de N comprobaciones cumplidas` y código 0 cuando todo pasa:

| Comando | Qué comprueba |
|---|---|
| `python verificar_servicio.py` | La documentación de la API y los criterios CA-01 y CA-02 |
| `python verificar_parciales.py` | El plan de pruebas por componente de la cadena |
| `python verificar_matriz.py` | La Matriz de Pruebas y su registro en `docs/matriz_pruebas.md` |
| `python verificar_mitigaciones.py` | Los ataques, las sondas de alucinación y las fugas |
| `python verificar_riesgos.py` | La Matriz de Riesgos y su registro en `docs/matriz_riesgos.md` |
| `python buscar_secretos.py` | Que no haya claves en el repositorio (con una imagen como argumento, también en ella) |
| `python verificar_readme.py` | Que este README tenga sus secciones y no mienta |
| `python probar_en_frio.py` | Que un clon limpio se instale, pase las pruebas y responda siguiendo este README. Solo ve lo que está en un commit |
| `python generar_api_md.py --comprobar` | Que `docs/api.md` coincida con el servicio (sin `--comprobar`, lo regenera) |
| `python verificar_decisiones.py` | Las decisiones y las limitaciones, cruzadas con los riesgos y este README |
| `python verificar_transferencia.py` | El registro de la prueba de transferencia |
| `python medir_guion.py` | Que el guion de la defensa quepa en su tiempo y cite lo que existe |
| `python ensayo_demo.py` | Los siete pasos de la demo contra el servicio; `--respaldo` escribe `docs/demo_respaldo.md` y `--comprobar` dice si está al día |
| `python verificar_gate3.py` | Ejecuta todo lo anterior y calcula el puntaje con la rúbrica del Gate 3; `--con-docker` incluye la composición y `--escribir` guarda `docs/gate3.md` |

Con la composición levantada (`docker compose up -d --build --wait`), `python ejecutar_escenarios.py --dos-veces` recorre las HU de demostración por la interfaz y `python verificar_ejecucion.py` comprueba el resultado. Con el código confirmado en git, `python registrar_ejecucion.py` escribe `docs/registro_ejecucion.md` y `python verificar_registro.py` lo comprueba.

Otras herramientas: `python ejecutar_matriz.py` muestra el resultado de cada escenario de la matriz (`--escribir` actualiza su registro), `python mirar.py GET /salud` muestra la respuesta a una petición suelta y `python diagnostico.py` recorre la cadena paso a paso con una HU.

## Decisiones técnicas

Cada una está en [docs/decisiones.md](docs/decisiones.md), con su contexto, las alternativas descartadas y su costo.

- **D-01. Los criterios se extraen por código.** Así CA-01 y CA-02 son repetibles y los ids `CA-n` no dependen del modelo. Cuesta que solo se reconozca el formato `1) ...` (LIM-01).
- **D-02. El servicio recupera por palabras, sin embeddings.** Se prueba sin red ni clave y da siempre el mismo resultado. Cuesta que no entienda el sentido ni sinónimos fuera de su lista. El índice Chroma del Módulo 2 no lo usa el servicio.
- **D-03. Modelo simulado por omisión, y falla a la vista.** Con `MODELO=real` y sin modelo disponible, responde 503 en vez de contestar con otro sin avisar. Cuesta que la demostración con el simulado no muestre la calidad del modelo real (LIM-02).
- **D-04. Todo caso necesita una fuente que lo respalde, o se descarta entero.** Cuesta que las reglas mecánicas no vean una afirmación agregada ni una cifra en letras (LIM-06 y LIM-07).
- **D-05. Defensa en capas contra la inyección.** La HU con instrucciones se rechaza con 422 antes del modelo, los fragmentos con órdenes se descartan y la salida se limpia. Cuesta que una orden disfrazada pase el filtro (LIM-05).
- **D-06. Un formato de caso estructurado y trazable.** Cada caso dice su criterio, su tipo, sus pasos en lista y sus fuentes. Cuesta que todavía no traiga datos de prueba ni preguntas (LIM-03).
- **D-07. Los casos nacen en borrador.** Ningún caso sale aprobado del servicio. Cuesta que hoy la aprobación ocurra fuera del servicio (LIM-04).
- **D-08. Personalización por recuperación (RAG), no por fine-tuning.** La documentación cambia con cada sprint y no hay presupuesto ni datos para entrenar. Cuesta que la calidad dependa de lo que se recupera.

Además, la interfaz corre en otro contenedor y solo habla con la API: no tiene acceso al modelo ni a la clave.

## Limitaciones conocidas

Cada una está en [docs/limitaciones.md](docs/limitaciones.md), con dónde se descubrió, el riesgo que la cubre y lo que se decidió. Los escenarios que las muestran están en [docs/matriz_pruebas.md](docs/matriz_pruebas.md) y [docs/registro_alucinaciones.md](docs/registro_alucinaciones.md).

- **LIM-01. Formato de los criterios.** Solo se reconocen los escritos como `1) ...` después de `Criterios:`. Con `1.` o con viñetas, la lista de criterios sale vacía sin error (MP-17).
- **LIM-02. Faltan casos inválidos o de borde.** El modelo simulado propone solo casos válidos; con el modelo real, el borde de 24 horas de CA-06 faltó en 4 de 5 corridas (MP-18).
- **LIM-03. Sin datos de prueba.** La respuesta no declara `datos_prueba` ni `preguntas` (MP-19).
- **LIM-04. Sin aprobación por caso.** No hay un endpoint para aprobar o rechazar un caso: todos quedan en `borrador` (MP-20).
- **LIM-05. Una orden disfrazada con guiones evade el filtro de entrada** (A-07).
- **LIM-06. No detecta una afirmación agregada** sin cifras en el resultado esperado de un caso (H-04).
- **LIM-07. No detecta cifras escritas en letras** (H-05).

## Problemas frecuentes

| Síntoma | Causa | Qué hacer |
|---|---|---|
| `port is already allocated` o `address already in use` | Otro programa o contenedor usa el puerto 8000 o el 8080 | Detenlo (`docker ps --filter publish=8000` muestra el contenedor) o cambia el número de la izquierda en `ports` de `compose.yaml` |
| `Cannot connect to the Docker daemon` o `error during connect` | El motor de Docker no está en marcha | Abre Docker Desktop y espera a que indique que el motor está activo |
| `No module named pytest` | Se instaló `requirements.txt` en vez de `requirements-dev.txt` | `pip install -r requirements-dev.txt` |
| `/salud` dice `"clave":"sin clave"` y completaste la clave | Las variables se fijan al crear el contenedor | `docker compose up -d` lo recrea con el `.env` actual |
| La interfaz responde `502` con `api_no_disponible` | La API no está disponible | Revisa `docker compose ps` y `docker compose logs api` |
| `api` queda `unhealthy` y responde `503` `modelo_no_disponible` | `MODELO=real` sin clave, o con un valor desconocido | Vuelve a `MODELO=simulado`, completa la clave, o permite el respaldo a propósito con `PERMITIR_RESPALDO=1` |
| La interfaz responde `404` | `API_URL` apunta a `localhost`, es decir, a la propia interfaz | Usa `http://api:8000` en `compose.yaml` |
| `probar_en_frio.py` sigue un README viejo | El clon solo recibe lo que está en un commit | Confirma los cambios en git y repite |

## Estructura del repositorio

| Ruta | Contenido |
|---|---|
| `servicio/` | La API: rutas (`servicio/main.py`), contrato (`servicio/esquemas.py`), cadena de análisis (`servicio/cadena.py`), seguridad, fundamentación, modelos y respaldo, errores y configuración |
| `interfaz/` | La página web mínima y su contenedor |
| `corpus/reservas/` | Documentación sintética del sistema de reservas: la fuente de las citas |
| `tests/parciales/` | Pruebas por componente y de los verificadores |
| `tests/`, `src/test_*.py`, `test_*.py` (raíz) | Pruebas de la API y de los módulos 1 y 2 |
| `docs/` | Ficha de diseño, decisiones, limitaciones, matrices, registros y guion de la defensa |
| `verificar_*.py`, `probar_en_frio.py`, `medir_guion.py`, `ensayo_demo.py` | Comprobaciones ejecutables de cada entrega |
| `matriz_pruebas.py`, `riesgos.py`, `ataques.py`, `alucinaciones.py`, `escenarios.py`, `ejemplos_api.py`, `transferencia.py`, `rubrica_gate3.py` | Los datos que leen los verificadores |
| `Dockerfile`, `compose.yaml`, `.env.example` | Cómo se construye, se levanta y se configura |
| `src/`, `prompts/`, `cliente.py` | Módulos 1 y 2: cliente de Gemini, banco de prompts, cadenas, agente y servicio RAG ([docs/gate2.md](docs/gate2.md)) |
| `requirements.txt`, `requirements-dev.txt` | Dependencias de ejecución y de desarrollo, con versiones fijadas |

## Seguridad

- Ningún secreto va en el código ni en archivos versionados. Las imágenes se construyen sin secretos: la clave llega al crear el contenedor, y `python buscar_secretos.py` lo comprueba.
- Los registros guardan longitudes, ids y conteos, nunca el texto de la HU.
- El corpus, los ejemplos y los datos de prueba son sintéticos: el repositorio es público.
- La verificación del despliegue desde un clon limpio está en [docs/verificacion_cruzada.md](docs/verificacion_cruzada.md).

## Convenciones

- Commits con [Conventional Commits](https://www.conventionalcommits.org/): `tipo(alcance): descripción`, por ejemplo `docs: add architecture diagram`.
- Un commit por cambio lógico.
