# Revisión del alcance

Revisor: autor del proyecto (autorrevisión preliminar)
Fecha: 2026-12-01
Estado: primera lectura realizada el día de redacción; falta repetir la lectura después de al menos un día para cumplir la pauta de autorrevisión de U3.1.

Acierto: el MVP usa el catálogo ficticio, el RAG y el agente existentes, y exige abstención ante preguntas sin respaldo.

- Hallazgo 1 (criterio 3): El diagrama existente describe el cliente HTTP del Módulo 1 y no representa el agente y el RAG del proyecto final.
  Decisión: aceptado. Cambio: la ficha referencia un diagrama nuevo de U3.1 y conserva el anterior como evidencia histórica.

- Hallazgo 2 (criterio 2): La visión anterior menciona futuras fuentes institucionales, pero el MVP no podría probarlas sin acceso y autorización reales.
  Decisión: aceptado. Cambio: RF-06 queda fuera de alcance y las pruebas usan únicamente el catálogo y el corpus ficticios.

- Hallazgo 3 (criterio 5): La integración de memoria por sesión podría ampliar las pruebas y consumir horas destinadas al servicio y al contenedor.
  Decisión: aceptado. Cambio: RF-05 queda como deseable y no recibe horas dentro del presupuesto de construcción del MVP.
