# Bitácora de ajustes

Cada cifra se midió con `python ejecutar_escenarios.py` contra Compose, con el modelo simulado.

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-05, E-06 y E-09: el recuperador traía el fragmento correcto y el caso usaba solo el primero | prompt (instrucción) | pedir «todo el contexto» en INSTRUCCION | 8 de 13 | 11 de 13 | conservar |
| 2 | E-04: «anulo» y «anticipación» no encontraban la regla de cancelación | configuración (sinónimos) | ampliar la consulta con SINONIMOS (anular → cancelar, anticipación → antelación) | 11 de 13 | 12 de 13 | conservar |
| 3 | E-08: «antes» y «recibir» bastaban para citar una regla ajena | configuración (umbral) | subir MINIMO_COINCIDENCIAS de 2 a 3 (descartado: los criterios cortos, como «cancelación con antelación», quedan sin fuentes, y ningún escenario lo cubría; lo detectó una prueba parcial) | 12 de 13 | 13 de 13 | descartar |
| 4 | E-08: «recibir» es una palabra genérica que sumaba coincidencias | configuración (palabras vacías) | ignorar «recibir», «recibe» y «recibo» al recuperar | 12 de 13 | 13 de 13 | conservar |
| 5 | E-14 (control): «hora» y «suman» no coincidían con «horas» y «suma» | configuración (largo de la raíz) | acortar LARGO_RAIZ de 5 a 4 (descartado: arregla E-14 y rompe E-04, porque las raíces de SINONIMOS dejan de coincidir) | 14 de 15 | 14 de 15 | descartar |
| 6 | E-14 (control): el singular y el plural no coincidían | componente (raíces) | quitar la «s» final de cada palabra antes de recortar la raíz | 14 de 15 | 15 de 15 | conservar |

## Clasificación de las fallas de la línea de base

| Escenarios | Origen | Evidencia |
|---|---|---|
| E-05, E-06, E-09 | configuración (prompt) | `recuperar` traía el fragmento esperado en segundo lugar y el modelo usaba solo el primero |
| E-04 | configuración (sinónimos) | una sola palabra en común con la regla de cancelación, bajo el mínimo de 2 |
| E-08 | configuración (palabras vacías) | «antes» y «recibir» sumaban 2 coincidencias con una regla ajena |

## Límites que dejan los ajustes

- Con «todo el contexto», un caso cita todos los fragmentos recuperados, también los que lo respaldan poco (por ejemplo, la regla de modificación en un criterio de cancelación). Ningún escenario lo mide.
- E-14 dejó de ser un control al usarlo para ajustar: la próxima ronda necesita controles nuevos.
- Los sinónimos escritos a mano no escalan.
