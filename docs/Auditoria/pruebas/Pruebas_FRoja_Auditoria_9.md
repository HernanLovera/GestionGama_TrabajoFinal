# Pruebas — Fase roja 9 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 4, la pantalla de los logs (D-1188 a D-1203) |
| **Pruebas** | CP-2146 a CP-2162 (`apps/auditoria/tests/test_vistas_logs.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_Auditoria_8.md](Pruebas_FVerde_Auditoria_8.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_auditoria_pantalla_logs.md](PRUEBAS_auditoria_pantalla_logs.md)) y las filas de `Extras/Cambios_pendientes_documentacion3.md` (sección 1.13) y de `Extras/Casos_recorrido_por_CU.md` (CP-2162), aprobados por el autor (respuestas 1000 a 1020); D-1198 y D-1199 corregidos con las respuestas 1021 y 1022. Las pruebas y sus nombres, aprobados (respuesta 1023). |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: `pytest apps/auditoria/tests/test_vistas_logs.py`. El hook black pasa sin cambiar ningún archivo.

**17 fallan y ninguna pasa**, como se esperaba.

## 2. Detalle

| Prueba | Resultado | Motivo |
|---|---|---|
| CP-2146 a CP-2162 (17 pruebas) | falla | No existen las direcciones de auditoría: `'auditoria' is not a registered namespace`. |

## 3. Agregado: CP-2163 (D-1204)

Al implementar en la copia, cinco pruebas de la ventana fallaron porque `jsonb` no conserva el orden de las claves; el autor eligió guardar las instancias como `json` (respuesta 1024 d) y aprobó D-1204 y CP-2163 (respuesta 1026). Su fase roja, en el proyecto, creando la base de prueba: `pytest apps/auditoria/tests/test_vistas_logs.py::TestElOrden`.

| Prueba | Resultado | Motivo |
|---|---|---|
| CP-2163 | falla | El log vuelve de la base con las claves reordenadas por `jsonb` (en la venta, `items` primero y `cod_venta` en el medio). |

Una primera corrida reusó la base de prueba que había creado la copia (con las columnas ya en `json`) y falló por otro motivo (`TypeError` al leer); no se tomó como fase roja. La copia y el proyecto usan la misma base de prueba: la fase verde se corre creándola.
