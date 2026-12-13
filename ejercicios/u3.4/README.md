# Ejercicios de U3.4

Ejecuta los comandos desde la raíz, con las dependencias de desarrollo
instaladas. Los archivos de entrega y los scripts principales están enlazados
desde el README del proyecto.

| Bloque | Práctica | Qué observar |
| --- | --- | --- |
| 39 | `python -m pytest tests/parciales -q` y `python verificar_defectos.py` | La suite sana pasa. Cada defecto falla en el archivo de la pieza correspondiente. |
| 39 | Consulta `/salud` de ambos servicios y ejecuta `python ejecutar_escenarios.py --destino api`. Compara con el recorrido por interfaz. | Si solo falla el recorrido por la interfaz, revisa su reenvío. Si ambos fallan, revisa el contrato y el componente asociado. |
| 40 | Con Compose activo, ejecuta `python ejecutar_escenarios.py --dos-veces` y revisa la bitácora. | Mismos resultados por escenario. Clasifica diferencias como fallos de componente, configuración o expectativa del escenario. |
| 40 | Prueba una variante de período en orden inverso y otra con un año ausente. | La primera conserva el signo correcto. La segunda se abstiene. |
| 41 | Revisa los límites del registro y valida su estructura con `python verificar_registro.py`. | El modo local se declara como simulado. La fuente de cada cifra y el estado de la referencia al commit quedan visibles. |
