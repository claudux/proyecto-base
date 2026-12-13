# Decisiones de arquitectura

| ID | Estado | Contexto | Decisión | Alternativa descartada | Costo |
| --- | --- | --- | --- | --- | --- |
| D-01 | Vigente | La entrega debe poder ejecutarse sin cuota ni credenciales. | Usar el modo local determinista por defecto. | Exigir Gemini al iniciar impediría ejecutar y verificar sin proveedor. | El modo local cubre un conjunto acotado de formulaciones. |
| D-02 | Vigente | Las cifras y la evidencia documental requieren consultas diferentes. | Usar herramientas de catálogo y un RAG con Chroma y Gemini en el modo opcional. | Una respuesta libre sin referencias pierde trazabilidad. | Mantener el índice, configurar la clave y consumir cuota. |
| D-03 | Vigente | La interfaz y la API necesitan un contrato verificable. | Declarar entradas y salidas con FastAPI y Pydantic y mantener errores uniformes. | Validar manualmente en cada ruta duplicaría reglas. | Un cambio de contrato requiere revisar clientes y ejemplos. |
| D-04 | Vigente | Una fuente real puede acompañar una afirmación incorrecta. | Aplicar controles de entrada, fragmentos, citas y salida, y verificar cada capa con pruebas aisladas. | Confiar solo en el prompt es insuficiente ante una salida incorrecta. | Quedan casos semánticos que requieren revisión humana. |
| D-05 | Vigente | Se necesitan una API usable sola y una interfaz demostrable. | Mantener dos servicios en Compose y ejecutar QA en memoria. | Exigir contenedores para todas las pruebas haría más lento el diagnóstico. | Hay dos imágenes y dos puertos que mantener en el despliegue. |
| D-06 | Vigente | Los ejemplos escritos a mano pueden desalinearse del contrato. | Generar la referencia con OpenAPI y respuestas observadas en ASGI. | Mantener toda la referencia manual duplica las fuentes de verdad. | La referencia debe regenerarse cuando cambian el contrato o las salidas. |

La elección del proveedor y del modelo se conserva en el [ADR del Módulo 1](decision-arquitectura.md).
