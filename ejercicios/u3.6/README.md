# Ejercicios de U3.6

Prácticas de los bloques 44 y 45 para una copia de trabajo desechable.

| Bloque | Práctica | Qué observar |
| --- | --- | --- |
| 44 | Comparar el README actual con una copia que solo indique cómo arrancar. | Identificar la información que una persona tendría que deducir para instalar y comprobar el servicio. |
| 44 | Quitar de la copia un apartado requerido o escribir un puerto incorrecto. Ejecutar `python verificar_readme.py`. | El verificador indica la comprobación que falla. |
| 45 | Cambiar un código en una copia de la referencia de API. Ejecutar `python generar_api_md.py --comprobar`. | El Markdown no coincide con el contrato y los ejemplos ejecutados. |
| 45 | Verificar una copia de las limitaciones con un riesgo inexistente. Ejecutar `python verificar_decisiones.py`. | Se detecta la referencia que no coincide con la matriz de riesgos. |

## Diario de fricción documental

Observaciones obtenidas al comparar la documentación previa con la guía actual.

| ID | Observación | Tipo | Corrección |
| --- | --- | --- | --- |
| FR-01 | La primera sección de ejecución llevaba a la demostración del Gate 2. | Documentación | El README empieza por la API local y su primera consulta. |
| FR-02 | La información de arranque y puertos estaba repartida entre unidades. | Documentación | El recorrido principal incluye el puerto local y el alternativo de Compose. |
| FR-03 | El detalle HTTP quedaba repartido entre la guía U3.2 y OpenAPI. | Documentación | La referencia Markdown se genera con el contrato y respuestas observadas. |

La verificación cruzada real se registra aparte en
[`docs/prueba_transferencia.md`](../../docs/prueba_transferencia.md).
