# Pruebas — Fase roja 7 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos: paso 6, generar un informe a pedido (D-1115 a D-1122) |
| **Pruebas** | CP-2026 a CP-2034 (`apps/informes/tests/test_a_pedido.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_6.md](Pruebas_FRoja_Informes_6.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_informes_a_pedido.md](PRUEBAS_informes_a_pedido.md)) y las filas del CU-55 en la sección 1.12 de `Extras/Cambios_pendientes_documentacion3.md`, aprobados por el autor (respuestas 827 a 852, 21/11/2026); y las pruebas, aprobadas con los nombres de las direcciones, de los campos y de la tarea (respuesta 853). |

---

## 1. Ejecución

En el proyecto: `pytest apps/informes`. El hook black pasa con las pruebas.

## 2. Resumen

- **Las 19 pruebas nuevas fallan** (9 casos; CP-2027 y CP-2028 se corren con varios pares de meses).
- Las 67 pruebas anteriores de informes siguen pasando.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| CP-2026 | falla | La pantalla de informes no tiene el botón &quot;Generar informe&quot;. |
| CP-2027 a CP-2033 (17 pruebas) | falla | `NoReverseMatch: Reverse for 'confirmar_informe' not found`: no existen las ventanas ni la confirmación. |
| CP-2034 | falla | `AttributeError: module 'apps.informes.tasks' has no attribute 'generar_informe_a_pedido'`: no existe la tarea. |
