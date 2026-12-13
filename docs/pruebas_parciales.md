# Pruebas parciales de U3.4

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
| --- | --- | --- | --- | --- | --- | --- |
| catalogo | Nombre y período | Indicador o ausencia con fuente consultable | Ninguno | tests/parciales/test_catalogo.py | Devuelve los valores vacíos | sí |
| consulta_local | Pregunta ficticia | Respuesta o abstención con fuentes | Corpus ficticio del proyecto | tests/parciales/test_consulta_local.py | Omite el documento citado | sí |
| adaptador | Pregunta y sesión | Respuesta de la API o error | Agente inyectado por monkeypatch | tests/parciales/test_adaptador.py | Pierde el ID de traza | sí |
| configuracion | Variables de modo | Modo reconocido o configuración inválida | Entorno fijado por monkeypatch | tests/parciales/test_configuracion.py | Selecciona Gemini por defecto | sí |

El verificador corre pytest sobre estos archivos y vuelve a ejecutar cada uno
después de cambiar una pieza en una copia temporal. Exige que la prueba sana
pase y que el defecto cause un fallo de prueba.
