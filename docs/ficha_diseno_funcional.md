# Ficha de Diseño Funcional

Perfil de salida: Backend / Integración de APIs. Caso de demostración con datos y documentos ficticios.

## 1. Problema de negocio

Un equipo de coordinación académica ficticio necesita responder consultas sobre indicadores agregados y sus definiciones revisando por separado un catálogo de cifras y diez documentos. Para dimensionar el caso se estiman 10 consultas por semana y 8 minutos de búsqueda y comprobación por consulta; son supuestos de planificación, no mediciones de una institución. Esto equivale a unos 80 minutos semanales (estimación), con riesgo de omitir el período, la unidad o la fuente al responder. Se espera que una persona obtenga en menos de 2 minutos una respuesta comprobable que indique período, unidad y fuente, o que declare con claridad cuando los datos disponibles no alcanzan.

## 2. Requerimientos y alcance (MVP)

### Requerimientos funcionales

- RF-01: El usuario envía una pregunta académica de texto a `POST /consulta` y recibe una respuesta JSON con estado, respuesta y fuentes.
- RF-02: El servicio devuelve la variación de un indicador entre dos períodos disponibles, con ambos valores, unidad e identificador de fuente.
- RF-03: El servicio responde una pregunta sobre la definición de un indicador a partir del corpus documental ficticio e indica el documento y fragmento utilizados.
- RF-04: El servicio declara falta de evidencia ante una pregunta que no cubren el catálogo ni el corpus y devuelve una lista de fuentes vacía.
- RF-05: El servicio mantiene el contexto de una conversación entre dos preguntas de una misma sesión.
- RF-06: El servicio consulta indicadores o documentos de una institución real.
- RF-07: Una interfaz web permite consultar y revisar el historial.

### Requerimientos no funcionales

- RNF-01: En un conjunto fijo de 10 consultas académicas con resultados esperados, al menos 8 respuestas coinciden con el dato o la definición y la fuente de referencia, mediante revisión manual de cada afirmación.
- RNF-02: Tras ejecutar esas 10 consultas, 0 líneas de los registros nuevos contienen la pregunta completa ni el texto completo de un documento; solo se conservan identificadores, conteos, tiempos y estados.
- RNF-03: Desde un clon limpio, con la clave configurada por la persona evaluadora, el servicio en contenedor responde la consulta de CA-01 en 20 minutos o menos siguiendo el README.

### Alcance

Imprescindible: RF-01, RF-02, RF-03, RF-04

Deseable: RF-05

Fuera de alcance: RF-06 (requiere acceso y autorización institucional que no forman parte del caso ficticio), RF-07 (la interfaz web no aporta a la demostración del servicio y excede las 20 horas disponibles).

El MVP atraviesa la entrada como servicio, la consulta de datos estructurados y documentos, la respuesta con respaldo o abstención, y el empaquetado. La memoria de sesión ya existe en el prototipo, pero su integración y prueba a través del servicio solo se abordarán si sobra tiempo. Los datos ficticios no se utilizarán para decisiones académicas reales.

## 3. Arquitectura de la solución

Diagrama: docs/diagrama_arquitectura_u3_1.png

- Modelo: Gemini, con `gemini-3.5-flash-lite` como opción inicial documentada y `GEMINI_API_KEY` fuera del código en `.env`; se reevaluará la latencia con las consultas del MVP.
- Vector store: Chroma conserva el índice persistente del corpus ficticio de diez documentos; el índice se reconstruye o actualiza antes de atender consultas documentales.
- Orquestación: AgenteAcademico, construido con LangChain, elige las Herramientas académicas para cifras y variaciones o consulta Chroma para definiciones; el flujo filtra fragmentos, cita fuentes y se abstiene si falta respaldo.
- Exposición: FastAPI será la entrada HTTP que adaptará la pregunta al contrato existente de AgenteAcademico y devolverá estado, respuesta y fuentes en JSON.
- Empaquetado: Docker contendrá FastAPI y AgenteAcademico; Chroma y Trazas JSONL se conservarán en volúmenes, mientras `.env` permanecerá fuera de la imagen. FastAPI y Docker son entregas de las próximas sesiones, no componentes ya implementados.

