# Historial y evidencias del proyecto

El [README actual](../README.md) contiene el recorrido de instalación y uso. Este documento conserva las guías y evidencias de las unidades anteriores.

Prototipo Python para consultar indicadores educativos agregados y definiciones
académicas en lenguaje natural. Usa Gemini mediante un cliente REST modular y
LangChain para orquestar consultas y ejecutar un agente con herramientas. Los
datos, documentos y fuentes incluidos en el repositorio son **ficticios**:
permiten probar el software, pero no representan a una institución real ni
deben usarse para decisiones académicas.

El objetivo del proyecto es responder preguntas como «¿cómo cambió la tasa de
aprobación entre dos períodos?» y «¿qué documento define ese indicador?», con
datos, unidades y fuentes explícitas. La integración de fuentes institucionales
autorizadas y su verificación automática siguen pendientes.

## Funcionalidades

- Construye peticiones a `models.generateContent` con la pregunta del usuario,
  una instrucción de sistema opcional y un esquema JSON opcional.
- Envía la clave mediante la cabecera `x-goog-api-key`, sin incluirla en el código
  ni en la URL.
- Extrae el texto y los metadatos de tokens de la respuesta, y calcula un costo
  estimado con las tarifas configuradas para el modelo elegido.
- Interpreta y valida respuestas JSON: claves, tipos y valores permitidos.
- Incluye tres prompts académicos estructurados: explicar un indicador, extraer
  un dato y evaluar si una afirmación está respaldada por el contexto.
- Clasifica y enruta preguntas académicas mediante LangChain; cada ruta combina
  extracción, análisis, redacción y revisión, con manejo de fallos.
- Permite que un agente elija entre cuatro herramientas del catálogo y una
  consulta documental RAG, conserve memoria por sesión y registre las acciones.
- Indexa un corpus ficticio en Chroma, recupera fragmentos con embeddings de
  Gemini, genera respuestas con citas y evalúa la recuperación.
- Prepara dos datasets ficticios de la Unidad 2.6, con balance, validación local
  y dos pruebas negativas por caso, junto con sus decisiones de personalización.
- Instrumenta el RAG con eventos JSON y trazas por consulta, filtra fragmentos
  sospechosos antes del prompt y registra consumo sin copiar preguntas al log nuevo.
- Versiona el prompt RAG, permite revisar cambios antes de activarlos y mantiene
  una matriz de riesgos específica del asistente académico.
- Expone el caso ficticio como API FastAPI con cuatro rutas, contratos tipados,
  errores uniformes y pruebas internas y por HTTP real.

Para el Gate 2, la entrada principal es el agente académico. Usa herramientas
del catálogo para cifras y el RAG para preguntas documentales; los ejemplos
anteriores se conservan como evidencia de cada unidad.

El modelo predeterminado es `gemini-3.5-flash-lite`, según la
[decisión de arquitectura](decision-arquitectura.md). La variable
`GEMINI_MODEL` permite elegir otro modelo; si se cambia, también deben revisarse
las tarifas usadas en el cálculo de costo.

## Guía de la Unidad 2.4

La Unidad 2.4 implementó un agente académico sobre un catálogo local y
**ficticio**. La práctica de la sesión 3 queda respaldada por tres consultas
ejecutadas con Gemini: dos usan herramientas diferentes por separado y una
combina dos herramientas. La elección se comprueba en `intermediate_steps` y
queda registrada en las trazas. El agente también tiene memoria entre turnos de
una misma sesión y un límite explícito de iteraciones.

Estos son los documentos y archivos principales de la entrega, con sus rutas
desde la raíz del repositorio:

| Ruta | Qué consultar allí |
| --- | --- |
| [`docs/agente-unidad-2-4.md`](agente-unidad-2-4.md) | Diseño del agente, contratos de las cuatro herramientas, práctica de la sesión 3, memoria, comandos y límites técnicos. |
| [`docs/limites-autonomia-agente.md`](limites-autonomia-agente.md) | Riesgo de cada herramienta, supervisión humana, revisión de trazas y respuesta ante fallos. |
| [`evaluaciones/unidad_2_4/trazas_gemini.jsonl`](../evaluaciones/unidad_2_4/trazas_gemini.jsonl) | Evidencia de las tres consultas con Gemini: entrada, herramientas elegidas, argumentos, observaciones y respuesta. |
| [`evaluaciones/unidad_2_4/trazas_simulado.jsonl`](../evaluaciones/unidad_2_4/trazas_simulado.jsonl) | Evidencia equivalente del modelo determinista usado para la demostración local. |
| [`evaluaciones/unidad_2_4/trazas_memoria_gemini.jsonl`](../evaluaciones/unidad_2_4/trazas_memoria_gemini.jsonl) | Dos preguntas en una misma sesión: aprobación de 2025 y seguimiento sobre retención. |
| [`evaluaciones/unidad_2_4/trazas_memoria_simulado.jsonl`](../evaluaciones/unidad_2_4/trazas_memoria_simulado.jsonl) | Reproducción local del caso de memoria, sin consumir la API. |
| [`tests/test_agente_academico.py`](../tests/test_agente_academico.py) | Pruebas sin red de herramientas, cálculo, validación, memoria, aislamiento de sesiones y trazas. |
| [`README.md`](../README.md) | Instalación, ejecución, estructura y estado general del proyecto. |

El código de esta etapa se encuentra en
[`datos_agente_academico.py`](../datos_agente_academico.py),
[`herramientas_academicas.py`](../herramientas_academicas.py),
[`agente_academico.py`](../agente_academico.py),
[`modelo_agente_simulado.py`](../modelo_agente_simulado.py) y
[`ejemplo_agente_academico.py`](../ejemplo_agente_academico.py). El primero define
los datos ficticios; el segundo, las herramientas; el tercero, el ejecutor, la
memoria y el registro. Los dos últimos permiten una demostración local o con
Gemini.

## Objetivo y alcance actual

La aplicación busca consultar indicadores educativos agregados y documentación
institucional mediante lenguaje natural. Una respuesta útil debe mostrar los
períodos comparados, el cálculo y su unidad, la fuente documental y las
limitaciones de la información disponible.

Un caso de uso previsto es preguntar cómo cambió la tasa de aprobación entre
dos períodos y qué documento institucional define ese indicador. Una respuesta
útil debería identificar los períodos comparados, mostrar los datos utilizados,
indicar la fuente documental y reconocer si falta información para responder.
El repositorio todavía no integra datos ni documentos institucionales reales.
Los ejemplos académicos proporcionan contextos de prueba controlados.

El Gate 1 entrega la base técnica verificable: configuración del entorno,
consumo de la API, manejo de errores, separación de responsabilidades,
procesamiento y validación de respuestas estructuradas, medición de uso y costo,
y pruebas de consistencia de prompts. Estos componentes se reutilizan ahora con
ejemplos académicos ficticios. La prueba de formato no demuestra todavía la
exactitud de una respuesta ni la trazabilidad de sus fuentes.

La Unidad 3.1 acota el proyecto final a datos y documentos ficticios. La
integración de fuentes académicas reales queda fuera de su MVP. El plan reúne
los componentes ya construidos en un servicio utilizable y fija cómo evaluar
su funcionamiento y la calidad de sus respuestas.

## Estructura del repositorio

