# Pruebas — Fase roja 20 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores: el botón &quot;Procesar correos&quot; (D-901, D-902) y el estilo de la ventana del proveedor (D-903, sin pruebas automáticas) |
| **Pruebas** | `apps/proveedores/tests/test_buzon.py`, sección 26 (CP-1623 a CP-1627) |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_12.md](Pruebas_Mutacion_Proveedores_12.md) |
| **Cambios en el proyecto** | Solo las pruebas y el documento de pantallas, aprobados por el autor (15/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores/tests/test_buzon.py`.

## 2. Resumen

Fallan las 7 ejecuciones nuevas: no existe la dirección `proveedores:procesar_correos` (`NoReverseMatch`) ni el botón. Pasan las 22 de las secciones 16 (los catálogos por correo), que no cambian.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1623 | `TestElBotonProcesarCorreos::test_el_boton_segun_el_permiso` | FALLÓ | `AssertionError: falta el botón` |
| CP-1624 | `TestElBotonProcesarCorreos::test_procesa_los_correos` | FALLÓ | `NoReverseMatch: Reverse for 'procesar_correos' not found.` |
| CP-1625 | `TestElBotonProcesarCorreos::test_la_cantidad_de_correos[0-se revisaron 0 correos.]` | FALLÓ | `NoReverseMatch` |
| CP-1625 | `TestElBotonProcesarCorreos::test_la_cantidad_de_correos[2-se revisaron 2 correos.]` | FALLÓ | `NoReverseMatch` |
| CP-1626 paso 1 | `TestElBotonProcesarCorreos::test_sin_la_casilla_configurada` | FALLÓ | `NoReverseMatch` |
| CP-1626 paso 2 | `TestElBotonProcesarCorreos::test_con_otra_revision_en_curso` | FALLÓ | `NoReverseMatch` |
| CP-1627 | `TestElBotonProcesarCorreos::test_sin_el_permiso_o_sin_sesion` | FALLÓ | `NoReverseMatch` |
