# Registro de pruebas de la API

Fecha UTC: 2026-12-01 19:43:21
Modo: local, con catálogo y corpus ficticios; sin Gemini ni clave de API.
Servidor externo: `http://127.0.0.1:8000`
Resultado: 16 de 16 casos cumplidos dentro y fuera.

| Caso | Descripción | Esperado | Dentro | HTTP real | Resultado |
| --- | --- | ---: | ---: | ---: | --- |
| V-01 | salud | 200 | 200 | 200 | PASA |
| V-02 | variación de aprobación | 200 | 200 | 200 | PASA |
| V-03 | indicador en 2025 | 200 | 200 | 200 | PASA |
| V-04 | fuente ficticia | 200 | 200 | 200 | PASA |
| V-05 | pregunta sin evidencia | 200 | 200 | 200 | PASA |
| V-06 | definición documental | 200 | 200 | 200 | PASA |
| I-01 | pregunta vacía | 422 | 422 | 422 | PASA |
| I-02 | solo espacios | 422 | 422 | 422 | PASA |
| I-03 | campo ausente | 422 | 422 | 422 | PASA |
| I-04 | tipo incorrecto | 422 | 422 | 422 | PASA |
| I-05 | identificador mal formado | 422 | 422 | 422 | PASA |
| I-06 | indicador inexistente | 404 | 404 | 404 | PASA |
| I-07 | método no permitido | 405 | 405 | 405 | PASA |
| I-08 | JSON mal formado | 422 | 422 | 422 | PASA |
| I-09 | fuente inexistente | 404 | 404 | 404 | PASA |
| I-10 | fuente mal formada | 422 | 422 | 422 | PASA |

Los casos están definidos en `casos.py` y se ejecutaron con `tests/test_servicio.py`, `cliente_externo.py` y este registrador. Un 200 con `sin_evidencia` significa que la petición es válida pero las fuentes ficticias no permiten responder.
Este registro comprueba el contrato HTTP en modo local; la calidad de las respuestas generadas por Gemini se evaluará por separado.
