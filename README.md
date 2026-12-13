# Asistente académico ficticio

API e interfaz web para consultar indicadores, comparar períodos y encontrar
definiciones en un corpus de demostración. Las respuestas incluyen sus fuentes
o indican que falta evidencia. Todos los datos son ficticios.

## Requisitos

- Python 3.14 para ejecutar la API y las pruebas en el equipo.
- Puerto 8000 libre para la API. Docker con Compose es opcional y publica
  también la interfaz en el puerto 8080.
- Para el recorrido local basta con una copia del proyecto. La instalación
  inicial de dependencias requiere acceso al índice de paquetes de Python.

## Instalación

Desde la raíz del proyecto, en PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
```

En Linux o macOS, sustituye `.\.venv\Scripts\python.exe` por `./.venv/bin/python`.

## Configuración

La consulta local arranca con los valores predeterminados. Si necesitas un
archivo de configuración, copia `.env.example` a `.env` sin sobrescribir una
configuración existente. Compose carga ese archivo. Para el arranque con
Uvicorn, define `SERVICIO_MODO` en la terminal como se indica abajo.

| Variable | Valor de referencia | Uso |
| --- | --- | --- |
| `SERVICIO_MODO` | `local` | Usa reglas deterministas. Con `gemini` se activa el agente. |
| `GEMINI_API_KEY` | Vacía | Secreto requerido solo para Gemini. Se proporciona al ejecutar. |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Selecciona el modelo del proveedor. |
| `GEMINI_PRECIO_ENTRADA_POR_MILLON`, `GEMINI_PRECIO_SALIDA_POR_MILLON` | Sin configurar | Tarifas opcionales en USD. Para otro modelo, define ambas. |
| `API_URL` | `http://api:8000` en Compose | URL interna que usa la interfaz para reenviar consultas. |

## Cómo arrancar

```powershell
$env:SERVICIO_MODO = "local"
.\.venv\Scripts\python.exe -m uvicorn servicio.main:app --host 127.0.0.1 --port 8000
```

Para usar la interfaz web, cierra primero Uvicorn y ejecuta
`docker compose up -d --build --wait`. La interfaz queda en
<http://127.0.0.1:8080> y Swagger en <http://127.0.0.1:8000/docs>.
La [guía de Compose](docs/unidad-3-3-docker.md) explica el volumen de Chroma y
la configuración adicional de Gemini.

## Cómo comprobar que funciona

En una segunda terminal, consulta el estado y envía una pregunta:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/salud
$consulta = @{ pregunta = "¿Cómo cambió la tasa de aprobación entre 2024 y 2025?" }
$json = $consulta | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:8000/consulta -Method Post -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes($json))
```

La primera llamada muestra `operativo` en modo `local`. La segunda devuelve
`respondida`, una subida de 6 puntos porcentuales y la fuente `FICHA-A`.
Los campos, estados y peticiones de las cuatro rutas están en la
[referencia de la API](docs/api.md).

## Pruebas

```powershell
.\.venv\Scripts\python.exe -X utf8 -m pytest -q
.\.venv\Scripts\python.exe -X utf8 verificar_riesgos.py
.\.venv\Scripts\python.exe -X utf8 generar_api_md.py --comprobar
.\.venv\Scripts\python.exe -X utf8 verificar_readme.py
.\.venv\Scripts\python.exe -X utf8 verificar_decisiones.py
```

Las comprobaciones documentales y de riesgos se ejecutan sin Docker ni
credenciales reales. Consulta la [evidencia de QA](docs/evidencia_u3_5.md).

## Cómo detener

En la terminal de Uvicorn pulsa **Ctrl+C**. Para Compose ejecuta
`docker compose down`. El volumen del índice se conserva para el próximo arranque.

## Decisiones técnicas

**D-01** modo local por defecto, **D-02** catálogo y RAG, **D-03** contratos
HTTP, **D-04** controles de seguridad y fundamentación, **D-05** dos servicios
en Compose y **D-06** referencia de API generada. Cada decisión y su costo están
en el [registro de arquitectura](docs/decisiones.md).

## Limitaciones conocidas

**LIM-01** interpretación cualitativa, **LIM-02** cifras en palabras,
**LIM-03** cobertura del filtro de instrucciones, **LIM-04** índice documental,
**LIM-05** costo de embeddings y **LIM-06** detección literal de credenciales.
El [registro de limitaciones](docs/limitaciones.md) vincula cada una con la
[matriz de riesgos](docs/matriz_riesgos.md).

## Estructura del repositorio

| Ruta | Contenido |
| --- | --- |
| `servicio/` | API y contratos HTTP |
| `interfaz/` | Interfaz web y reenvío de consultas |
| `rag/` | Corpus ficticio, recuperación e índice |
| `tests/` | Pruebas automáticas |
| `docs/` | Referencias, decisiones y evidencia de validación |

## Problemas frecuentes

- **Puerto ocupado.** Detén el proceso que escucha en 8000 o 8080 antes de
  arrancar el servicio correspondiente.
- **HTTP 422.** Revisa los campos de la petición según la referencia de API.
- **HTTP 503 con Gemini.** Revisa la clave, el índice y la disponibilidad del
  proveedor. Puedes usar el modo local para comprobar la instalación.
- **La interfaz devuelve 502.** Comprueba que la API responde y que la
  interfaz apunta a `http://api:8000` dentro de Compose.

## Documentación de la entrega

- [Diseño funcional y criterios de aceptación](docs/ficha_diseno_funcional.md).
- [Historial y evidencias por unidad](docs/historial_unidades.md).
- [Preparación para la entrega final](docs/preparacion_gate.md).
- [Registro de transferencia](docs/prueba_transferencia.md). Verificación cruzada pendiente.
