# Diagnósticos de integración

## Fallo 1: 500 al analizar una HU

Defecto introducido a propósito en una copia: `recuperar` entrega la clave `contenido` en lugar de `texto`.

- Síntoma: `POST /hus` responde 500 `error_interno`.
- Dónde se rompió: entre `recuperar` y `construir_prompt`. `python diagnostico.py` muestra `ok recuperar CA-1 -> claves ['contenido', 'fuente']` y después `FALLA construir_prompt -> KeyError: 'texto'`.
- Causa: renombre de un campo sin actualizar el contrato. La excepción salta en `construir_prompt`, pero quien se desvió es `recuperar`.
- Arreglo: `recuperar` vuelve a devolver `texto`; se corrige al productor, no a los consumidores.
- Qué lo evita: `exigir()` en la frontera (el log dice `recuperar no cumple su contrato: 0.texto: Field required; 0.contenido: Extra inputs are not permitted`), `tests/parciales/test_contratos.py` y la prueba de contrato de `test_recuperar.py`.

## Fallo 2: la HU de ejemplo no producía casos

Defecto real, encontrado al construir la cadena.

- Síntoma: respuesta 200 con `casos` vacío, aunque `CA-1` y `CA-2` tienen respaldo en la documentación.
- Dónde se rompió: en `ModeloSimulado.generar`.
- Causa: el patrón que separa los criterios del prompt era voraz y solo veía el último, que no tiene contexto. Todos los contratos se cumplían: la forma era correcta y el contenido no.
- Arreglo: patrón no voraz.
- Qué lo evita: `test_atiende_cada_criterio_por_separado`. Las pruebas con un solo criterio no podían verlo.
