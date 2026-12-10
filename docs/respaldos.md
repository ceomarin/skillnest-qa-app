# Componentes de respaldo

| Pieza incompleta | Respaldo | Mismo contrato | Cómo se activa | Cómo se ve | Condición de retiro |
|---|---|---|---|---|---|
| Modelo real (Gemini) | ModeloRespaldo en servicio/respaldo.py | generar(prompt) devuelve un JSON como texto; sin contexto no propone casos | MODELO=real y PERMITIR_RESPALDO=1 | /salud muestra modelo_activo: respaldo | CLIENTE_INTEGRADO = True y las tres pruebas de contrato del modelo real pasan sin omitirse |

Reglas de este proyecto:

- El respaldo nunca se activa solo: sin PERMITIR_RESPALDO=1, un modelo real no disponible produce un error 503 a la vista.
- Un valor de MODELO distinto de `simulado` o `real` también produce 503.
- Toda ejecución que use el respaldo lo declara en su registro.
- El respaldo se retira cuando se cumple la condición de la tabla.

## Inventario de piezas

| Pieza | Estado | Respaldo |
|---|---|---|
| Interfaz y API | reales | no necesita |
| Recuperación por palabras sobre el corpus | simulada a propósito | no necesita |
| Corpus de reservas | sintético a propósito | no necesita |
| Modelo (Gemini) | integrado en la cadena; las tres pruebas de contrato pasaron con la API real el 2026-12-09. La condición de retiro se cumple y el respaldo se conserva por ahora | ModeloRespaldo |

## Cómo probar la pieza real

Las pruebas parciales borran la clave del entorno. Para las pruebas de contrato del modelo real, que harán llamadas a la API:

```bash
PROBAR_MODELO_REAL=1 MODELO=real python -m pytest tests/parciales/test_respaldo.py -v -rs
```
