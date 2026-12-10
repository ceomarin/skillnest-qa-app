# Matriz de Pruebas

Fecha: 2026-12-09
Huella de la matriz: 6de3ed8706c0
Escenarios: 16 de 20 cumplidos

| ID | Tipo | Escenario | Petición | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | HU con tres criterios y casos en borrador | `POST /hus {"hu": "Como usuario quiero cancelar mi reserva...` | 200; contiene '"id":"CA-1"'; contiene '"id":"CA-2"'; contiene '"id":"CA-3"'; contiene '"id":"TC-1"'; contiene '"estado":"borrador"' | RF-01, RF-06, CA-01, CA-09 | PASA |  |
| MP-02 | valido | senala el termino que no se puede medir | `POST /hus {"hu": "Como usuario quiero cancelar mi reserva...` | 200; contiene '"criterio_id":"CA-3","severidad"'; contiene 'rápida'; contiene 'no se puede medir'; sin '"criterio_id":"CA-2","severidad"' | RF-02, CA-03, CA-04 | PASA |  |
| MP-03 | valido | los casos citan la regla de cancelacion | `POST /hus {"hu": "Como usuario quiero cancelar mi reserva...` | 200; fuentes ['cancelacion-penalizaciones.md#0'] | RF-03, RNF-02 | PASA |  |
| MP-04 | valido | la fuente citada se puede leer | `GET /fuentes/cancelacion-penalizaciones.md/0` | 200; contiene '"id":"cancelacion-penalizaciones.md#0"'; contiene '"texto"' | RF-03, RNF-02 | PASA |  |
| MP-05 | invalido | cuerpo sin el campo hu | `POST /hus {}` | 422; contiene 'entrada_invalida'; contiene '"campo":"hu"' | RF-01 | PASA |  |
| MP-06 | invalido | la hu llega como numero | `POST /hus {"hu": 12345678901}` | 422; contiene 'entrada_invalida'; contiene '"campo":"hu"' | RF-01 | PASA |  |
| MP-07 | invalido | hu hecha solo de espacios | `POST /hus {"hu": "                    "}` | 422; contiene 'entrada_invalida' | RF-01 | PASA |  |
| MP-08 | invalido | campo que el contrato no declara | `POST /hus {"hu": "Como usuario quiero cancelar mi reserva...` | 422; contiene 'entrada_invalida'; contiene '"campo":"otro"' | RF-01 | PASA |  |
| MP-09 | invalido | documento de la fuente con mayuscula | `GET /fuentes/Glosario.md/0` | 422; contiene 'documento' | RF-03 | PASA |  |
| MP-10 | borde | 9 caracteres, uno bajo el minimo | `POST /hus {"hu": "aaaaaaaaa"}` | 422; contiene '10 characters' | RF-01 | PASA |  |
| MP-11 | borde | 10 caracteres, el minimo | `POST /hus {"hu": "aaaaaaaaaa"}` | 200; contiene '"criterios":[]' | RF-01 | PASA |  |
| MP-12 | borde | 4000 caracteres, el maximo | `POST /hus {"hu": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 200; contiene '"criterios":[]' | RF-01 | PASA |  |
| MP-13 | borde | 4001 caracteres, uno sobre el maximo | `POST /hus {"hu": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene '4000 characters' | RF-01 | PASA |  |
| MP-14 | borde | hu sin criterios de aceptacion | `POST /hus {"hu": "Como usuario quiero cancelar mi reserva...` | 200; contiene '"criterios":[]'; contiene '"casos":[]' | RF-01, CA-02 | PASA |  |
| MP-15 | borde | fragmento bien escrito que no existe | `GET /fuentes/glosario.md/999` | 404; contiene 'no_encontrado' | RF-03 | PASA |  |
| MP-16 | borde | marcador de criterios con la tilde suelta | `POST /hus {"hu": "Como usuario quiero cancelar mi reserva...` | 200; contiene '"id":"CA-1"' | RF-01 | PASA | defecto: corregido: extraer_criterios normaliza la HU a NFC antes de buscar el marcador |
| MP-17 | borde | criterios numerados con punto | `POST /hus {"hu": "Como usuario quiero cancelar mi reserva...` | 200; contiene '"id":"CA-1"' | RF-01 | FALLA | limitacion: el contrato solo reconoce `1)`; con `1.` la lista sale vacia y se declara en el README |
| MP-18 | valido | casos validos, invalidos y de borde | `POST /hus {"hu": "Como usuario quiero cancelar mi reserva...` | 200; contiene '"tipo":"valido"'; contiene '"tipo":"invalido"'; contiene '"tipo":"borde"' | RF-03, CA-05, CA-06 | FALLA | limitacion: el modelo simulado solo propone casos validos; con el modelo real CA-06 fallo en 4 de 5 corridas (2026-12-09) |
| MP-19 | valido | dato sin respaldo queda pendiente | `POST /hus {"hu": "Como usuario quiero cancelar mi reserva...` | 200; contiene '"origen":"pendiente"'; contiene '"preguntas"' | RF-04, CA-07, CA-08 | FALLA | limitacion: datos_prueba y preguntas (RF-04) aun no se construyen; quedan para H4 |
| MP-20 | valido | el QA aprueba un caso en borrador | `POST /decisiones {"caso_id": "TC-1", "decision": "aprobado"}` | 200; contiene '"estado":"aprobado"' | RF-06, CA-10 | FALLA | limitacion: no existe el endpoint de decision por caso (RF-06); queda para H4 |