| Ruta | Contenido |
| --- | --- |
| `src/consumir_gemini.py` | Cliente REST, validación de respuestas y cálculo de costo. |
| `src/url_rota.py` | Ejercicio previo de manejo de errores de red. |
| `prompts/banco.py` | Tres prompts académicos con entradas ficticias y esquemas JSON. |
| `prompts/test_consistencia.py` | Ejecución repetida del banco contra Gemini. |
| `prompts/registro_resultados_gate1.json` | Registro histórico de una versión anterior del banco; no corresponde a los prompts actuales. |
| `prompts/registro_resultados.json` | Registro del banco actual, generado al ejecutar su prueba de consistencia. |
| `cliente_gemini/` | Cliente modular del Módulo 2: configuración, transporte, reintentos, respuestas y costos. |
| `tests/` | Pruebas automatizadas del cliente, pipeline, orquestación, agente y RAG; no necesitan red ni credencial real. |
| `rag/` | Corpus ficticio, índice persistente y comandos de consulta y evaluación de la Unidad 2.5. |
| `evaluaciones/unidad_2_5/` | Casos etiquetados, informes de recuperación y registros de latencia y costo. |
| `ejemplo_academico_mock.py` | Ejemplo académico con datos y respuesta simulados. |
| `ejemplo_cliente_modulo2.py`, `ejemplo_banco_modulo2.py` y `ejecutar_banco_modulo2.py` | Ejemplos de consulta real mediante el cliente modular. |
| `pipeline_texto.py` y `metricas_texto.py` | Normalización y métricas léxicas de la Unidad 2.2. |
| `casos_academicos.py` y `evaluar_unidad_2_2.py` | Veinte casos ficticios, consultas reales y registro reanudable de resultados. |
| `evaluaciones/unidad_2_2/` | Respuestas, métricas y revisión manual de la Unidad 2.2. |
| `docs/` | Arquitectura, diseño, verificaciones, límites y capturas de respaldo de cada etapa. |
| `requirements.txt` | Dependencias del entorno Python. |
| `pytest.ini` | Limita la recolección de pruebas a `tests/`; excluye el borrador local. |
| `orquestacion_academica.py` y `ejemplo_langchain_academico.py` | Flujo académico LCEL de la Unidad 2.3 y demostración local o con Gemini. |
| `datos_agente_academico.py`, `herramientas_academicas.py` y `agente_academico.py` | Catálogo ficticio, herramientas y agente académico del Gate 2. |
| `modelo_agente_simulado.py` y `ejemplo_agente_academico.py` | Demostración del agente sin red o con Gemini, con traza de acciones. |
| [`ejemplo_gate2_gemini.py`](../ejemplo_gate2_gemini.py) | En la raíz del proyecto; ejecuta dos preguntas reales para la captura del Gate 2: una con fuente y otra con abstención. |
| `docs/agente-unidad-2-4.md` y `docs/limites-autonomia-agente.md` | Diseño, evidencia de la sesión 3 y límites de autonomía. |
| `evaluaciones/unidad_2_4/` | Trazas separadas de la ejecución con Gemini y la demostración simulada. |
| `ejercicio_propuesto/` | Dataset y decisión del ejercicio didáctico de tickets de la Unidad 2.6. |
| `dataset_tuning.py` y `decision_personalizacion.md` | Entregables de la Unidad 2.6 aplicados al clasificador académico. |
| `ejemplo_observabilidad_2_7.py` y `matriz_riesgos_2_7.py` | Demostración local sin API y matriz ejecutable de la Unidad 2.7. |
| `rag/observabilidad.py`, `rag/seguridad.py`, `rag/prompts_versionados.py` y `rag/supervision_prompts.py` | Trazas, filtro, registro de prompts y aprobación local persistente. |
| `docs/unidad-2-7-observabilidad-riesgos.md` | Diseño, comandos, límites y criterios de verificación de la Unidad 2.7. |
| `docs/gate2-agente-academico.md` | Recorrido integrado, comandos y límites del Gate 2. |
| `docs/ficha_diseno_funcional.md` | Problema, requerimientos, MVP, arquitectura, criterios de aceptación y plan de U3.1. |
| `docs/diagrama_arquitectura_u3_1.png` y `docs/casos_aceptacion_u3_1.md` | Arquitectura propuesta y conjunto fijo de diez consultas para el proyecto final. |
| `docs/revision_alcance.md` | Hallazgos y decisiones de la autorrevisión inicial de U3.1; falta repetirla después de al menos un día. |
| `presupuesto_alcance.py`, `verificar_ficha.py`, `ficha_datos.py`, `resumen_ficha.py` y `verificar_ficha_completa.py` | Presupuesto y comprobaciones reproducibles de la ficha. |
| `servicio/` | API FastAPI de U3.2: esquemas, lógica, rutas y errores uniformes. |
| `casos.py`, `cliente_externo.py`, `registrar_pruebas.py` y `tests/test_servicio.py` | Tabla compartida de casos y pruebas dentro del proceso y por HTTP real. |
| `verificar_fastapi.py`, `verificar_servicio.py`, `docs/unidad-3-2-fastapi.md` y `docs/registro_pruebas.md` | Comprobación de dependencias, verificador del servicio, guía y evidencia de U3.2. |
| `Dockerfile`, `compose.yaml`, `interfaz/` y `docs/unidad-3-3-docker.md` | Imágenes, composición de dos servicios, interfaz y análisis de U3.3. |
| [`docs/pruebas_docker.png`](pruebas_docker.png) | Captura del arranque de Compose y de una consulta sin evidencia en la interfaz. |
| [`docs/pruebas_agente.png`](pruebas_agente.png) | Captura del primer ensayo con Gemini; muestra un caso de abstención clasificado incorrectamente que se corrigió después. |
| `docs/pruebas_tunning.png` | Captura de la validación local del dataset del proyecto personal. |
| `.env.example` | Plantilla de configuración sin credenciales reales. |

## Instalación desde el repositorio

Necesitas Git y Python; para las consultas reales también necesitas una clave de
API de Gemini. El proyecto se verificó con Python 3.14.6. Las dependencias de
`requirements.txt` incluyen `langchain-classic` para el agente y LangGraph con
su checkpointer SQLite para la aprobación de prompts. En PowerShell:

1. Clona el repositorio y entra en su carpeta:

   ```powershell
   git clone https://github.com/claudux/proyecto-base.git
   Set-Location proyecto-base
   ```

2. Crea un entorno virtual e instala las dependencias declaradas:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
   .\.venv\Scripts\python.exe -m pip check
   ```

3. Crea tu configuración local:

   ```powershell
   Copy-Item .env.example .env
   notepad .env
   ```

   Completa `GEMINI_API_KEY` con tu clave si usarás Gemini. El modelo
   configurado en la plantilla es `gemini-3.5-flash-lite`. `.env` está excluido
   por `.gitignore` y no debe añadirse al repositorio.

   Para ejecutar RAG con Gemini también se usa esa clave. El índice Chroma no
   viene en el clon: se crea una vez con el comando `indexar` de la Unidad 2.5.

## Ejecución

La entrada principal del Gate 2 es el agente. Una consulta del catálogo se puede
probar sin clave; para consultar documentos, crea el índice y usa `--real`:

```powershell
.\.venv\Scripts\python.exe -X utf8 ejemplo_agente_academico.py --pregunta "¿Cuál fue la tasa de aprobación en 2025?"
.\.venv\Scripts\python.exe -X utf8 -m rag.cli indexar
.\.venv\Scripts\python.exe -X utf8 ejemplo_agente_academico.py --real --pregunta "¿Qué documento explica la tasa de aprobación?"
```

`indexar` se ejecuta solo una vez y requiere la clave de Gemini en `.env`; la
consulta documental real también consume cuota. El primer comando usa un
modelo simulado y el catálogo ficticio. La [guía del Gate 2](gate2-agente-academico.md)
explica el recorrido y los límites de la respuesta.

El consumo directo del cliente, conservado como ejercicio del Gate 1, se ejecuta
con `python -m src.consumir_gemini`. No usa el agente ni el índice documental.

Para ejecutar el banco de prompts:

```powershell
.\.venv\Scripts\python.exe -m prompts.test_consistencia
```

La prueba realiza nueve llamadas reales en total y crea o sobrescribe
`prompts/registro_resultados.json` con la fecha, el modelo, los éxitos y los
motivos de los fallos. Consume cuota de la API. **El banco académico aún no se ha
ejecutado contra Gemini**; el registro histórico de una versión anterior se
conserva por separado. La prueba comprueba formato y esquema JSON, no la
exactitud de cifras o definiciones.

## Módulo 2: cliente modular y ejemplo académico

El cliente del Módulo 2 ofrece una entrada pública,
`ClienteGemini.consultar_modelo(...)`, que construye la petición, la envía y
devuelve el texto procesado. Clasifica 401/403 como errores de autenticación sin
reintento; trata 429, 5xx, timeout y fallos de conexión como temporales. Para
estos últimos aplica hasta tres intentos con backoff exponencial, techo y jitter.
También registra los tokens y el costo estimado por operación y por sesión.
El [diseño del cliente](diseno-modulo2.md) explica sus componentes y el
contrato de errores.

Las pruebas de `tests/` usan respuestas y esperas simuladas. Para ejecutarlas
desde la raíz del proyecto, sin `.env` y sin consumir cuota de la API:

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
```

