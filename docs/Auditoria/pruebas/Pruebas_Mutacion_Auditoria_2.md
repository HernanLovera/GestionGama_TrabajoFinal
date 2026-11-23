# Pruebas — Mutación 2 — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Alcance** | Cómo se registran las operaciones (D-1136 a D-1139, D-1144) |
| **Pruebas** | Para cada mutante: `apps/auditoria/tests/test_registro.py` (CP-2049 a CP-2057) y `apps/comun/tests/test_operaciones.py` (CP-128 a CP-131) |
| **Ejecución anterior** | [Pruebas_Mutacion_Auditoria_1.md](Pruebas_Mutacion_Auditoria_1.md) |
| **Implementación** | [IMPL-197](../implementaciones/IMPL-197_registro_de_las_operaciones.md) |
| **Método** | 27 mutantes en una copia del proyecto igual a él: 21 sobre `apps/auditoria/servicios.py` (`registrar_log`, la lista de las operaciones, los datos sensibles e `instancia`) y 6 sobre `ejecutar_operacion` (`apps/comun/operaciones.py`). Cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**27 de 27 detectados.** En la primera corrida, 21: sobrevivieron S11 a S14, I04 e I05, partes del mecanismo que las pruebas no ejercitaban; se agregaron sus controles (respuestas 911 y 912).

| Mutante | Qué cambia | Resultado |
|---|---|---|
| S01 | sin el control de la lista | Detectado (CP-2051) |
| S02 | el tipo y el módulo al revés | Detectado (CP-128, CP-131, CP-2049, CP-2050, CP-2052, CP-2053, CP-2054) |
| S03 | otra fecha y hora | Detectado (CP-2049, CP-2050, CP-2054) |
| S04 | el nombre sin el apellido | Detectado (CP-2049) |
| S05 | la anterior sin proteger | Detectado (CP-2053) |
| S06 | la posterior sin proteger | Detectado (CP-2053) |
| S07 | el cambio no se marca | Detectado (CP-2053) |
| S08 | el vacío se marca como protegido | Detectado (CP-2053) |
| S09 | el identificador de Google no es sensible | Detectado (CP-2053) |
| S10 | la contraseña no es sensible | Detectado (CP-2053) |
| S11 | la contraseña del registro no es sensible | Detectado (CP-2053), con el control agregado (respuesta 911) |
| S12 | la clave de cobro no es sensible | Detectado (CP-2053), con el control agregado (respuesta 911) |
| S13 | el código del enlace no es sensible | Detectado (CP-2053), con el control agregado (respuesta 911) |
| S14 | los renglones sin proteger | Detectado (CP-2053), con el control agregado (respuesta 911) |
| S15 | el umbral mínimo como alta | Detectado (CP-2049) |
| S16 | el vencimiento de lotes como modificación | Detectado (CP-2050) |
| I01 | con el número interno | Detectado (CP-2052) |
| I02 | las referencias por su número | Detectado (CP-2052) |
| I03 | los importes sin pasar a texto | Detectado (CP-2052, CP-2054) |
| I04 | las fechas y horas sin la hora local | Detectado (CP-2052), con el control agregado (respuesta 911) |
| I05 | los archivos sin su ruta | Detectado (CP-2052), con el control agregado (respuesta 911) |
| O01 | sin registrar el log | Detectado (CP-2054, CP-2055) |
| O02 | sin la instancia anterior | Detectado (CP-2054) |
| O03 | sin la instancia posterior | Detectado (CP-2054) |
| O04 | sin la transacción | Detectado (CP-2055) |
| O05 | el rechazo deshace lo guardado | Detectado (CP-129, CP-2056, CP-2057) |
| O06 | el rechazo se anuncia como realizado | Detectado (CP-129, CP-2056, CP-2057) |

## 2. Observaciones

- **S11 a S14** (respuesta 911): CP-2053 suma un log con la contraseña de un registro, una clave de cobro que cambia y los códigos de dos enlaces como renglones; todos quedan protegidos o marcados como cambiados y ninguno de sus valores aparece en el log.
- **I04 e I05** (respuesta 911): CP-2052 suma el último inicio de sesión de un empleado, en la hora local, y un reporte con su archivo por su ruta, los dos leídos de la base. La primera versión de esa prueba armaba la instancia del empleado en memoria, con la fecha ya en la hora local, y no detectaba I04; se corrigió para leerlo de la base, como hace el sistema, y así lo detecta.
- Los cambios se aprobaron en el documento y en las pruebas (respuesta 912), junto con la corrección de los números de D-1144 (42 llamadas a `ejecutar_operacion`, que hacen 47 de las 75 operaciones de la lista).
