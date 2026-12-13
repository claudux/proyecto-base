# Limitaciones conocidas

| ID | Limitación | Origen | Riesgo | Efecto | Seguimiento |
| --- | --- | --- | --- | --- | --- |
| LIM-01 | Una afirmación cualitativa puede contradecir una fuente válida. | [H-04](registro_alucinaciones.md) | R03 | La cita puede parecer correcta aunque su interpretación sea errónea. | Contrastar las afirmaciones con la fuente antes de la entrega. |
| LIM-02 | El control de cifras no reconoce números escritos en palabras. | [H-05](registro_alucinaciones.md) | R03 | Una cifra errónea escrita en palabras puede superar el control. | Revisar los diez casos fijos y sus fuentes antes de entregar. |
| LIM-03 | Los filtros de instrucciones cubren patrones conocidos. | [Riesgo R01](matriz_riesgos.md) | R01 | Otras formulaciones pueden pasar el filtro. | Revisar el corpus cuando se incorporen documentos. |
| LIM-04 | Chroma requiere un índice vigente para la recuperación con Gemini. | [Guía del Gate 2](gate2-agente-academico.md) | R04 | El modo documental puede fallar cuando falta el índice o el corpus cambió. | Actualizar el índice y verificar el manifiesto antes del despliegue. |
| LIM-05 | El costo de embeddings sigue sin medición en el registro. | [Riesgo R06](matriz_riesgos.md) | R06 | La estimación de generación cubre solo parte del costo. | Revisar las métricas del proveedor al cambiar el despliegue. |
| LIM-06 | La protección de la credencial reconoce el valor literal. | [Riesgo R07](matriz_riesgos.md) | R07 | Una representación transformada queda fuera del control probado. | Mantener credenciales fuera de los datos procesados y revisar la evidencia antes de publicarla. |

El modo local usa reglas y datos ficticios. La [ejecución de U3.4](registro_ejecucion.md)
documenta el recorrido simulado. La calidad del modo Gemini requiere su propia
corrida con los [casos de aceptación](casos_aceptacion_u3_1.md) y revisión de fuentes.