El ejemplo `ejemplo_academico_mock.py` conecta esta base técnica con la visión
del proyecto final. Presenta tasas de aprobación **ficticias** de 68 % en 2024
y 74 % en 2025, una definición y una fuente documental igualmente ficticias.
La respuesta simulada informa un aumento de **6 puntos porcentuales**, muestra
la fuente y advierte que no describe a una institución real. Se ejecuta sin
clave de API:

```powershell
.\.venv\Scripts\python.exe ejemplo_academico_mock.py
```

El ejemplo usa un transporte simulado que devuelve una respuesta con el formato
de Gemini. El cliente valida el esquema JSON y calcula un costo a partir de
tokens simulados. Esto comprueba el flujo del software, pero no demuestra que
Gemini haya generado la respuesta, que existan datos académicos integrados ni
que la fuente se haya verificado contra un documento real.

Para realizar consultas reales con el cliente modular, configura `.env` como
se indica arriba y ejecuta, según el alcance que quieras comprobar:

```powershell
.\.venv\Scripts\python.exe ejemplo_cliente_modulo2.py
.\.venv\Scripts\python.exe ejemplo_banco_modulo2.py
.\.venv\Scripts\python.exe ejecutar_banco_modulo2.py
```

El último comando hace tres llamadas reales, una por cada prompt académico de
`prompts/banco.py`, consume cuota y no modifica
`prompts/registro_resultados.json`. Las pruebas actuales verifican el reintento
con respuestas 429 simuladas; la prueba con un 429 real continúa pendiente.

### Unidad 2.2: evaluación de respuestas académicas

El pipeline de `pipeline_texto.py` convierte a minúsculas, separa puntuación,
normaliza espacios y tokeniza. `metricas_texto.py` compara referencia y respuesta
con `Counter`, contando repeticiones para calcular precisión, cobertura y F1.
Las métricas describen coincidencia de palabras; no comprueban por sí solas que
una cifra, una unidad o una afirmación sea correcta.

`casos_academicos.py` contiene **20 preguntas sencillas** sobre indicadores y
definiciones académicas. Todas las cifras, las fuentes y los documentos son
ficticios. Cada caso guarda una referencia escrita antes de consultar el modelo.
El script de evaluación usa `ClienteGemini.consultar_modelo` con ese contexto y
guarda cada respuesta en
[`resultados_metricas.json`](../evaluaciones/unidad_2_2/resultados_metricas.json)
inmediatamente después de recibirla. Si la ejecución se interrumpe, una nueva
ejecución omite los casos ya guardados. Requiere la clave configurada en `.env`
y consume cuota de la API:

```powershell
.\.venv\Scripts\python.exe evaluar_unidad_2_2.py
```

Para limitar una ejecución a tres consultas nuevas, se puede agregar
`--limite 3`. Las tres primeras entradas conservan métricas del texto crudo y
del texto procesado. Por ejemplo, en A03 el F1 pasó de **0,800** a **1,000**
tras normalizar el formato. La ejecución registrada obtuvo **20/20 respuestas**,
con F1 promedio **0,755** y costo total estimado **USD 0,00205410**. Estos
números describen una única muestra de respuestas a datos inventados; no son
una evaluación de exactitud institucional ni un cargo facturado.

Se revisaron manualmente **12 casos**: los cinco F1 más bajos, los cinco más
altos y dos adicionales por omisión y negación. La
[`revision_manual.json`](../evaluaciones/unidad_2_2/revision_manual.json) registra
corrección factual, completitud, contradicción y la justificación de cada caso.
El documento de [límites de la métrica](limites_metrica.md) explica los
hallazgos: hubo respuestas correctas con F1 bajo y una respuesta con F1 alto
que confundió porcentajes con puntos porcentuales. Los cálculos y las fuentes
deberán verificarse contra datos autorizados cuando se integre el proyecto final.

Las pruebas de este pipeline y las métricas se incluyen en el mismo comando de
`pytest` mostrado arriba; no necesitan API ni credenciales.

### Unidad 2.3: orquestación académica con LangChain

El flujo en `orquestacion_academica.py` adapta las piezas de las lecciones al
asistente previsto. Una plantilla clasifica la pregunta como **indicador**,
**definición** o **sin datos**. `RunnableBranch` selecciona la ruta. En las dos
rutas académicas, cuatro pasos encadenados extraen evidencia del contexto,
analizan los datos o la definición, redactan una respuesta y revisan el borrador
contra el texto original. La salida de cada
paso alimenta al siguiente mediante `RunnablePassthrough.assign`. Una categoría
imprevista produce la respuesta de información insuficiente. Cada ruta tiene un
fallback con registro de error; un fallo anterior al enrutamiento se maneja en
`procesar_consulta`.

Para observarlo sin clave ni llamadas a la API:

```powershell
.\.venv\Scripts\python.exe ejemplo_langchain_academico.py
```

El ejemplo usa la ficha **ficticia** de aprobación de 2024 y 2025 y un modelo
simulado con respuestas fijas. Para ejecutar el mismo flujo con Gemini, una vez
configurada `.env`:

```powershell
.\.venv\Scripts\python.exe ejemplo_langchain_academico.py --real
```

La opción `--real` consume cuota: la clasificación más los cuatro pasos de la ruta
elegida hacen normalmente cinco llamadas. Usa `GEMINI_MODEL` y `GEMINI_API_KEY`
de `.env`. Esta integración LangChain es una vía de orquestación separada del
cliente REST del Módulo 2: todavía no contabiliza tokens ni costos. Sus prompts
solo restringen al modelo al contexto proporcionado; no verifican que las
afirmaciones finales coincidan con una fuente autorizada. El proyecto aún necesita
conectar documentos e indicadores reales autorizados, validar cifras y citas de
forma programática y evaluar respuestas antes de usarlas para decisiones.

La [captura de la prueba de ejecución](prueba_langchain.png) muestra la
salida del ejemplo local, las pruebas automatizadas y una consulta con Gemini.

Las pruebas de `tests/test_orquestacion_academica.py` cubren normalización,
enrutamiento, orden de los cuatro pasos, falta de datos y fallos de ruta y
clasificación. Se ejecutan con el comando `pytest` anterior, sin red.

### Unidad 2.4: agente académico con herramientas

El catálogo ficticio de `datos_agente_academico.py` define aprobación,
asistencia y retención para 2024 y 2025, con definiciones y fuentes identificadas.
`herramientas_academicas.py` expone cuatro herramientas con funciones distintas:

| Herramienta | Pregunta que resuelve |
| --- | --- |
| `consultar_indicador` | Cifras y períodos disponibles. |
| `consultar_definicion` | Significado y exclusiones de un indicador. |
| `calcular_variacion` | Diferencia entre dos tasas, en puntos porcentuales. |
| `consultar_fuente` | Identificación y alcance de una fuente ficticia. |

El Gate 2 incorpora `consultar_documento` como quinta herramienta para usar el
RAG desde la misma entrada del agente. La tabla conserva las cuatro
herramientas originales de la Unidad 2.4.

`agente_academico.py` construye el agente con `create_tool_calling_agent` y
`AgentExecutor`, conserva el historial por `session_id`, limita el ciclo a seis
iteraciones y registra las acciones de `intermediate_steps` en JSONL. El modelo
simulado de `modelo_agente_simulado.py` permite comprobar el flujo sin red. La
descripción de cada componente y el contrato de las herramientas están en
[`docs/agente-unidad-2-4.md`](agente-unidad-2-4.md).

