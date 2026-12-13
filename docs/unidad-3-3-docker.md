# Unidad 3.3: contenedores y composición

## Análisis del core solicitado

La unidad pide dos hitos técnicos: una imagen que ejecute la API de U3.2 fuera del
entorno local y una composición de al menos dos servicios que otra persona pueda
arrancar desde un clon limpio. El segundo servicio es una interfaz mínima que
consulta la API por el nombre interno `api`. La tabla de 16 casos de U3.2 es el
criterio funcional reutilizado; no se sustituyó por casos del ejemplo del curso.

| Criterio | Implementación | Evidencia disponible |
| --- | --- | --- |
| Imagen reproducible | Python 3.14, dependencias directas fijadas, código copiado tras instalarlas, usuario 10001 y `HEALTHCHECK`. | Dos Dockerfiles con 7/7 reglas y construcción correcta. |
| Contexto sin secretos | `.dockerignore`, `.gitignore`, `.env.example` con clave vacía y variables solo en el arranque. | `buscar_secretos.py`: 5/5, incluida inspección de la imagen. |
| API verificable | Imagen de la API, `/salud`, OpenAPI y 16 casos HTTP en puerto 8099. | `verificar_imagen.py`: 6/6 y 16/16 casos. |
| Composición | `api` e `interfaz`, imágenes etiquetadas, red interna, `depends_on: service_healthy`, puertos 8000 y 8080. | `verificar_stack.py`: 7/7 y apagado limpio. |
| Entrega reproducible | README con comandos completos y registro de revisión cruzada. | Revisión por otra persona pendiente. |

El material usa nombres y 14 casos de un servicio de soporte como ejemplo. Este
proyecto tiene cuatro rutas y 16 casos, por lo que las salidas esperadas son
distintas. El proyecto local se verificó con Python 3.14.6; las imágenes usan
`python:3.14-slim`. Esa etiqueta fija la versión menor, pero admite nuevas
correcciones de 3.14. Para una entrega bit a bit reproducible faltaría fijar el
digest de la base y todas las dependencias transitivas. La prueba de un clon
limpio dirá si los paquetes fijados siguen siendo resolubles.

## Ejercicios propuestos y mejora aplicada

1. **Diferencia de entornos.** Ejecutar `cliente_externo.py` contra el servicio
   local y contra el contenedor en modo local. El resultado esperado es 16/16 en
   ambos. No se crea un entorno antiguo con versiones incompatibles: el objetivo
   útil para este proyecto es comprobar que el contrato se mantiene al empaquetar.
2. **Construcción de imagen.** Ejecutar los siete controles estáticos, construir
   la imagen y ejecutar `verificar_imagen.py`. Este script usa el puerto 8099 y
   limpia su propio contenedor al terminar.
3. **Secretos.** Comprobar que `.env` está fuera de Git y del contexto, y pasar
   `buscar_secretos.py` con la imagen construida. Nunca se usan claves reales en
   demostraciones. La clave de Gemini se entrega al contenedor al arrancar.
4. **Composición.** Levantar API e interfaz con un comando, confirmar ambos
   estados `healthy`, consultar desde la interfaz y pasar los 16 casos por HTTP.
5. **Verificación cruzada.** Una persona distinta sigue solo el README desde un
   clon limpio y registra VC-1 a VC-6 en `docs/verificacion_cruzada.md`.

El modo `local` usa datos ficticios y no necesita clave ni red externa. El modo
`gemini` requiere `GEMINI_API_KEY`, índice RAG y cuota; se activa explícitamente
con `SERVICIO_MODO=gemini`. El volumen `indice_rag` conserva el índice. Para
crearlo, después de configurar la clave, ejecutar
`docker compose run --rm api python -m rag.cli indexar`. Ese recorrido consume
cuota y aún necesita una verificación HTTP separada. `/salud` muestra únicamente
si la clave está configurada, sin publicar su valor.

## Estado de ejecución

El 4 de diciembre de 2026 se instaló Docker Desktop y se construyeron ambas
imágenes con Docker Engine. La imagen de la API cumplió 6/6 comprobaciones y
16/16 casos HTTP. La composición cumplió 7/7 comprobaciones y quedó apagada.
La revisión por un par y la prueba desde un clon independiente siguen
pendientes; no se atribuyen resultados a esas actividades.

La [captura de la ejecución](pruebas_docker.png) muestra el arranque de Compose
en Docker Desktop y una consulta sin evidencia en la interfaz. El estado final
de ambos servicios y los 16 casos HTTP constan en `verificar_stack.py`, no en
esa captura aislada.
