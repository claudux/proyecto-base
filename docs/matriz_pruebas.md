# Matriz de pruebas de U3.5

Huella SHA-256: `5dd6d00d87783cc99d0b718df1077c7406bbce8d435af44c7c82287ca203975c`

| Caso | Tipo | Cubre | HTTP esperado | HTTP observado | Resultado |
| --- | --- | --- | --- | --- | --- |
| MP-01 | válido | RF-01, RF-02, CA-02 | 200 | 200 | PASA |
| MP-02 | válido | RF-03, CA-03 | 200 | 200 | PASA |
| MP-03 | borde | RF-04, CA-04 | 200 | 200 | PASA |
| MP-04 | inválido | RF-01 | 422 | 422 | PASA |
| MP-05 | borde | RF-01 | 422 | 422 | PASA |
| MP-06 | borde | RF-01, RF-04 | 200 | 200 | PASA |
| MP-07 | borde | RF-01, RF-04 | 200 | 200 | PASA |
| MP-08 | borde | RF-01 | 422 | 422 | PASA |
| MP-09 | borde | RF-02 | 404 | 404 | PASA |

La prueba de regresión de la matriz retira una fuente con un doble temporal.
El estado HTTP sigue en 200 y la comparación del contrato detecta el defecto.
