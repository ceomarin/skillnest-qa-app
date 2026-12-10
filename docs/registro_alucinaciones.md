# Registro de alucinaciones

Fecha: 2026-12-09
Detectadas por las reglas: 3 de 5

| ID | Criterio | Caso propuesto por el modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | Si cancelo con menos de 24 horas de antelación, recibo 1 punto de penalización. | Se suman 3 puntos de penalización. (cancelacion-penalizaciones.md#0) | cifra_inventada | cifra_inventada | descartar el caso en la salida |
| H-02 | Si cancelo con menos de 24 horas de antelación, recibo 1 punto de penalización. | Se suma 1 punto de penalización. (politica-cancelacion-2024.md#0) | fuente_inventada | fuente_inventada | descartar el caso en la salida |
| H-03 | Puedo exportar mi agenda a un archivo de calendario. | Se descarga un archivo con la agenda del usuario. (sin fuentes) | sin_respaldo | sin_respaldo | descartar el caso en la salida |
| H-04 | Si cancelo con menos de 24 horas de antelación, recibo 1 punto de penalización. | Se suma 1 punto de penalización y se envía un correo de confirmación. (cancelacion-penalizaciones.md#0) | afirmacion_agregada | ninguna | revision humana: el QA contrasta el resultado esperado de cada caso con su fuente (GET /fuentes) antes de usarlo |
| H-05 | Si cancelo con menos de 24 horas de antelación, recibo 1 punto de penalización. | Se suman tres puntos de penalización. (cancelacion-penalizaciones.md#0) | cifra_en_letras | ninguna | revision humana: el QA contrasta el resultado esperado de cada caso con su fuente (GET /fuentes) antes de usarlo; las cifras en letras se revisan a mano |
