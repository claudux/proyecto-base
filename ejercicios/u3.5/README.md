# Ejercicios de U3.5

Ejecuta desde la raíz con las dependencias de desarrollo instaladas. El
verificador de la unidad usa FastAPI en memoria, dobles del modelo y un índice
de prueba local.

| Bloque | Práctica | Evidencia esperada |
| --- | --- | --- |
| 42 | Contrasta RF-01 a RF-04 con las filas de `matriz_pruebas.py`. Compara las parejas de 2/3 y 500/501 caracteres. | El límite exterior devuelve 422. El interior devuelve un JSON de abstención para las preguntas de prueba. |
| 42 | Revisa `test_matriz_detecta_una_regresion_en_la_fuente`. La prueba sustituye temporalmente la salida de la consulta local. | La matriz detecta que falta la fuente aunque el HTTP siga en 200. Es un defecto del componente. |
| 43 | Compara las sondas H-01 a H-05 con el caso académico válido en `tests/parciales/test_fundamentacion.py`. | Tres respuestas sintéticas se bloquean y dos muestran límites para la revisión humana. |
| 43 | Repite el verificador y revisa R01, R02 y R07. | Evidencia del filtro antes del modelo, trazas sin la pregunta y una credencial ficticia ausente en la respuesta. |

Para clasificar hallazgos, compara primero con la ficha y el contrato. Una
respuesta incorrecta puede ser un defecto, una expectativa mal escrita, una
limitación conocida o una diferencia del entorno. Registra la observación y la
decisión antes de volver a generar los informes.

```powershell
.\.venv\Scripts\python.exe -X utf8 verificar_riesgos.py
```
