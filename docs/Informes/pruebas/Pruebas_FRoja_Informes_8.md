# Pruebas — Fase roja 8 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Informes estadísticos: pasos 9 y 10, el admin (D-1123 a D-1126) y los recorridos completos (D-1127); correcciones de la ventana del período (D-1115) |
| **Pruebas** | CP-2035 a CP-2037 (`apps/informes/tests/test_admin.py`); CP-2038 (`test_automatico.py`), CP-2039 (`test_a_pedido.py`), CP-2040 y CP-2041 (`test_vistas_informes.py`); CP-2026 ampliado (`test_a_pedido.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_7.md](Pruebas_FRoja_Informes_7.md) |
| **Cambios en el proyecto** | Los documentos de pruebas (D-1123 a D-1127 y CP-2035 a CP-2041 en [PRUEBAS_informes_modelos.md](PRUEBAS_informes_modelos.md), [PRUEBAS_informes_automatico.md](PRUEBAS_informes_automatico.md), [PRUEBAS_informes_a_pedido.md](PRUEBAS_informes_a_pedido.md) y [PRUEBAS_informes_pantalla.md](PRUEBAS_informes_pantalla.md)) y `Extras/Casos_recorrido_por_CU.md`, aprobados por el autor (respuestas 858 a 864, 22/11/2026). Las pruebas y el agregado a D-1115 y CP-2026 por las correcciones del autor (el estilo de los campos de la ventana del período y la pantalla de carga al tocar &quot;Aceptar&quot;), aprobados (respuesta 865). |

---

## 1. Ejecución

En el proyecto: `pytest apps/informes`. El hook black pasa con las pruebas.

## 2. Resumen

- **Fallan 4:** las 3 del admin y CP-2026.
- **Pasan los 4 recorridos** (CP-2038 a CP-2041): recorren funciones que ya están implementadas (pasos 5 a 8).
- Las 88 pruebas anteriores de informes siguen pasando, salvo CP-2026 (ampliado).

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| CP-2035 a CP-2037 | falla | `NoReverseMatch: Reverse for 'informes_informeventa_changelist' not found`: los informes no están en el admin. |
| CP-2026 | falla | El formulario de la ventana del período tiene `data-sin-carga`: &quot;Aceptar&quot; no muestra la pantalla de carga. |
| CP-2038 a CP-2041 | pasa | Recorridos de funciones ya implementadas. |
