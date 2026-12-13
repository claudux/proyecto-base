# Unidad 3.2: servicio FastAPI del asistente académico

## Objetivo y relación con el proyecto

El servicio expone el catálogo y el corpus ficticios del Gate 2 mediante cuatro rutas. La ficha de U3.1 pedía un punto de entrada HTTP; esta unidad entrega ese contrato y su verificación. La demostración reproducible usa `SERVICIO_MODO=local` (valor predeterminado), sin clave ni llamadas al modelo. `SERVICIO_MODO=gemini` conecta `POST /consulta` con `AgenteAcademico` y el RAG existentes; requiere clave, índice local y cuota de Gemini, y no forma parte de la evidencia automatizada de esta unidad.

| Ruta | Función | Resultado normal |
| --- | --- | --- |
| `GET /salud` | Confirma que el proceso HTTP responde e informa el modo. | 200, estado y tipo de datos. |
| `POST /consulta` | Responde una pregunta o declara falta de evidencia. | 200, `estado`, `respuesta`, `fuentes`, `modo` y `trace_id`. |
| `GET /indicadores/{nombre}` | Consulta el catálogo ficticio; acepta `?periodo=2025`. | 200, definición, porcentajes y fuente. |
| `GET /fuentes/{fuente_id}` | Identifica una fuente del catálogo ficticio. | 200, código y descripción. |

Son cuatro rutas frente a las tres del ejemplo del curso. La cuarta, `GET /fuentes/{fuente_id}`, hace verificable la procedencia que ya utiliza el agente. Un `POST /consulta` válido sobre información ausente devuelve 200 con `estado=sin_evidencia` y `fuentes=[]`: la petición se procesó bien, aunque el corpus no contenga una respuesta. Un indicador o fuente con formato correcto pero inexistente devuelve 404; un formato inválido devuelve 422.

## Plan de entrega core

| Paso | Producto verificable | Estado |
| --- | --- | --- |
| 1. Contrato | Cuatro rutas, modelos tipados y documentación automática. | Implementado; `verificar_servicio.py`. |
| 2. Integración | Catálogo y corpus ficticios en modo local; agente Gate 2 en modo Gemini explícito. | Implementado; Gemini pendiente de prueba HTTP real. |
| 3. Robustez | Validación de entrada y errores uniformes sin valores privados. | Implementado; casos 404, 405, 422 y prueba de 503. |
| 4. Evidencia | Misma tabla dentro y fuera del proceso, más registro Markdown. | Implementado; 16 de 16 casos en ambos recorridos. |

## Separación y límites

- `servicio/esquemas.py` define modelos de entrada, salida y error. La pregunta tiene entre 3 y 500 caracteres; el identificador de sesión admite letras, números, guion y guion bajo.
- `servicio/logica.py` consulta `datos_agente_academico.py` y contrasta las definiciones con `rag/corpus/` en modo local. Es determinista para probar el contrato HTTP; no ejecuta recuperación vectorial ni generación. En modo Gemini reutiliza `AgenteAcademico` sin copiar su lógica.
- `servicio/main.py` expone las cuatro rutas y traduce recursos ausentes a 404. `servicio/errores.py` uniforma 404, 405, 422, 500 y 503 como `codigo` y `mensaje`, con `campos` solo para validación. No copia los valores recibidos ni detalles de excepciones al cliente.

La documentación automática está en `/docs`, `/redoc` y `/openapi.json`. El servidor inicia y publica esas rutas sin clave. La API no autentica personas y los datos son ficticios; no corresponde usarla con registros académicos reales. El modo local no demuestra calidad de respuestas generadas por Gemini ni los criterios de latencia y contenedor de la ficha.

## Ejecución desde la raíz del repositorio

En PowerShell, con el entorno virtual instalado:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -X utf8 verificar_fastapi.py
.\.venv\Scripts\python.exe -X utf8 verificar_servicio.py
.\.venv\Scripts\python.exe -X utf8 -m uvicorn servicio.main:app --host 127.0.0.1 --port 8000
```

El último comando queda en ejecución. Desde otra terminal, en la misma raíz:

```powershell
.\.venv\Scripts\python.exe -X utf8 cliente_externo.py
.\.venv\Scripts\python.exe -X utf8 registrar_pruebas.py
.\.venv\Scripts\python.exe -X utf8 -m pytest -q
```

Para una consulta manual desde PowerShell:

```powershell
$cuerpo = @{ pregunta = "¿Cómo cambió la tasa de aprobación entre 2024 y 2025?"; session_id = "demo-01" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/consulta -ContentType "application/json; charset=utf-8" -Body ([System.Text.Encoding]::UTF8.GetBytes($cuerpo))
```

`GET /salud` no comprueba que Gemini o Chroma estén disponibles; comprueba el proceso HTTP. Para usar el agente real de forma explícita, configura `GEMINI_API_KEY` en `.env`, crea el índice siguiendo `docs/gate2-agente-academico.md`, asigna `SERVICIO_MODO=gemini` en el entorno y reinicia el servidor. Las llamadas en ese modo consumen cuota. Los scripts reproducibles se ejecutan en modo local.

## Pruebas y evidencia

`casos.py` contiene 16 casos compartidos: 6 válidos, incluidos las cuatro rutas y una abstención, y 10 inválidos con 404, 405 y 422. `tests/test_servicio.py` los ejecuta dentro del proceso mediante `TestClient`; `cliente_externo.py` usa `httpx2` contra Uvicorn. `registrar_pruebas.py` repite ambos recorridos y escribe [el registro](registro_pruebas.md) sin guardar cuerpos de las peticiones ni respuestas completas. Se incluye un caso de JSON mal formado y otro que comprueba que un error no repita un correo de prueba.

La comprobación local de esta entrega terminó con 83 pruebas aprobadas en la suite completa, `pip check` sin incompatibilidades, 8 de 8 comprobaciones del verificador del servicio y 16 de 16 casos tanto dentro como por HTTP real. El registro indica modo local. La próxima evaluación del modo Gemini debe comprobar por separado fuentes, abstención y calidad de las respuestas del modelo.
