# Pruebas — Fase verde 8 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: los botones de la búsqueda no cambian la dirección (D-858); y la misma regla en descuentos (D-859) |
| **Pruebas** | CP-1535 (`apps/proveedores/tests/test_vistas_proveedores.py`) y CP-1536 (`apps/descuentos/tests/test_vistas_descuentos.py`) |
| **Documentos de pruebas** | [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) y [PRUEBAS_descuentos_pantallas.md](../../Descuentos/pruebas/PRUEBAS_descuentos_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_12.md](Pruebas_FRoja_Proveedores_12.md) |
| **Cambios en el proyecto** | El arreglo aprobado por el autor (14/11/2026, opción a): `hx-push-url="false"` en el botón &quot;Agregar proveedor&quot; de `proveedores.html`, con su comentario. Descuentos no cambia (ya lo tenía); se agrega su prueba. Detalle en IMPL-152. |

---

## 1. Ejecución

En el proyecto: `pytest apps/proveedores` y la suite completa, en dos partes por la memoria de la máquina (`--ignore=apps/ventas` y `apps/ventas`).

## 2. Resumen

| Ejecución | Pasan | Fallan | Omitidas |
|---|---|---|---|
| Proveedores | 319 | 2 | 0 |
| Suite completa, sin ventas | 2392 | 4 | 6 |
| Suite completa, ventas | 739 | 0 | 0 |
| **Suite completa** | **3131** | **4** | **6** |

Las que fallan son las esperadas: CP-1443 y CP-1444 (las pestañas de los pasos 7 y 12, D-799) y CP-1148 y CP-1149 (el botón Pedidos). Respecto de la [fase verde 7](Pruebas_FVerde_Proveedores_7.md) (3124 pasan), suman las 4 ejecuciones de D-857, CP-1535 y las 2 de CP-1536.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1535 | `TestLaDireccionDeLaPantalla::test_los_botones_de_la_busqueda_no_cambian_la_direccion` | PASÓ | — |
| CP-1536 | `TestLaDireccionDeLaPantalla::test_los_botones_de_los_filtros_no_cambian_la_direccion[plazo-descuentos:agregar_plazo]` | PASÓ | — |
| CP-1536 | `TestLaDireccionDeLaPantalla::test_los_botones_de_los_filtros_no_cambian_la_direccion[expiracion-descuentos:agregar_expiracion]` | PASÓ | — |

CP-1536 pasa desde el principio: el código de descuentos ya cumplía la regla. La [mutación 7](Pruebas_Mutacion_Proveedores_7.md) verifica que falla si se quita el atributo.
