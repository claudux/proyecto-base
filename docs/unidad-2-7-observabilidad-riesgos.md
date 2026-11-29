# Unidad 2.7: observabilidad, supervisión y matriz de riesgos

## Alcance

La unidad instrumenta el RAG académico ficticio de la Unidad 2.5. El ejemplo
local reproduce recuperación, descarte y generación simulada sin credencial ni
red. El flujo real sigue usando el índice Chroma y `ClienteGemini`; una consulta
real consume cuota. La matriz describe el prototipo actual y se debe revisar si
se incorporan fuentes institucionales o herramientas nuevas.

## Flujo observable

`rag.consulta.procesar_consulta` crea un `trace_id` nuevo con `contextvars` y lo
restablece al terminar, incluso ante errores. Emite un JSON por evento con hora
UTC, nivel, nombre del evento y campos permitidos. Las etapas son consulta,
recuperación, filtro, consumo y finalización. El filtro examina cada fragmento
antes de construir el prompt; registra su ID y códigos de patrón, sin el texto.
El prompt de sistema se entrega al cliente por `system_instruction` y el
contexto queda delimitado como dato. Si ningún fragmento pasa el filtro, el
flujo se abstiene sin llamar al modelo.

En consultas reales, los eventos se emiten por stderr y se conservan en
`rag/estado_local/eventos_rag.jsonl`, separados del resultado de la CLI. Esa
carpeta local está ignorada; se debe restringir su acceso y definir su
retención antes de usar datos reales. En pruebas, el logger se dirige a un
flujo en memoria y no crea ese archivo.

El registro de resumen en `rag/estado_local/resumen_consultas.jsonl`
guarda IDs, conteos, tiempos, versión y huella del prompt, citas y uso de
generación. Las consultas nuevas no guardan pregunta ni respuesta completas.
El resultado que devuelve la función y muestra la CLI sí contiene ambas para
atender la consulta; se debe manejar con las mismas restricciones que cualquier
dato de entrada. Los archivos históricos de `evaluaciones/unidad_2_5/` conservan texto
completo de ejemplos ficticios: revisar ese historial antes de distribuirlo o
reutilizar este patrón con datos personales. Los IDs de fragmento también
pueden revelar información si se crean a partir de datos personales; este
corpus usa nombres de archivo controlados.

`tokens_generacion` y `usd_generacion_estimado` proceden del registro de costos
del cliente existente. Cuando no se llama al modelo, o el generador simulado no
entrega uso, los valores son `null`. `usd_embeddings` permanece `null`: no se
debe sumar el costo de generación como si fuera el total del RAG. Las citas
inválidas y respuestas sin cita se observan, pero su verificación numérica no
demuestra respaldo semántico de cada afirmación.

El detector usa pocos patrones específicos en español e inglés. Puede omitir
ataques reformulados y marcar como sospechoso un texto legítimo sobre seguridad.
La separación de roles, los delimitadores, el filtro y la revisión humana
reducen el riesgo, sin garantizar que toda inyección sea detectada. No se añade
automáticamente un fragmento descartado al corpus aceptado: una persona debe
revisar su procedencia y contenido.

## Ejecución local sin API

Desde la raíz del repositorio, con las dependencias instaladas:

```powershell
.\.venv\Scripts\python.exe -X utf8 ejemplo_observabilidad_2_7.py
.\.venv\Scripts\python.exe -X utf8 matriz_riesgos_2_7.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_unidad_2_7.py
```

El ejemplo produce dos `trace_id` diferentes. Cada traza contiene recuperación
de dos fragmentos, descarte de `nota-inyectada:0`, un fragmento aceptado,
210 tokens de entrada, 18 de salida y costo **simulado** de USD 0,000108. La
respuesta cita `[1]`. La matriz imprime seis riesgos ordenados por puntaje.
Las pruebas cubren también abstención, falta de uso, errores sin texto sensible
en logs, aprobación, rechazo y recuperación de un punto pendiente tras reabrir
SQLite. No se necesita una captura de pantalla: los comandos y las pruebas son
reproducibles desde un clon limpio.

## Versiones y aprobación del prompt

`rag/prompts_versionados.py` conserva la instrucción original de la Unidad 2.5
como `v1` y la instrucción ampliada como `v2`, con fecha, responsable declarado,
motivo y SHA-256 del texto exacto. `v2` es el valor inicial del nuevo código;
esto no representa una aprobación histórica. El cambio entre ambas se puede
inspeccionar con `diff_prompts()` o con:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m rag.supervision_prompts versiones
```

Para ensayar el punto de supervisión, primero se propone `v1` como reversión:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m rag.supervision_prompts proponer v1
.\.venv\Scripts\python.exe -X utf8 -m rag.supervision_prompts pendiente THREAD_ID
.\.venv\Scripts\python.exe -X utf8 -m rag.supervision_prompts resolver THREAD_ID --rechazar --aprobador "Revisor local"
```

Se sustituye `THREAD_ID` por el identificador devuelto en `proponer`. La
versión activa sigue siendo `v2` después del rechazo. Para probar aprobación,
se crea una propuesta nueva con otro `thread_id` y se usa `--aprobar` después
de revisar el texto, el diff y la huella. Solo ese camino escribe la versión
activa. No se debe reusar un identificador resuelto.

LangGraph pausa con `interrupt()` antes del cambio y SQLite conserva el estado
entre procesos. `rag/estado_local/` contiene el checkpointer, la versión activa
local y un JSONL de decisiones; la carpeta se ignora para que el clon empiece
en `v2`. Este mecanismo es una demostración local: el nombre de quien aprueba
es autodeclarado, sin autenticación, control de acceso ni protección contra
dos administradores simultáneos. Antes de operar en producción se necesitan
esas garantías y una política de conservación del registro.

## Matriz y revisión

`matriz_riesgos_2_7.py` define seis riesgos del sistema actual. Multiplica
probabilidad por impacto, ambos de 1 a 5, y aplica cortes fijos: 1–3 BAJO,
4–8 MEDIO, 9–14 ALTO y 15–25 CRITICO. `al_limite` indica que variar un punto
en cualquiera de las dos estimaciones cambia la categoría. Son juicios de
prioridad, no frecuencias medidas. Cada riesgo ALTO o CRITICO tiene un punto
de supervisión y una persona o rol responsable. La matriz contiene controles
ya implementados y actividades manuales explícitas; una revisión manual no se
presenta como un control automático.

Antes de usar datos reales, el responsable de datos debe revisar los registros
históricos, los permisos de acceso y la retención. Antes de confiar en una
respuesta externa, el revisor académico debe comprobar cada afirmación frente
a la fuente. La Unidad 2.5 rechazaba un índice desactualizado; la integración
del Gate 2 añadió `rag.cli actualizar` para sincronizar cambios de documentos.
Un cambio de modelo de embeddings o chunking sigue requiriendo reconstrucción.
