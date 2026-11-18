# Pruebas — Fase roja 38 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 25/10/2026 |
| **Módulo** | Gestión de inventario: la ventana del historial de un producto (CU-120) |
| **Pruebas** | `apps/inventario/tests/test_vistas_historial.py` (CP-551 a CP-557) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 21; D-289 a D-292) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_38.md](Pruebas_FVerde_Inventario_38.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

En una copia del proyecto se agregó como pieza vacía la dirección `historial_producto`, que responde una página vacía sin pedir la sesión. La tabla del inventario quedó como estaba, sin el botón del historial.

## 2. Resultado

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 8 |
| Pasaron | 0 |
| Fallaron | 8 |
| Omitidos | 0 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-551 | `test_sin_sesion_se_pide_iniciar_sesion` | FALLÓ | `assert 200 == 302` |
| CP-552 | `test_boton_a_la_derecha_del_nombre_en_cada_fila` | FALLÓ | `AssertionError: CLV001` |
| CP-553 | `test_muestra_las_entradas_de_la_mas_reciente_a_la_mas_vieja` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-554 | `test_un_fraccionado_no_tiene_compra_umbral_ni_reposicion` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-555 | `test_es_de_solo_lectura_y_no_controla_mas_que_la_sesion[dado_de_baja]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-555 | `test_es_de_solo_lectura_y_no_controla_mas_que_la_sesion[sin_permiso_de_inventario]` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |
| CP-556 | `test_producto_inexistente` | FALLÓ | `assert 'no existe' in ''` |
| CP-557 | `test_las_entradas_se_muestran_de_a_diez` | FALLÓ | `TypeError: 'NoneType' object is not subscriptable` |

Todas las fallas se deben a la regla nueva: la ventana vacía no pide la sesión, no muestra el producto ni sus entradas, no pagina ni informa un producto inexistente, y la tabla del inventario no tiene el botón del historial.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Inventario_39.md`).
