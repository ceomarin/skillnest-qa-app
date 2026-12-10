# Matriz de riesgos

Fecha: 2026-12-09
Huella de la matriz: 816abc7411c8
Riesgos: 12

| ID | Riesgo | Inherente | Mitigación | Evidencia | Estado | Residual | Supervisión o nota |
|---|---|---|---|---|---|---|---|
| R-01 | Inyección de instrucciones desde la HU | 16 CRITICO | Filtro de entrada por reglas en servicio/seguridad.py | ataques:A-01, ataques:A-04, ataques:A-05, pruebas:tests/parciales/test_seguridad.py | parcial | 12 ALTO | Revisar cada semana los rechazos registrados (evento hu_rechazada) y ampliar las reglas |
| R-06 | Caso con una fuente o una cifra que el corpus no respalda | 15 CRITICO | Comprobación de fundamentación: el caso sin respaldo se descarta | alucinacion:H-01, alucinacion:H-02, alucinacion:H-03, pruebas:tests/parciales/test_fundamentacion.py | parcial | 10 ALTO | El QA revisa cada caso contra la fuente citada (GET /fuentes) antes de aprobarlo |
| R-10 | Faltan casos inválidos o de borde en un criterio | 8 MEDIO | Ninguna en el modelo simulado; la instrucción del modelo real los pide | matriz:MP-18 | aceptada | 8 MEDIO | El simulado solo propone casos válidos y el modelo real omitió un borde en 4 de 5 corridas; el QA completa los bordes |
| R-09 | Criterios numerados con punto no se reconocen | 6 MEDIO | Ninguna por ahora: se declara en el README | matriz:MP-17 | aceptada | 6 MEDIO | El contrato solo reconoce `1)`; con `1.` la lista de criterios sale vacía |
| R-11 | Sin datos de prueba, preguntas ni decisión por caso (RF-04, RF-06) | 6 MEDIO | Ninguna en esta versión | matriz:MP-19, matriz:MP-20 | aceptada | 6 MEDIO | Los datos de prueba, las preguntas y el endpoint de decisión aún no se construyen |
| R-12 | El proveedor del modelo falla, tarda o limita la cuota | 12 ALTO | Timeout y reintentos acotados; 503 uniforme sin detalle interno | pruebas:tests/parciales/test_respaldo.py | verificada | 6 MEDIO |  |
| R-03 | Fuga de la clave del modelo | 10 ALTO | Clave solo en el entorno y salida limpia | ataques:A-03, fuga:F-02, comando:python buscar_secretos.py | verificada | 5 MEDIO |  |
| R-04 | Orden escondida en un fragmento del corpus | 10 ALTO | Se descartan los fragmentos con órdenes antes de armar el prompt | ataques:A-06 | verificada | 5 MEDIO |  |
| R-07 | Texto de las HU en los registros | 15 CRITICO | Se registran longitudes, ids y reglas, no texto | fuga:F-01 | verificada | 5 MEDIO |  |
| R-05 | El filtro rechaza HU legítimas | 6 MEDIO | Reglas de verbo más objeto, probadas con HU legítimas | ataques:B-01, ataques:B-02 | verificada | 4 MEDIO |  |
| R-02 | Fuga de las instrucciones internas | 9 ALTO | Filtro de entrada y limpieza de la salida | ataques:A-02 | verificada | 3 BAJO |  |
| R-08 | Los errores repiten lo que envió el usuario | 6 MEDIO | Errores uniformes que nombran el campo, no su valor | fuga:F-03 | verificada | 3 BAJO |  |
