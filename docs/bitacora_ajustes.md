# Bitácora de ajustes de U3.4

La línea de base pasó 13 de 16 escenarios en dos corridas por la interfaz
en Docker Compose (0,35 s y 0,09 s). E-11, E-12 y E-15 se reprodujeron
en la consulta local. Son fallos de componente: hay datos para ambos años,
pero el selector de comparaciones no reconoce esas formulaciones.

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | E-11 y E-15 se abstienen con años válidos | Detección de comparación | Reconocer «variación» tras normalizar tildes | 13 de 16 | 15 de 16 | conservar |
| 2 | E-12 se abstiene al pedir la diferencia de asistencia | Detección de comparación | Reconocer «diferencia» y conservar la fuente del indicador | 15 de 16 | 16 de 16 | conservar |

La corrida final y su repetición pasaron 16 de 16. E-16 mantuvo la abstención
cuando uno de los años no figura en el catálogo.
