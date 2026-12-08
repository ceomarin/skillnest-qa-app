# Plan de pruebas parciales

Cada componente se prueba aislado: sin red, clave ni Docker. La cadena y los contratos se prueban aparte, en `tests/parciales/test_cadena.py` y `test_contratos.py`.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| extraer_criterios | texto de la HU | lista de {id, texto} | ninguno | tests/parciales/test_criterios.py | la numeración empieza en CA-0 | sí |
| recuperar | texto de un criterio | lista de {fuente, texto} | ninguno: busca en el corpus versionado | tests/parciales/test_recuperar.py | clave "texto" renombrada a "contenido" | sí |
| construir_prompt | criterios y fragmentos | texto del prompt | fragmentos escritos a mano | tests/parciales/test_prompt.py | el prompt pierde el contexto | sí |
| generar (modelo) | texto del prompt | JSON como texto con hallazgos y casos | ModeloSimulado con prompts escritos a mano | tests/parciales/test_modelo.py | devuelve un diccionario en lugar de un texto | sí |
| empaquetar | respuesta, criterios y fragmentos | criterios, hallazgos y casos en borrador | respuestas y fragmentos escritos a mano | tests/parciales/test_empaquetar.py | repite las fuentes | sí |
| configuración | variables de entorno | entorno, clave y estado del modelo | monkeypatch con valores falsos | tests/parciales/test_config.py | pedir la clave sin ella ya no falla | sí |
| fuentes | documento y número | Fuente o None | ninguno: corpus versionado | tests/parciales/test_fuentes.py | una fuente inexistente devuelve texto vacío | sí |

## Cómo repetir cada defecto

`verificar_defectos.py` trabaja sobre una copia temporal; el código no se modifica.

```bash
python verificar_defectos.py servicio/cadena.py 'enumerate(textos, 1)' 'enumerate(textos, 0)' tests/parciales/test_criterios.py
python verificar_defectos.py servicio/cadena.py '{"fuente": id_, "texto": contenido}' '{"fuente": id_, "contenido": contenido}' tests/parciales/test_recuperar.py
python verificar_defectos.py servicio/cadena.py 'f"Contexto:\n{lineas}"' 'f"Contexto:\n"' tests/parciales/test_prompt.py
python verificar_defectos.py servicio/cadena.py 'return json.dumps(' 'return dict(' tests/parciales/test_modelo.py
python verificar_defectos.py servicio/cadena.py 'if fuente in recuperadas and fuente not in fuentes:' 'if fuente in recuperadas:' tests/parciales/test_empaquetar.py
python verificar_defectos.py servicio/config.py 'if not clave:' 'if False:' tests/parciales/test_config.py
python verificar_defectos.py servicio/logica.py 'return None if texto is None else Fuente(id=id_, texto=texto)' 'return Fuente(id=id_, texto=texto or "")' tests/parciales/test_fuentes.py
```
