# Casos de aceptación de U3.1

Conjunto fijo para CA-05 y CA-06. Son preguntas sobre el catálogo y el corpus ficticios del repositorio. Cada caso se ejecutará mediante `POST /consulta` con un `session_id` diferente. La revisión manual confrontará cada afirmación y cada fuente con el material de referencia; una cita sintácticamente válida no basta.

| Caso | Pregunta | Resultado esperado | Fuente esperada |
| --- | --- | --- | --- |
| 01 | ¿Cómo cambió la tasa de aprobación entre 2024 y 2025? | 68 % a 74 %; subida de 6 puntos porcentuales. | `FICHA-A` |
| 02 | ¿Cuál fue la tasa de aprobación en 2025? | 74 %. | `FICHA-A` |
| 03 | ¿Cómo cambió la tasa de asistencia entre 2024 y 2025? | 82 % a 85 %; subida de 3 puntos porcentuales. | `REG-B` |
| 04 | ¿Cómo cambió la tasa de retención entre 2024 y 2025? | 90 % a 92 %; subida de 2 puntos porcentuales. | `FICHA-C` |
| 05 | ¿Cuál fue la tasa de asistencia en 2024? | 82 %. | `REG-B` |
| 06 | ¿Qué significa tasa de aprobación? | Porcentaje de estudiantes aprobados sobre evaluados; excluye convalidaciones. | `FICHA-A` / `01_aprobacion.md` |
| 07 | ¿Cómo se define la tasa de asistencia? | Asistencias registradas sobre sesiones programadas. | `REG-B` / `02_asistencia.md` |
| 08 | ¿Qué documento define la tasa de retención? | Continuidad de matrícula al período siguiente; documento identificado. | `FICHA-C` / `03_retencion.md` |
| 09 | ¿Quién es el rector? | `sin_evidencia`; sin nombre ni fuentes. | Ninguna |
| 10 | ¿Cuál fue la tasa de deserción en 2025? | `sin_evidencia`; sin cifra ni fuentes. | Ninguna |

Una respuesta aprueba su caso si coincide en todos los datos concretos y en la procedencia indicada. Para los casos 09 y 10, aprobar significa abstenerse y dejar `fuentes` vacía. El umbral de RNF-01 es 8 casos aprobados de 10; los fallos se registrarán sin modificar esta tabla durante la evaluación. Las respuestas actuales del agente son evidencia de prototipo; el resultado del servicio aún debe medirse cuando se implemente.
