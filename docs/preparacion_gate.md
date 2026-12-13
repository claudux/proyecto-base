# Preparación del repositorio final

El repositorio actual conserva los materiales del curso. El README principal
presenta el recorrido operativo. El [historial](historial_unidades.md) conserva
las guías, resultados y capturas de cada unidad.

| Contenido | Tratamiento antes del Gate |
| --- | --- |
| API, interfaz, agente, cliente, catálogo y corpus | Mantener en la entrega. Son necesarios para ejecutar los modos documentados. |
| Dockerfiles, Compose, dependencias y configuración de ejemplo | Mantener para instalar y reproducir la demostración sin incluir credenciales. |
| Pruebas, fixtures y datos que leen los verificadores | Mantener mientras sean necesarios para verificar la entrega. |
| Referencia de API, diseño, decisiones, límites y evidencia de QA | Mantener como documentación técnica vigente. |
| `ejercicios/`, demostraciones del curso y documentación histórica | Conservar en el repositorio de trabajo. Excluir de la futura entrega limpia tras comprobar sus referencias y dependencias. |

Antes de retirar una práctica o demostración, comprueba si alguna prueba, receta
de construcción o documento vigente la cita. Ejecuta las pruebas y los
verificadores desde la copia de entrega después de ajustar sus enlaces. Guarda
esa comprobación como evidencia del Gate.

**Pendiente de la versión final.** Repetir el recorrido local desde una copia
limpia. La evidencia de QA en memoria confirma el contrato, mientras que el
recorrido limpio comprueba la instalación y el arranque documentados.

## Comprobaciones de U3.6

- README técnico: 8 de 8 controles.
- Decisiones y limitaciones: 7 de 7 controles.
- Referencia API: vigente tras regenerar y comprobar los ejemplos en memoria.
- Suite del proyecto: 113 pruebas aprobadas.
- Inicio y consulta por HTTP con Uvicorn, desde el entorno existente: `/salud`
  informó `operativo` en modo local y `/consulta` devolvió 6 puntos
  porcentuales de diferencia con la fuente `FICHA-A`.
