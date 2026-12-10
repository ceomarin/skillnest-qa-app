# Diario de fricción

Recorrido del README del commit `d1264b0` sobre un clon limpio, el 2026-12-10, en Windows 11 con Git Bash y Python 3.13. Es una autorrevisión: lo siguió quien conoce el proyecto, usando solo el README y lo que se ve en la carpeta. Cada fila es un momento en que hubo que detenerse, adivinar o abrir un archivo que el README no mencionaba. No se corrigió nada durante el recorrido.

| Nº | Qué pasó | Qué faltaba | Sección |
|----|----------|-------------|---------|
| 1 | La raíz del clon tiene 53 entradas. La tabla de estructura lista 29 filas que mezclan los módulos 1, 2 y 3, y no dice cuáles son del servicio que se entrega. | Qué hay en cada carpeta y qué importa para el servicio. | Estructura |
| 2 | La descripción inicial habla del cliente REST del Módulo 1. Las operaciones del servicio (POST /hus y GET /fuentes) no aparecen en ninguna parte del README. | Qué hace el servicio y cuáles son sus operaciones. | Descripción |
| 3 | Con la instalación del README (pip install -r requirements.txt), "python -m pytest" respondió "No module named pytest". | Qué archivo de dependencias instalar para ejecutar las pruebas. | Instalación |
| 4 | La tabla de variables dice que con MODELO=real el cliente todavía no está integrado y responde 503. En servicio/respaldo.py el cliente de Gemini ya está integrado y con clave hace la llamada. | Qué pasa de verdad con MODELO=real. | Configuración |
| 5 | "Cómo arrancar" solo trae Docker. El comando para arrancar sin contenedor estaba en "Pruebas de la API", mezclado con el cliente externo. | El comando para arrancar sin Docker. | Cómo arrancar |
| 6 | "Limitaciones conocidas" dice que el modelo real aún no está integrado (MP-18), mientras la matriz de pruebas dice que con el modelo real CA-06 falló en 4 de 5 corridas. | Las limitaciones vigentes, sin contradicciones. | Limitaciones |
| 7 | El README describe un servicio RAG con índice Chroma y embeddings, pero la API recupera por palabras. Para saber por qué hubo que leer servicio/cadena.py. | Por qué el servicio no usa el índice Chroma y qué cuesta. | Decisiones |
| 8 | "pytest" a secas ejecuta test_gate2.py, que gasta 3 embeddings y 3 generaciones. Para no gastar hay que recordar "--ignore=test_gate2.py". | Un comando de pruebas que no gaste API por omisión. | Pruebas |

Lo que funcionó sin fricción: con requirements-dev.txt, la suite sin red pasó en el clon; "/salud" respondió exactamente lo que dice "Cómo comprobar que funciona"; y una HU con criterios "1." devolvió listas vacías, que el README ya declaraba como limitación.
