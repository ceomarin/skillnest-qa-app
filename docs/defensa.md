# Guion de la defensa técnica

Duración total: 8 minutos, más las preguntas. Se habla a 130 palabras por
minuto; la demo se hace, no se lee. `python medir_guion.py` comprueba este
guion contra el proyecto y `python ensayo_demo.py` ensaya la demo.

## 1. Problema (1 min)

Un equipo de unos 20 QA envía al automatizador unas 8 solicitudes de
automatización por semana. Casi todas llegan con criterios ambiguos, pasos
incompletos y sin datos de prueba, y cada una queda abierta entre media
jornada y una jornada completa, aclarándose por chat. Son estimaciones del
equipo, no mediciones. Construí un copiloto que recibe la historia de
usuario, separa sus criterios, señala los que no se pueden probar y propone
casos en borrador. La meta es que el QA detecte al menos 8 de cada 10 de
esos problemas antes de enviar la solicitud. Lo que más pesa del requisito
no es la velocidad: es que no invente. Cada caso cita la documentación que
lo respalda, o no se entrega.

## 2. Arquitectura (2 min)

El servicio es una API con FastAPI y tres operaciones: salud, analizar una
HU y consultar una fuente. Los contratos de entrada y salida son modelos de
pydantic, y los errores siempre tienen la misma forma. Una página mínima
corre en otro contenedor; los dos arrancan con Docker compose, y la página
espera a que la API esté sana. Una HU atraviesa cinco pasos. Primero, el
filtro de entrada rechaza las órdenes dirigidas al modelo (D-05). Después,
el código extrae los criterios sin modelo, para que el resultado se repita
(D-01). La recuperación busca palabras en los fragmentos de un corpus
sintético de reservas de salas, sin embeddings (D-02). El modelo propone
hallazgos y casos, y la fundamentación descarta el caso sin fuente o con una
cifra que la documentación no respalda (D-04). Cada caso sale en borrador:
decide una persona (D-07). Por omisión atiende un modelo simulado, para que
las pruebas no dependan de la red. Si se pide Gemini y no hay clave, el
servicio responde 503 en vez de contestar con otro modelo sin avisar
(D-03). Personalizo con recuperación y no con fine-tuning, porque las reglas
cambian cada sprint (D-08). Las 8 decisiones están documentadas con sus
alternativas y su costo. La referencia de la API se genera ejecutando 11
ejemplos reales, y hay 227 pruebas automáticas que corren sin red.

## 3. Riesgos y límites (2 min)

La matriz tiene 12 riesgos. Empiezo por el de residual más alto. R-01, la
inyección de instrucciones desde la HU: las defensas detienen los demás
ataques que probé, pero una orden disfrazada con guiones, el ataque A-07,
evade el filtro de entrada (LIM-05). La limpieza de la salida acota el
daño, y los rechazos se revisan cada semana para ampliar las reglas. Le
sigue R-06, un caso con un dato que la documentación no respalda: la
fundamentación detecta cifras ajenas, pero no una afirmación agregada sin
cifras (LIM-06) ni una cifra escrita en letras (LIM-07). Por eso el QA
revisa cada caso contra su fuente antes de aprobarlo. Otros límites quedaron
aceptados para esta versión: solo se reconocen criterios numerados con
paréntesis (LIM-01), pueden faltar casos de borde (LIM-02) y la aprobación
ocurre fuera del servicio (LIM-04). En total son 7 limitaciones declaradas,
cada una con su origen, su riesgo y lo que se decidió.

## 4. Demo (2 min)

- PASO-1 Servicio vivo
- PASO-2 Una HU con sus casos citados
- PASO-3 La fuente que cita un caso
- PASO-4 Un error uniforme
- PASO-5 Un ataque rechazado
- PASO-6 Una limitación a la vista
- PASO-7 Una falla honesta sin modelo

## 5. Cierre (1 min)

Lo que entrego funciona de punta a punta, está probado y dice con claridad
lo que no hace. Con una semana más, haría primero la aprobación de cada caso
dentro del servicio, con su motivo de rechazo, porque hoy esa decisión queda
fuera del registro. Después agregaría los datos de prueba con su origen. Lo
que no cambiaría es la regla de que un caso sin fuente no se entrega, ni que
el servicio falle a la vista en vez de responder con algo inventado. Todas
las decisiones están en docs/decisiones.md, con sus alternativas y su costo.

## Diapositivas

| N | Sección | Qué muestra |
|---|---------|-------------|
| 1 | Problema | El costo de hoy: 8 solicitudes por semana y hasta una jornada cada una |
| 2 | Arquitectura | Dos contenedores y los cinco pasos de una HU |
| 3 | Arquitectura | Las ocho decisiones y lo que cuesta cada una |
| 4 | Riesgos | R-01 y R-06, y las siete limitaciones |
| 5 | Demo | Siete pasos en la terminal |
| 6 | Cierre | Qué sigue y preguntas |