La prueba de memoria usa una misma sesión para «¿Cómo estuvo la aprobación del
año 2025?» y «¿Y la retención?». En la segunda consulta, Gemini invocó
`consultar_indicador` para retención con `periodo=2025` y respondió **92 %**.
La [traza de memoria con Gemini](../evaluaciones/unidad_2_4/trazas_memoria_gemini.jsonl)
conserva ambas acciones; la [traza simulada](../evaluaciones/unidad_2_4/trazas_memoria_simulado.jsonl)
permite reproducir el flujo sin red. El historial aporta el año, mientras que
la cifra se consulta en el catálogo ficticio.

La práctica de la sesión 3 pide al menos dos herramientas propias y dos
invocaciones reales verificadas mediante `intermediate_steps`. Se realizaron
tres consultas con Gemini: la primera eligió `consultar_indicador`, la segunda
`consultar_definicion` y la tercera usó `calcular_variacion` seguido de
`consultar_fuente`. La evidencia está en
[`trazas_gemini.jsonl`](../evaluaciones/unidad_2_4/trazas_gemini.jsonl).

```powershell
.\.venv\Scripts\python.exe -X utf8 ejemplo_agente_academico.py
```

Este comando no requiere clave ni red. Las trazas nuevas se guardan en
`rag/estado_local/`; la
[traza simulada histórica](../evaluaciones/unidad_2_4/trazas_simulado.jsonl)
corresponde a la Unidad 2.4. Para
repetir las tres consultas con Gemini y consumir cuota de la API:

```powershell
.\.venv\Scripts\python.exe -X utf8 ejemplo_agente_academico.py --real
```

Para ejecutar específicamente los dos turnos de la prueba de memoria, añade
`--memoria` al comando local o al comando con `--real`:

```powershell
.\.venv\Scripts\python.exe -X utf8 ejemplo_agente_academico.py --memoria
.\.venv\Scripts\python.exe -X utf8 ejemplo_agente_academico.py --memoria --real
```

En el modo predeterminado, cada ejecución agrega tres registros al archivo JSONL
correspondiente; `--memoria` agrega dos. El
modelo simulado sigue reglas programadas; solo la traza real muestra la
selección hecha por Gemini en una ejecución concreta. Las pruebas del agente
están en [`tests/test_agente_academico.py`](../tests/test_agente_academico.py) y
se incluyen en el comando general de `pytest`. En la verificación de esta
entrega pasaron **45 pruebas** sin llamadas a la API.

El [documento de límites de autonomía](limites-autonomia-agente.md)
clasifica las herramientas del catálogo como operaciones de solo lectura o cálculo,
define la revisión de trazas y un procedimiento ante respuestas inesperadas.
Las herramientas actuales no realizan escrituras ni acciones institucionales.
El historial se pierde al reiniciar el proceso. El agente de la Unidad 2.4 no
invocaba automáticamente el RAG de la Unidad 2.5; el Gate 2 añade esa
herramienta y exige una fuente observada en la respuesta factual. El corpus
sigue siendo ficticio y esto no verifica cada afirmación de forma semántica.

### Unidad 2.5: recuperación documental con RAG

El flujo de `rag/` contiene diez documentos Markdown **ficticios** con fuente
identificable. Usa `gemini-embedding-001` para indexarlos en Chroma y recuperar
fragmentos por significado. El cliente Gemini genera la respuesta a partir de
un contexto numerado; el programa comprueba que los números de cita existan.
El [diseño de la Unidad 2.5](rag-unidad-2-5.md) describe el índice, los
IDs, las métricas y sus límites. El Gate 2 lo conecta como herramienta del agente.

| Actividad | Código y evidencia | Qué se comprueba |
| --- | --- | --- |
| Chunking | `rag/indice.py`, comando `comparar` | Tamaños 150 y 500, cantidad e integridad de los chunks, sin API. |
| Embeddings e indexación | `rag/indice.py`, comando `indexar` | Embeddings reales, IDs estables, metadatos de fuente y persistencia en Chroma. |
| Recuperación y citas | `rag/consulta.py`, comando `consultar` | Búsqueda semántica, contexto numerado, citas y abstención ante información ausente. |
| Evaluación | [`casos_recuperacion.json`](../evaluaciones/unidad_2_5/casos_recuperacion.json), `rag/evaluacion.py` | 22 preguntas etiquetadas antes de consultar; precisión y recall por pregunta. |
| Latencia y costo | [`registros_latencia_costo.jsonl`](../evaluaciones/unidad_2_5/registros_latencia_costo.jsonl) | Tiempos de embedding, búsqueda y generación; tokens y costo estimado de generación. |

#### Comprobación desde un clon limpio

