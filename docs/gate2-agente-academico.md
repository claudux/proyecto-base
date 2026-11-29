# Gate 2: agente académico integrado

## Entrada del servicio

La entrada principal es `AgenteAcademico.consultar(pregunta, session_id)`. El
agente conserva contexto durante el proceso y elige entre cuatro herramientas
del catálogo ficticio y `consultar_documento`. Esta última llama al RAG de las
Unidades 2.5 y 2.7: índice Chroma persistente, recuperación, filtro previo al
prompt, generación y revisión de números de cita. El agente devuelve respuesta,
fuentes, `trace_id`, trazas RAG relacionadas, tiempo total, tokens y costos
estimados de generación cuando el proveedor informa uso. El costo del agente
y el del RAG se muestran por separado; un dato faltante queda como `null`.
No se mezclan cifras institucionales reales:
el catálogo y el corpus son demostraciones ficticias.

Una respuesta factual solo se entrega si su texto incluye un identificador de
fuente observado en las herramientas. Si falta evidencia o falla una etapa, el
agente se abstiene y registra un estado, sin copiar la pregunta al archivo de
trazas. Esta comprobación valida procedencia visible, no la veracidad de cada
frase; antes de usar una respuesta fuera de la demostración hay que confrontarla
con su fuente. El RAG consume una llamada de generación adicional cuando se
usa como herramienta; los tokens del agente y del RAG se registran por separado.
Una negativa explícita se clasifica como `sin_evidencia` aunque el modelo cite
documentos que describen los límites del corpus. Esa detección usa frases
conocidas y debe revisarse si cambia el estilo de respuesta del modelo.
El costo de embeddings sigue sin medición y no se presenta un costo total
facturado.

## Instalación y ejecución desde un clon

Ejecutar desde la raíz del proyecto en PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -X utf8 ejemplo_agente_academico.py
```

El último comando demuestra tres preguntas sobre el catálogo sin red. Para
consultar documentos, configurar `GEMINI_API_KEY` en `.env`, indexar una vez y
usar la misma entrada del agente. Estas operaciones consumen cuota de Gemini:

```powershell
Copy-Item .env.example .env
# Editar .env y completar GEMINI_API_KEY antes de continuar.
.\.venv\Scripts\python.exe -X utf8 -m rag.cli indexar
.\.venv\Scripts\python.exe -X utf8 ejemplo_agente_academico.py --real --pregunta "¿Qué documento explica la tasa de aprobación?"
```

El archivo `ejemplo_gate2_gemini.py` está en la raíz del repositorio. Para
mostrar dos casos reales consecutivos en una captura de terminal, con el índice
ya creado:

```powershell
.\.venv\Scripts\python.exe -X utf8 ejemplo_gate2_gemini.py
```

El caso positivo pregunta por la aprobación de 2025 y debe citar `FICHA-A`;
el negativo pregunta por el rector, ausente del catálogo y el corpus, y debe
abstenerse sin fuente. El script marca `Ensayo: correcto` solo cuando ambos
criterios se cumplen. Usa dos sesiones independientes y guarda una traza local
sin preguntas completas en `rag/estado_local/gate2_gemini.jsonl`. Requiere
`GEMINI_API_KEY` y consume cuota; la redacción exacta puede variar entre
ejecuciones.

La imagen `docs/pruebas_agente.png` conserva un ensayo previo: el modelo se
abstuvo, pero el agente marcó el caso como respondido porque había citado
documentos de límites. Se corrigió esa clasificación y una nueva ejecución
real de ambos casos terminó con `Ensayo: correcto`. La imagen debe renovarse
antes de presentarla como captura final del Gate.

`rag/almacen/` está ignorado y no viene en el clon. Si cambia un documento del
corpus, `rag.cli actualizar` agrega, actualiza o retira únicamente los chunks
necesarios; no duplica los intactos. Si cambia el modelo de embeddings o el
chunking, el comando se detiene: corresponde reconstruir el índice completo.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m rag.cli actualizar
```

Los eventos y resúmenes nuevos quedan en `rag/estado_local/`, carpeta ignorada.
Los JSONL de `evaluaciones/unidad_2_4/` son evidencia histórica con texto
ficticio completo y no se usan como destino de nuevas consultas. No se debe
publicar `.env`, `rag/almacen/` ni `rag/estado_local/`.

## Ensayo del Gate

`tests/test_gate2_agente.py` recorre pregunta, selección de herramienta RAG,
respuesta con fuente y vínculo de trazas, sin usar una clave real. También
comprueba abstención ante una respuesta documental sin cita y que un correo de
prueba no llegue al JSONL. `tests/test_gate2_indice.py` comprueba agregados,
modificados y retirados de la sincronización incremental. La suite completa
incluye las pruebas de aprobación y rechazo del prompt, el filtro y las
métricas de recuperación de las unidades previas.

El 25 de noviembre de 2026 se ejecutó además una consulta real desde el
agente sobre el documento que explica la aprobación. Gemini eligió
`consultar_documento` y `consultar_fuente`; la respuesta citó `FICHA-A` y el
fragmento `[1]` del RAG. La traza del agente registró 15.429,46 ms,
2.266 tokens de entrada y 94 de salida. La traza RAG vinculada registró
4.325,88 ms, 366 tokens de entrada, 92 de salida y USD 0,0003398 de
generación estimada. Es una sola corrida, no una medición de desempeño promedio.
Los archivos de traza permanecen locales en `rag/estado_local/`. La ejecución
de `rag.cli actualizar` sobre el índice vigente informó diez chunks y cero
agregados, modificados o retirados. La suite completa terminó con 62 pruebas
aprobadas y `pip check` sin incompatibilidades.

Una segunda consulta real sobre la tasa de aprobación de 2025 usó solo
`consultar_indicador`, citó `FICHA-A` y registró un costo estimado del modelo
del agente de USD 0,0005392. El valor no incluye embeddings ni representa un
cargo facturado.

Los cuatro criterios no compensables se revisan así:

| Criterio | Evidencia local | Límite |
| --- | --- | --- |
| Pipeline completo | Ensayo local con Chroma y consulta real desde el agente. | El ensayo real depende de API e índice generado. |
| Fuente en respuesta | El agente se abstiene si no observa una fuente citada. | No valida semánticamente cada afirmación. |
| Logs sin texto sensible | Prueba con correo de ejemplo y trazas nuevas resumidas. | Revisar aparte los archivos históricos antes de compartirlos. |
| Supervisión humana | `rag.supervision_prompts` pausa, conserva y resuelve propuestas en SQLite. | El aprobador local es autodeclarado. |

La decisión operativa de personalización sigue siendo RAG para conocimiento
documental y herramientas para datos estructurados. El candidato PEFT de la
Unidad 2.6 pertenece al clasificador experimental, no está entrenado ni forma
parte del agente entregado. El README mantiene las guías antiguas como
evidencia del aprendizaje; este archivo identifica la entrada vigente del Gate.