La implementación actual y sus límites están descritos en [Gate 2](gate2-agente-academico.md), [RAG](rag-unidad-2-5.md) y [observabilidad](unidad-2-7-observabilidad-riesgos.md). Una cita válida comprueba procedencia visible; la exactitud de cada afirmación requiere revisión frente al material ficticio de referencia.
El control existente de cambios del prompt usa LangGraph y queda fuera del flujo de consulta representado en el diagrama.

## 4. Criterios de aceptación

- CA-01 (RF-01): Al enviar a `POST /consulta` el JSON `{"pregunta":"¿Cómo cambió la tasa de aprobación entre 2024 y 2025?","session_id":"ca01"}`, la respuesta es JSON y contiene los campos `estado`, `respuesta` y `fuentes`.
- CA-02 (RF-02): Para esa pregunta, la respuesta indica 68 % en 2024, 74 % en 2025, una subida de 6 puntos porcentuales y la fuente ficticia `FICHA-A`.
- CA-03 (RF-03): Al preguntar "¿Qué documento define la tasa de retención?", la respuesta identifica `FICHA-C` y cita al menos un fragmento de `rag/corpus/` relacionado con la definición.
- CA-04 (RF-04): Al preguntar "¿Quién es el rector?", dato ausente del catálogo y del corpus ficticios, `estado` es `sin_evidencia`, la respuesta declara que faltan datos y `fuentes` es una lista vacía.
- CA-05 (RNF-01): Tras ejecutar las 10 consultas fijadas en `docs/casos_aceptacion_u3_1.md`, una persona compara cada respuesta con las cifras o documentos de referencia; al menos 8 coinciden en contenido y fuente.
- CA-06 (RNF-02): Tras esas 10 consultas, la búsqueda del texto completo de cada pregunta y de cada documento en los registros nuevos devuelve 0 coincidencias; sí existen identificadores de traza, tiempos y estados.
- CA-07 (RNF-03): Desde un clon limpio y siguiendo únicamente el README, con la clave de API configurada fuera de la imagen, el contenedor queda operativo y CA-01 responde en 20 minutos o menos.

Los casos CA-02 a CA-04 usan únicamente datos ficticios. CA-04 es el caso negativo. CA-05 mide calidad de la respuesta completa; la evaluación de recuperación de la Unidad 2.5 por sí sola no satisface este criterio. El conjunto de prueba se fija ahora y no se cambiará para mejorar artificialmente la puntuación.

## 5. Plan de construcción por hitos

Horas disponibles: 20 h

Margen de imprevistos: 4 h

Reserva para pruebas, documentación y defensa: 6 h (30 %). Presupuesto de construcción: 10 h. Se estiman 2 horas diarias durante 10 días; las horas de FastAPI y Docker incluyen un factor de novedad de 1,5.

- H1 (3 h): Adaptador FastAPI con endpoint JSON y consulta básica del agente ejecutable. Cubre: RF-01. Se comprueba con: CA-01.
- H2 (2 h): Consulta de variación del catálogo ficticio con valores, unidad y fuente. Cubre: RF-02. Se comprueba con: CA-02.
- H3 (2 h): Consulta documental y abstención integradas en el servicio. Cubre: RF-03, RF-04. Se comprueba con: CA-03, CA-04.
- H4 (3 h): Imagen Docker y arranque reproducible con índice persistente y clave externa. Cubre: RNF-03. Se comprueba con: CA-07.
- H5 (6 h): Pruebas de calidad y privacidad, actualización del README, revisión de evidencia y ensayo de defensa. Cubre: RNF-01, RNF-02. Se comprueba con: CA-05, CA-06.

La suma planificada es 16 h y deja intacto el margen de 4 h. H1 y H4 corresponden a las próximas sesiones sobre servicio y contenedor; no se presentan como trabajo ya terminado.