Primero completa la [instalación](#instalación-desde-el-repositorio) y ejecuta
estos comandos **desde la raíz del repositorio**. Las pruebas y la comparación
son locales; `indexar`, `consultar` y `evaluar` requieren `GEMINI_API_KEY` en
`.env`, acceso a la API y consumen cuota.

1. Verifica dependencias y pruebas sin usar la API:

   ```powershell
   .\.venv\Scripts\python.exe -m pip check
   .\.venv\Scripts\python.exe -m pytest tests -q
   .\.venv\Scripts\python.exe -X utf8 -m rag.cli comparar
   ```

   **Esperado:** `pip check` sin conflictos, 48 pruebas aprobadas y una
   comparación de 44 chunks con tamaño 150 frente a 10 con tamaño 500. La
   cantidad de documentos fuente es diez. Las pruebas crean carpetas
   `.rag-test-*` temporales; no son necesarias para ejecutar la aplicación,
   se intentan limpiar al finalizar y están ignoradas por Git.

   Para observar la diferencia entre corte fijo y recursivo sobre la primera
   ficha, ejecuta esta práctica adicional, también sin API:

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 -c "from rag.indice import cargar_documentos; from langchain_text_splitters import CharacterTextSplitter,RecursiveCharacterTextSplitter; texto=cargar_documentos()[0].page_content; fijo=CharacterTextSplitter(separator='',chunk_size=150,chunk_overlap=0).split_text(texto); rec=RecursiveCharacterTextSplitter(chunk_size=150,chunk_overlap=50).split_text(texto); print('fijo:',[(len(x),x[:45]) for x in fijo]); print('recursivo:',[(len(x),x[:45]) for x in rec])"
   ```

   El corte fijo puede partir una palabra; el recursivo prioriza separadores
   naturales. Para inspeccionar un embedding real antes de indexar, con la clave
   ya configurada, ejecuta:

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 -c "from rag.indice import crear_embeddings; vector=crear_embeddings().embed_query('tasa de retención'); print('dimensiones:',len(vector)); print('primeros valores:',vector[:5])"
   ```

   **Esperado:** un vector numérico no vacío. Esta última instrucción sí usa
   la API de embeddings.

2. Indexa el corpus una sola vez en el equipo donde se hará la demostración:

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 -m rag.cli indexar
   ```

   **Esperado:** `documentos: 10`, `chunks: 10` y un manifiesto en
   `rag/almacen/`. Esa carpeta está ignorada porque se puede reconstruir.
   Si ya existe, el comando se detiene para evitar duplicados; en ese caso
   continúa con el paso siguiente.

3. En otro proceso, confirma que se puede recargar el índice persistido:

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 -c "from rag.indice import cargar_indice; db=cargar_indice(); print('chunks persistidos:',len(db.get(include=[])['ids']))"
   ```

   **Esperado:** `chunks persistidos: 10`. Si cambia un documento o el modelo
   de embeddings, la carga detecta que el índice quedó desactualizado y exige
   reconstruirlo.

4. Prueba una respuesta con fuente y otra sin evidencia suficiente:

   Antes de generar texto, puedes inspeccionar los chunks y el mapa de citas
   que forman el prompt dinámico. Esta instrucción solo llama a embeddings:

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 -c "from rag.indice import cargar_indice; from rag.consulta import recuperar,formatear_contexto; docs,_=recuperar(cargar_indice(),'¿Qué significa la tasa de retención?',2); contexto,citas=formatear_contexto(docs); print(contexto); print(citas)"
   ```

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 -m rag.cli consultar "¿Cuánto cambió la aprobación entre 2024 y 2025?" --k 2
   .\.venv\Scripts\python.exe -X utf8 -m rag.cli consultar "¿Quién es el rector de la institución?" --k 2
   ```

   **Esperado:** la primera respuesta informa **6 puntos porcentuales** y cita
   `01_aprobacion.md`; la segunda reconoce que el corpus no permite identificar
   al rector. En ambas, revisa `revision_citas.invalidas: []` y compara la
   afirmación con el archivo fuente, por ejemplo `rag/corpus/01_aprobacion.md`.
   La redacción y el orden de los chunks pueden variar entre ejecuciones.

5. Evalúa el recuperador con las 22 preguntas preparadas:

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 -m rag.cli evaluar --k 2
   ```

   **Esperado:** salida con `preguntas: 22`, precisión y recall promedio, y
   un informe JSON nuevo con fecha en `evaluaciones/unidad_2_5/`. Para observar
   el efecto de `k`, repite con `--k 1` y `--k 3`. Los casos sin documento
   relevante tienen recall `null` y se excluyen de su promedio.

6. Registra latencia y costo con la misma pregunta y dos valores de `k`:

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 -m rag.cli consultar "¿Cuánto cambió la aprobación entre 2024 y 2025?" --k 2
   .\.venv\Scripts\python.exe -X utf8 -m rag.cli consultar "¿Cuánto cambió la aprobación entre 2024 y 2025?" --k 3
   Get-Content .\rag\estado_local\resumen_consultas.jsonl -Tail 2 -Encoding UTF8 | ConvertFrom-Json | Select-Object trace_id,pregunta_len,k,@{Name='tokens_entrada';Expression={$_.tokens_generacion.entrada}},@{Name='ms_total';Expression={$_.tiempos_ms.total}},usd_generacion_estimado
   ```

   **Esperado:** dos registros JSONL locales nuevos; `k=3` incorpora más contexto y
   normalmente eleva los tokens de entrada. Los tiempos y el costo varían entre
   ejecuciones. Desde la Unidad 2.7, los registros nuevos se guardan en
   `rag/estado_local/`, carpeta ignorada, con `trace_id` y `pregunta_len`, sin
   copiar pregunta ni respuesta. Los registros históricos de la Unidad 2.5
   contienen texto completo. `usd_generacion_estimado` **no incluye
   embeddings**; ese costo queda como `null` porque esta integración no
   proporciona su uso de tokens.

En la comprobación manual del 10 de noviembre de 2026 se indexaron y recargaron
10 chunks. Para las 22 preguntas, recall fue **1,000** con `k=1`, `k=2` y
`k=3`; la precisión media fue **0,909**, **0,455** y **0,303**, respectivamente.
Son resultados de este corpus pequeño: cada pregunta respondible tiene un único
chunk relevante y hay dos preguntas sin respuesta. La revisión numérica de
citas no demuestra por sí sola que cada afirmación esté respaldada por la fuente.

![Respaldo de cuatro consultas RAG con tokens de entrada, tiempo total y costo estimado de generación](pruebas_RAG.png)

La captura respalda la comparación de cuatro consultas reales; el detalle por
pregunta queda en los registros JSONL. En esa muestra, la misma pregunta usó
328 tokens de entrada con `k=2` y 448 con `k=3`.

La entrega de la Unidad 2.5 quedó publicada en `main` con el commit `d8f860e`:
incluye el código `rag/`, los diez documentos del corpus, los casos e informes
de evaluación, las dependencias, las pruebas, esta guía y
`docs/pruebas_RAG.png`. El clon no incluye `.env`, `.venv`, `rag/almacen/` ni
las carpetas `.rag-test-*`. Esas exclusiones son intencionales: el docente crea
su entorno, configura su propia clave y genera su índice local siguiendo los
pasos anteriores.

### Unidad 2.6: decisión y datasets de personalización

La unidad separa **dos casos ficticios**. El ejercicio didáctico amplía los
siete tickets de soporte de la actividad a 15 pares repartidos entre cinco
intenciones. El entregable del proyecto prepara 15 preguntas académicas,
repartidas entre `indicador`, `definicion` y `sin_datos`. Los pares enseñan un
formato de salida; no aportan hechos académicos ni sustituyen el RAG documental.

| Caso | Dataset ejecutable | Decisión fundamentada |
| --- | --- | --- |
| Ejercicio propuesto | [`ejercicio_propuesto/dataset_tuning.py`](../ejercicio_propuesto/dataset_tuning.py) | [`ejercicio_propuesto/decision_personalizacion.md`](../ejercicio_propuesto/decision_personalizacion.md) |
| Proyecto personal | [`dataset_tuning.py`](../dataset_tuning.py) | [`decision_personalizacion.md`](../decision_personalizacion.md) |

Los dos scripts usan `google-genai`, declarado directamente en
`requirements.txt`. Para reproducir la validación desde la raíz del repositorio
en PowerShell, con el entorno instalado:

```powershell
.\.venv\Scripts\python.exe -X utf8 ejercicio_propuesto\dataset_tuning.py
.\.venv\Scripts\python.exe -X utf8 dataset_tuning.py
```

El **segundo comando** es el respaldo del proyecto personal. La salida debe
mostrar `Pares válidos: 15`, cinco ejemplos por categoría, `Validación del
dataset: 0 problemas`, la detección independiente de `clave faltante` y
`entrada duplicada`, y `Resultado: 15 pares válidos y 2 pruebas rotas
detectadas.` Una captura de esa terminal, incluyendo el comando y la salida,
sirve para documentar la ejecución local. Las pruebas rotas se agregan solo a
copias temporales en memoria; los 15 pares válidos permanecen intactos.

![Ejecución local del dataset académico: 15 pares válidos, balance de cinco por categoría y dos pruebas rotas detectadas](pruebas_tunning.png)

La captura muestra el resultado del proyecto personal: 15 pares válidos,
balance uniforme entre las tres categorías, cero problemas en el dataset y
detección de una clave faltante y una entrada duplicada.

La validación es **local, sin clave, red ni costo de API**. No se llama a
`client.tunings.tune` y no se incorpora un modelo afinado al clasificador actual.
El contrato actual de la Unidad 2.3 recibe una palabra; el dataset propone
salida JSON y necesitaría una adaptación antes de integrarse. Quince pares
demuestran la preparación, pero no bastan para afirmar generalización. En la
decisión del proyecto, el método del curso da un empate provisional porque
faltan mediciones de 20 salidas reales del clasificador y un presupuesto de
entrenamiento documentado. PEFT es un candidato de estudio, no un entrenamiento
aprobado. Según la [documentación de Gemini API](https://ai.google.dev/gemini-api/docs/model-tuning),
el tuning no está disponible mediante la clave de Gemini API o AI Studio; la
[documentación del SDK](https://googleapis.github.io/python-genai/) lo sitúa en
Gemini Enterprise Agent Platform.

La Unidad 2.6 quedó publicada en `main` el 20 de noviembre de 2026 con el
commit `e082cc0`. Incluye ambos datasets, los dos documentos de decisión, la
dependencia directa `google-genai`, la guía de ejecución y la captura
`docs/pruebas_tunning.png`. La ejecución local de ambos scripts confirmó 15
pares válidos y dos pruebas negativas detectadas por caso; la suite existente
terminó con 48 pruebas aprobadas. Esta evidencia verifica la preparación de
datos, no la calidad de un modelo afinado.

### Unidad 2.7: observabilidad y matriz de riesgos

El RAG registra eventos JSON por consulta con `trace_id`, tiempos, conteos de
fragmentos, versión del prompt y consumo de generación. Un filtro examina el
contexto recuperado antes de enviarlo al modelo. Si todos los fragmentos se
descartan, la respuesta reconoce la falta de evidencia sin consumir generación.
El ejemplo local permite comprobar dos consultas y sus trazas sin red ni clave:

```powershell
.\.venv\Scripts\python.exe -X utf8 ejemplo_observabilidad_2_7.py
.\.venv\Scripts\python.exe -X utf8 matriz_riesgos_2_7.py
.\.venv\Scripts\python.exe -X utf8 -m rag.supervision_prompts versiones
.\.venv\Scripts\python.exe -m pytest -q tests/test_unidad_2_7.py
```

La matriz ejecutable contiene seis riesgos concretos con puntaje, mitigación,
sensibilidad al límite y supervisión para los riesgos altos y críticos. El
prompt RAG conserva las versiones `v1` y `v2`; el punto de supervisión pausa una
propuesta antes de cambiar la versión activa local y permite aprobar o rechazar.
La guía [docs/unidad-2-7-observabilidad-riesgos.md](unidad-2-7-observabilidad-riesgos.md)
explica los comandos, los campos registrados, la revisión humana y los límites
del filtro. La nueva traza evita copiar pregunta y respuesta completas al
archivo de resumen; los registros históricos de la Unidad 2.5 sí las contienen
y se deben revisar antes de compartirlos.

La Unidad 2.7 quedó publicada en `main` el 25 de noviembre de 2026 con el
commit `46dda14`. La entrega incluye el ejemplo local, la integración de trazas
y filtro en el RAG, el versionado y la supervisión de prompts, la matriz de
riesgos, las pruebas y esta documentación. La verificación local terminó con
54 pruebas aprobadas y `pip check` sin incompatibilidades; no se realizó una
consulta real a Gemini para validar esta unidad.

### Gate 2: agente académico integrado

El agente es la entrada para preguntas académicas en lenguaje natural. Elige
herramientas de cálculo y catálogo o consulta el RAG documental; devuelve una
respuesta factual solo si incluye una fuente observada. El RAG filtra
fragmentos sospechosos antes del prompt y relaciona su traza con la del agente.
Una respuesta sin fuente se sustituye por una abstención. El catálogo y el
corpus siguen siendo ficticios.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -X utf8 ejemplo_agente_academico.py
.\.venv\Scripts\python.exe -X utf8 -m rag.cli indexar
.\.venv\Scripts\python.exe -X utf8 ejemplo_agente_academico.py --real --pregunta "¿Qué documento explica la tasa de aprobación?"
```

Las dos últimas líneas requieren `GEMINI_API_KEY` en `.env` y consumen cuota;
`indexar` se usa solo si aún no existe el índice. Tras cambiar un documento del
corpus se ejecuta `python -m rag.cli actualizar` para sincronizar los chunks
afectados. Las trazas nuevas quedan en `rag/estado_local/`, carpeta ignorada.
La guía [docs/gate2-agente-academico.md](gate2-agente-academico.md)
explica el recorrido, la evidencia reproducible y los límites de citación y
consumo. Las pruebas de Gate recorren también Chroma, filtro, herramienta y
respuesta del agente sin llamadas a la API.

En la verificación del 25 de noviembre de 2026, una consulta real eligió
`consultar_documento` y `consultar_fuente`, respondió con `FICHA-A` y una cita
RAG válida, y dejó trazas relacionadas. La actualización del índice no encontró
cambios en sus diez chunks. La suite completa terminó con 62 pruebas aprobadas.

Para una captura breve del Gate 2 con Gemini, usa
[`ejemplo_gate2_gemini.py`](../ejemplo_gate2_gemini.py), ubicado en la **raíz del
proyecto**. Ejecuta dos casos en una sola terminal: un dato disponible y una
pregunta por el rector, ausente de las fuentes ficticias. El script comprueba
fuente y abstención:

```powershell
.\.venv\Scripts\python.exe -X utf8 ejemplo_gate2_gemini.py
```

Requiere `.env` con `GEMINI_API_KEY` y el índice ya creado; consume cuota. Los
eventos JSON quedan en `rag/estado_local/` para que la salida de la terminal sea
legible en la captura.

![Primer ensayo del agente: el segundo caso dice que falta evidencia, pero aparece como respondida y el ensayo solicita revisión](pruebas_agente.png)

La captura registra el **primer ensayo** y el fallo que permitió detectar: el
modelo citó documentos sobre los límites del corpus mientras se abstenía, y el
agente lo marcó como `respondida`. El flujo ya clasifica esa negativa como
`sin_evidencia` y elimina las fuentes como respaldo de una respuesta inexistente.
Una nueva ejecución real de los mismos dos casos terminó con `Ensayo: correcto`.
Para usar la imagen como evidencia final del Gate, hay que reemplazarla por una
captura de esa ejecución corregida.

### Unidad 3.1: diseño funcional del proyecto final

La [Ficha de Diseño Funcional](ficha_diseno_funcional.md) concreta el caso
para el perfil Backend / Integración de APIs. El MVP recibe preguntas mediante
un servicio, consulta variaciones del catálogo ficticio y definiciones del
corpus, muestra fuentes y se abstiene cuando falta evidencia. La
[arquitectura propuesta](diagrama_arquitectura_u3_1.png) aprovecha el
agente y el RAG del Gate 2. La ficha planificó FastAPI y Docker; FastAPI se
implementó en U3.2 y el empaquetado de Docker se preparó en U3.3.

El plan usa 20 horas disponibles (2 horas diarias durante 10 días): 10 horas
para construcción, 6 para pruebas, documentación y defensa, y 4 como margen de
imprevistos. Los [diez casos de aceptación](casos_aceptacion_u3_1.md)
fijan los resultados esperados antes de evaluar el futuro servicio. Para revisar
la coherencia de la ficha sin clave de API ni llamadas de red, desde la raíz:

```powershell
python -X utf8 presupuesto_alcance.py
python -X utf8 verificar_ficha.py
python -X utf8 resumen_ficha.py
python -X utf8 verificar_ficha_completa.py
```

El presupuesto confirma que los imprescindibles caben en 10 horas de
construcción. El resumen muestra 4 RF imprescindibles, 3 RNF, 7 criterios y 5
hitos que suman 16 horas, sin requisitos ni criterios sueltos. El verificador
completo confirma la coherencia formal y avisa que la
[autorrevisión inicial](revision_alcance.md) debe repetirse después de al
menos un día para cumplir la pauta de la actividad. Estas comprobaciones
validan el diseño documental; la comprobación del servicio se documenta en U3.2.
La calidad del modelo sigue pendiente; la ejecución del contenedor se verificó
en U3.3.

### Unidad 3.2: servicio FastAPI y pruebas HTTP

El servicio ya expone cuatro rutas: `GET /salud`, `POST /consulta`,
`GET /indicadores/{nombre}` y `GET /fuentes/{fuente_id}`. Los modelos de Pydantic
definen las entradas y salidas; `/docs`, `/redoc` y `/openapi.json` muestran el
contrato. Los errores 404, 405, 422 y 503 tienen una forma uniforme y no
repiten el valor enviado. La [guía de U3.2](unidad-3-2-fastapi.md) describe
la estructura, los comandos y sus límites.

El modo predeterminado `SERVICIO_MODO=local` usa el catálogo y los documentos
ficticios de forma determinista, sin clave ni llamadas a Gemini. Sigue estos
pasos desde la raíz del repositorio en PowerShell:

1. **Prepara el entorno** en la primera terminal. `Test-Path` debe devolver
   `True` y el verificador debe terminar con `Importaciones correctas`.

   ```powershell
   Test-Path .\servicio\main.py
   .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
   $env:SERVICIO_MODO = "local"
   .\.venv\Scripts\python.exe -X utf8 verificar_fastapi.py
   ```

2. **Comprueba el servicio sin servidor.** El verificador debe cumplir 8 de 8
   comprobaciones y la suite completa debe aprobar 83 pruebas.

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 verificar_servicio.py
   .\.venv\Scripts\python.exe -X utf8 -m pytest -q
   ```

3. **Inicia FastAPI** en esa terminal y déjala abierta. Visita
   `http://127.0.0.1:8000/docs` para explorar las cuatro rutas y sus esquemas.

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 -m uvicorn servicio.main:app --host 127.0.0.1 --port 8000
   ```

4. **Prueba las rutas** desde una segunda terminal, también en la raíz. La
   consulta debe devolver 68 % en 2024, 74 % en 2025, una subida de 6 puntos
   porcentuales y la fuente ficticia `FICHA-A`.

   ```powershell
   $env:SERVICIO_MODO = "local"
   $cuerpo = @{ pregunta = "¿Cómo cambió la tasa de aprobación entre 2024 y 2025?"; session_id = "demo-01" } | ConvertTo-Json
   Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/consulta -ContentType "application/json; charset=utf-8" -Body ([System.Text.Encoding]::UTF8.GetBytes($cuerpo))
   Invoke-RestMethod http://127.0.0.1:8000/salud
   Invoke-RestMethod "http://127.0.0.1:8000/indicadores/aprobacion?periodo=2025"
   Invoke-RestMethod http://127.0.0.1:8000/fuentes/FICHA-A
   ```

   La captura muestra Swagger y estas consultas manuales en modo local:

   ![Swagger con las cuatro rutas FastAPI y respuestas manuales del modo local](pruebas_routes_fastapi.png)

5. **Ejecuta los casos por HTTP real** en la segunda terminal. Ambos comandos
   deben informar 16 de 16 casos cumplidos. El segundo actualiza
   [el registro de pruebas](registro_pruebas.md) con los resultados de la
   ejecución dentro del proceso y contra Uvicorn.

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 cliente_externo.py
   .\.venv\Scripts\python.exe -X utf8 registrar_pruebas.py
   ```

6. **Detén el servidor** con `Ctrl+C` en la primera terminal.

El modo opcional `SERVICIO_MODO=gemini` llama al agente del Gate 2; requiere
clave e índice, consume cuota y debe evaluarse por separado. La captura y el
registro anteriores validan el contrato HTTP local. La calidad de las respuestas
del modelo sigue pendiente. El arranque en contenedor se verificó en U3.3.

## Unidad 3.3: Docker y Compose

La [guía de U3.3](unidad-3-3-docker.md) analiza el core, los ejercicios,
la evidencia y los límites. La API y una interfaz mínima se construyen como
imágenes separadas. La interfaz llama a la API por `http://api:8000` dentro de
Compose. Los dos servicios usan datos ficticios en el modo predeterminado.

La siguiente captura muestra la interfaz respondiendo sin evidencia a una
pregunta fuera del corpus y el arranque de la composición en Docker Desktop.
Las comprobaciones automáticas de la imagen y la pila se resumen en la guía.

![Interfaz del asistente y arranque de Docker Compose](pruebas_docker.png)

## Requisitos

- Docker con Compose y motor activo. Comprueba `docker --version`, `docker ps`
  y `docker compose version`.
- Puertos 8000 y 8080 libres en el equipo. El verificador de imagen usa 8099.
- Python 3.14 y `requirements-dev.txt` solo para ejecutar los verificadores
  locales; el arranque con Compose instala sus propias dependencias.

## Configuración

En PowerShell, desde la raíz del repositorio:

```powershell
Copy-Item .env.example .env
```

`SERVICIO_MODO=local` reproduce los 16 casos sin red ni clave. Para el modo
`gemini`, cambia `SERVICIO_MODO=gemini` y asigna `GEMINI_API_KEY` en `.env`,
obtenida de tu cuenta de Gemini. Es un secreto: no se sube a Git ni se copia a
la imagen. `GEMINI_MODEL` selecciona el modelo; las variables opcionales
`GEMINI_PRECIO_ENTRADA_POR_MILLON` y `GEMINI_PRECIO_SALIDA_POR_MILLON` se
completan juntas cuando se cambia el modelo. Para crear el índice RAG del modo
Gemini, ejecuta `docker compose run --rm api python -m rag.cli indexar` tras
configurar la clave. Ese paso consume cuota. El volumen `indice_rag` conserva
el índice; el modo local no lo necesita.

## Cómo arrancar

```powershell
docker compose config --quiet
docker compose up -d --build
```

La API queda en http://127.0.0.1:8000/docs y la interfaz en
http://127.0.0.1:8080. Compose espera a que `/salud` de la API esté sano antes
de iniciar la interfaz.

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` en estado `healthy`.
2. Abre http://127.0.0.1:8080 y pregunta «¿Cómo cambió la tasa de aprobación
   entre 2024 y 2025?». Debe aparecer una respuesta y la fuente `FICHA-A`.
3. `http://127.0.0.1:8000/salud` debe informar `modo: local` si no cambiaste
   la configuración y `clave_gemini: sin_clave` si no agregaste una clave.
   `http://127.0.0.1:8000/docs` debe listar cuatro rutas.
4. Con Python y las dependencias de desarrollo instaladas, ejecuta:

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 verificar_dockerfile.py
   .\.venv\Scripts\python.exe -X utf8 verificar_dockerfile.py interfaz/Dockerfile
   .\.venv\Scripts\python.exe -X utf8 buscar_secretos.py asistente-academico/api:0.3.3
   .\.venv\Scripts\python.exe -X utf8 verificar_imagen.py asistente-academico/api:0.3.3
   .\.venv\Scripts\python.exe -X utf8 cliente_externo.py http://127.0.0.1:8000
   ```

   Los Dockerfiles deben cumplir 7/7 reglas; la imagen, 6/6 comprobaciones;
   los secretos, 5/5; y la tabla HTTP, 16/16 casos. Ejecuta
   `.\.venv\Scripts\python.exe -X utf8 verificar_stack.py` con la composición
   apagada: la construye, comprueba ambos servicios y la apaga al terminar.
   Tras la revisión por otra persona, ejecuta
   `.\.venv\Scripts\python.exe -X utf8 verificar_entrega.py`. Debe cumplir
   7/7 cuando la composición, la imagen y la revisión estén verificadas.

## Cómo detener

```powershell
docker compose down
```

El volumen del índice permanece. Para eliminarlo, usa `docker compose down -v`
solo cuando ya no necesites el índice generado.

## Problemas frecuentes

- Si `docker` no se reconoce, instala Docker Desktop y abre una terminal nueva.
  Si `docker ps` falla, espera a que el motor esté activo.
- Si el puerto 8000, 8080 o 8099 está ocupado, cierra el proceso que lo usa o
  cambia el puerto del host en `compose.yaml` y en los comandos del verificador.
- Si la interfaz devuelve 502, inspecciona `docker compose logs api` y confirma
  que `api` está sano. La dirección interna debe ser `http://api:8000`.
- Si cambias `.env`, recrea los contenedores con `docker compose up -d --force-recreate`.
  `/salud` confirma el modo; la clave nunca se muestra.

## Verificación cruzada

El [registro de U3.3](verificacion_cruzada.md) contiene los seis criterios
para que otra persona pruebe el despliegue desde un clon limpio. La revisión
independiente queda pendiente hasta que exista una ejecución real.

## Unidad 3.4: integración de extremo a extremo

Los [16 escenarios](../escenarios.py) entran por `POST /consulta` de la interfaz
en el puerto 8080. Incluyen los diez casos fijos de U3.1, variantes, entradas
inválidas y controles. La API consulta el catálogo y corpus ficticios en modo
local. El [registro de ejecución](registro_ejecucion.md) identifica las
imágenes, los resultados y los límites de esta corrida simulada.

- [Pruebas parciales](pruebas_parciales.md) de catálogo, consulta local,
  configuración y adaptación del agente.
- [Bitácora de ajustes](bitacora_ajustes.md) con dos mejoras medidas sobre
  los mismos escenarios: 13/16 → 15/16 → 16/16.
- [Ejercicios de los bloques 39 a 41](../ejercicios/u3.4/README.md) con prácticas
  de aislamiento, diagnóstico, ejecución y revisión de evidencia.

Desde la raíz, con Docker activo, las dependencias de desarrollo instaladas
y `SERVICIO_MODO=local`, ejecuta:

```powershell
docker compose up -d --build --wait
.\.venv\Scripts\python.exe -X utf8 verificar_parciales.py
.\.venv\Scripts\python.exe -X utf8 ejecutar_escenarios.py --dos-veces
.\.venv\Scripts\python.exe -X utf8 verificar_ejecucion.py
```

Tras confirmar el código, el autor puede ejecutar
`python registrar_ejecucion.py --confirmar-git` y después
`python verificar_registro.py --confirmar-git` desde el entorno virtual.
Esa opción vincula la evidencia con el commit. Con solo cambios en el registro,
la evidencia sigue vigente. Finaliza con `docker compose down`.

**Evidencia visual de U3.4.** La interfaz muestra una baja de 2 puntos
porcentuales en la tasa de retención al consultar de 2025 a 2024 y cita
`FICHA-C`. La terminal muestra ambos servicios de Compose en estado `healthy`
y el verificador con 16 de 16 escenarios y 5 de 5 comprobaciones cumplidas.

![Consulta de retención en la interfaz y verificación de los 16 escenarios de U3.4](respaldo_ajustes_3.4.png)

## Unidad 3.5 — QA, seguridad y validación

La [matriz de pruebas](matriz_pruebas.md) cubre los cuatro requisitos
imprescindibles de la ficha con nueve casos válidos, inválidos y de borde.
El [registro de sondas](registro_alucinaciones.md) documenta lo que el agente
bloquea y los casos que requieren revisión humana. La [matriz de riesgos](matriz_riesgos.md)
enlaza cada mitigación con sus pruebas y muestra el riesgo residual.

![Matriz de QA con los nueve casos, sus requisitos y los resultados HTTP](matriz_qa_u3_5.svg)

Desde la raíz, con las dependencias de desarrollo instaladas, ejecuta:

```powershell
.\.venv\Scripts\python.exe -X utf8 verificar_riesgos.py
```

El comando usa FastAPI en memoria y dobles del modelo. La [evidencia de la
corrida sin Docker](evidencia_u3_5.md) registra el aislamiento y los
resultados. Usa `--escribir` para regenerar los informes después de cambiar
las pruebas. Los [ejercicios de los bloques 42 y 43](../ejercicios/u3.5/README.md)
incluyen diagnóstico y revisión de límites.

La captura muestra **19 pruebas aprobadas**, **6/6 controles de la matriz**,
**6/6 controles de riesgos** y **0 intentos externos** durante la verificación.

![Salida del verificador de U3.5 con los controles aprobados y el resultado del aislamiento](repaldo_pruebas_3.5.png)

## Historial de versiones y avances

Las filas con ID proceden de commits publicados. Desde el cierre técnico del
Gate 1, los avances se presentan por módulo y unidad; los números de unidad no
son etiquetas de Git:

| Etapa | Fecha | Avance | Commits |
| --- | --- | --- | --- |
| Módulo 1 · Core | 2026-10-09 | Creación de la estructura inicial, plantilla de entorno y reglas de exclusión. | `98ce847` |
| Módulo 1 · Core | 2026-10-11 | Configuración de dependencias y respaldo de la prueba en Postman. | `174ef9d`, `92464a2`, `7229804` |
| Módulo 1 · Core | 2026-10-12 | Primera versión del consumo del servicio y ejercicio de error de red. | `377bf63` |
| Módulo 1 · Core | 2026-10-16 | Refactorización del cliente, manejo de excepciones y comentarios sobre responsabilidades. | `7251cd2`, `34b9054` |
| Módulo 1 · Core | 2026-10-19 | Incorporación del diagrama de arquitectura. | `9419341` |
| Módulo 1 · Core | 2026-10-20 | Medición de tokens y costo, actualización del diagrama y documentación de la elección del modelo. | `75d9cef`, `4f7d490` |
| Módulo 1 · Core | 2026-10-23 | Primer banco de prompts, validación JSON y prueba de consistencia. El banco vigente se adaptó después al caso académico. | `a6fcc4d` |
| Módulo 1 · Gate 1 | 2026-10-23 | Verificación técnica, dependencias reproducibles y documentación de instalación y ejecución. | `666f827`, `80b7cae`, `b13e9be`, `ec7d86e`, `8ec48e9` |
| Módulo 2 · Core | 2026-10-30 | Vinculación de la base del Gate 1 con la visión del asistente académico. | `8446984` |
| Módulo 2 · Core | 2026-10-30 | Integración del cliente modular, pruebas unitarias y ejemplo académico simulado. | `89af54b` |
| Módulo 2 · Core | 2026-10-30 | Actualización del historial del README para distinguir el Gate 1 de los avances del Módulo 2. | `48f021b`, `a59220f` |
| Módulo 2 · Core | 2026-10-30 | Evaluación de 20 respuestas académicas con métricas, pruebas y revisión manual documentada. | `f66ea30` |
| Módulo 2 · Unidad 2.3 | 2026-11-02 | Orquestación académica con LangChain, adaptación del banco de prompts, pruebas y captura de ejecución. | `d87634f` |
| Módulo 2 · Unidad 2.4 | 2026-11-08 | Agente académico con cuatro herramientas, memoria por sesión, trazas de Gemini, pruebas y documentación de autonomía; actualización del README. | `67f855a` |
| Módulo 2 · Unidad 2.4 | 2026-11-09 | Ajuste del uso de memoria del agente entre sesiones y actualización de su evidencia. | `52f46e7` |
| Módulo 2 · Unidad 2.5 | 2026-11-16 | RAG con diez documentos ficticios, Chroma persistente, citas, evaluación de 22 preguntas, registro de latencia y costo estimado, pruebas, guía y captura de respaldo. | `d8f860e` |
| Módulo 2 · Unidad 2.6 | 2026-11-20 | Dos datasets ficticios de 15 pares con balance y validación, dos pruebas negativas por caso, decisiones de personalización fundamentadas y captura de ejecución local. | `e082cc0` |
| Módulo 2 · Unidad 2.7 | 2026-11-25 | Trazas JSON del RAG, filtro de inyección, consumo por consulta, versionado y aprobación local de prompts, matriz de seis riesgos, ejemplo sin API y pruebas. | `46dda14` |
| Módulo 2 · Gate 2 | 2026-11-29 | Agente académico integrado con RAG documental, actualización del índice, abstención sin evidencia, trazas relacionadas, pruebas y guía de reproducción. | `51c5a23` |
| Módulo 3 · Unidad 3.1 | 2026-12-01 | Ficha funcional, arquitectura propuesta, casos de aceptación, presupuesto y autorrevisión inicial. | `54c2a21` |
| Módulo 3 · Unidad 3.2 | 2026-12-04 | API FastAPI de cuatro rutas, contratos y errores tipados, 16 casos internos y HTTP, registro y captura de rutas. | `5f25d05` |
| Módulo 3 · Unidad 3.3 | 2026-12-13 | Dos imágenes Docker y composición API + interfaz, controles de secretos, 16 casos HTTP en contenedor y captura de ejecución. Revisión cruzada pendiente. | `87cbb60` |
| Módulo 3 · Unidad 3.4 | 2026-12-13 | Pruebas parciales, 16 escenarios por la interfaz en Compose, dos ajustes medidos y registro de ejecución. | `e5db97c` |
| Módulo 3 · Unidad 3.5 | 2026-12-13 | Matriz de QA, sondas de fundamentación, mitigaciones verificadas y evidencia de ejecución sin Docker. | `ddfe984` |
| Módulo 3 · Unidad 3.6 | 2026-12-13 | README técnico, referencia de API verificable, decisiones, limitaciones y preparación de la entrega. | `161508` |

## Alcance de los resultados

Todas las cifras y fuentes académicas del repositorio son ficticias. Antes de
usar respuestas para apoyar decisiones reales se necesitan fuentes autorizadas,
control de acceso, verificación programática de datos y citas, y evaluación con
casos institucionales. Los costos mostrados son estimaciones basadas en los
tokens reportados por la API, no cargos facturados.
