# Registro de pruebas de la API

- Fecha: 2026-12-03
- Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)
- Modelo: simulado
- Resultado: 18 de 18 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-01: HU con 3 criterios numerados | POST /hus {"hu": "Como usuario quiero cancelar mi ... | 200 | 200 | PASA |
| V-02 | CA-02: HU sin criterios devuelve una lista vacía | POST /hus {"hu": "Como usuario quiero cancelar mi ... | 200 | 200 | PASA |
| V-03 | comprobación de salud | GET /salud | 200 | 200 | PASA |
| V-04 | HU en el largo mínimo (10 caracteres) | POST /hus {"hu": "aaaaaaaaaa"} | 200 | 200 | PASA |
| V-05 | HU en el largo máximo (4000 caracteres) | POST /hus {"hu": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa... | 200 | 200 | PASA |
| V-06 | fuente existente de la documentación | GET /fuentes/cancelacion-penalizaciones.md/0 | 200 | 200 | PASA |
| I-01 | falta el campo hu | POST /hus {} | 422 | 422 | PASA |
| I-02 | HU vacía | POST /hus {"hu": ""} | 422 | 422 | PASA |
| I-03 | HU de 20 espacios | POST /hus {"hu": "                    "} | 422 | 422 | PASA |
| I-04 | HU bajo el largo mínimo (9 caracteres) | POST /hus {"hu": "aaaaaaaaa"} | 422 | 422 | PASA |
| I-05 | HU sobre el largo máximo (4001 caracteres) | POST /hus {"hu": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-06 | HU con tipo incorrecto | POST /hus {"hu": 123} | 422 | 422 | PASA |
| I-07 | campo no declarado | POST /hus {"hu": "Como usuario quiero cancelar mi ... | 422 | 422 | PASA |
| I-08 | cuerpo que no es JSON válido | POST /hus {"hu":  | 422 | 422 | PASA |
| I-09 | método no permitido | GET /hus | 405 | 405 | PASA |
| I-10 | ruta que no existe | GET /ruta-inexistente | 404 | 404 | PASA |
| I-11 | fuente con formato correcto que no existe | GET /fuentes/cancelacion-penalizaciones.md/99 | 404 | 404 | PASA |
| I-12 | documento de la fuente mal formado | GET /fuentes/ABC/0 | 422 | 422 | PASA |
