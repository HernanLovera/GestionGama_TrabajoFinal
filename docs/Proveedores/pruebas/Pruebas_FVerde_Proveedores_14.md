# Pruebas — Fase verde 14 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores: el botón &quot;Procesar correos&quot; (D-901, D-902) y el estilo de la ventana del proveedor (D-903) |
| **Pruebas** | `apps/proveedores/tests/test_buzon.py`, sección 26 (CP-1623 a CP-1627) |
| **Documentos de pruebas** | [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_20.md](Pruebas_FRoja_Proveedores_20.md) |
| **Cambios en el proyecto** | La implementación aprobada por el autor (15/11/2026): la dirección y la vista `procesar_correos`, el botón debajo de &quot;Consulta de disponibilidad&quot; y el estilo de la ventana de alta y modificación. Sin migraciones. Detalle en IMPL-158. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes (`--ignore=apps/ventas` y `apps/ventas`).

## 2. Resumen

| Ejecución | Pasan | Fallan | Omitidas |
|---|---|---|---|
| Suite completa, sin ventas | 2575 | 0 | 7 |
| Suite completa, ventas | 739 | 0 | 0 |
| **Suite completa** | **3314** | **0** | **7** |

Respecto de la [fase verde 13](Pruebas_FVerde_Proveedores_13.md) (3305), suman las 7 ejecuciones del botón y las 2 de CP-1622. CP-1505 (los textos de la ventana del proveedor) sigue pasando con el estilo nuevo.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado |
|---|---|---|
| CP-1623 | `TestElBotonProcesarCorreos::test_el_boton_segun_el_permiso` | PASÓ |
| CP-1624 | `TestElBotonProcesarCorreos::test_procesa_los_correos` | PASÓ |
| CP-1625 | `TestElBotonProcesarCorreos::test_la_cantidad_de_correos[0-se revisaron 0 correos.]` | PASÓ |
| CP-1625 | `TestElBotonProcesarCorreos::test_la_cantidad_de_correos[2-se revisaron 2 correos.]` | PASÓ |
| CP-1626 paso 1 | `TestElBotonProcesarCorreos::test_sin_la_casilla_configurada` | PASÓ |
| CP-1626 paso 2 | `TestElBotonProcesarCorreos::test_con_otra_revision_en_curso` | PASÓ |
| CP-1627 | `TestElBotonProcesarCorreos::test_sin_el_permiso_o_sin_sesion` | PASÓ |
