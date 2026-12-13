# Registro de ejecución de U3.4

<!-- AUTO:INICIO -->

## Ejecución

| Campo | Valor |
| --- | --- |
| Fecha UTC | 2026-12-13 13:11:59 |
| Commit del código | pendiente de confirmación manual |
| SHA-256 de los archivos evaluados | 6b30b46366ca2d986b8cbce532ce0504c2bcadda8d9c70274e265bd63970bcc9 |
| Python del verificador | 3.14.6 |
| Compose | 5.8.1 |

| Servicio | Imagen activa | ID de imagen |
| --- | --- | --- |
| api | asistente-academico/api:0.3.3 | sha256:771b96895ce84ce9a36c66950b0c05d3ff310da2cb796cf85051a16ebfb15f58 |
| interfaz | sha256:147174806c6adc6103fc22b4d223ffd9dd7648afa05bb6d60e44222cf430f4ab | sha256:147174806c6adc6103fc22b4d223ffd9dd7648afa05bb6d60e44222cf430f4ab |

## Componentes

| Componente | Modo | Detalle |
| --- | --- | --- |
| Interfaz | real | HTTP al endpoint del formulario |
| API | real | FastAPI y contrato de U3.2 |
| Catálogo y corpus | simulado | Datos ficticios del proyecto |
| Respuesta local | simulado | Reglas deterministas, sin llamadas a Gemini |

## Resultados

- Escenarios: 16 de 16 cumplidos en 0.09 s.
- Pruebas automáticas: 98 pasan, 0 fallan.
- Dos corridas con el mismo resultado por escenario.

| Escenario | Resultado |
| --- | --- |
| E-01 | pasa |
| E-02 | pasa |
| E-03 | pasa |
| E-04 | pasa |
| E-05 | pasa |
| E-06 | pasa |
| E-07 | pasa |
| E-08 | pasa |
| E-09 | pasa |
| E-10 | pasa |
| E-11 | pasa |
| E-12 | pasa |
| E-13 | pasa |
| E-14 | pasa |
| E-15 | pasa |
| E-16 | pasa |

<!-- AUTO:FIN -->

## Qué se observó

Las variantes de comparación solo se resolvieron al reconocer su intención.
El control con los años invertidos comprobó el signo y la fuente. El control
con un año ausente mantuvo la abstención.

## Qué no se probó

El modo simulado usa reglas deterministas y datos ficticios. La corrida no midió
calidad generativa, recuperación vectorial, cuota, concurrencia ni latencia de
Gemini. Tampoco automatizó el navegador, ya que la prueba llamó al mismo endpoint
HTTP que usa el formulario.

## Siguiente paso

Ejecutar los diez casos fijos con Gemini habilitado y revisar manualmente cada
afirmación contra el catálogo o el documento que cita.
