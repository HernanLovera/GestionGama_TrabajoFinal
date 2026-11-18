# Pruebas — Mutación 18 — Ventas

| | |
|---|---|
| **Fecha** | 04/11/2026 |
| **Módulo** | Gestión de ventas: anular una venta desde la pantalla (paso 9, D-396 a D-398) |
| **Código mutado** | `apps/ventas/models.py` (`plazo_anulacion_vigente` y su uso en `anular`), `apps/usuarios/servicios.py` (el permiso), `apps/ventas/forms.py` (`AnularVentaForm`), `apps/ventas/views/anulacion.py`, `_tabla_ventas.html`, `_modal_anular_venta.html`, `_modal_confirmar_anulacion.html` y `_modal_productos.html` |
| **Pruebas** | `apps/ventas/tests/test_vistas_anular.py`, `test_vistas_detalle.py`, `test_vistas_ventas.py` y `TestAnularLaVenta` de `test_registro.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_18.md](Pruebas_FVerde_Ventas_18.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas y sus propias bases de Redis. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **55** |
| Detectados | **52** |
| Sobreviven | **3** |

| Grupo | Mutantes | Detectados |
|---|---|---|
| Modelo: el plazo vigente y su uso al anular (M01 a M09) | 9 | 9 |
| El permiso (U01) | 1 | 1 |
| El formulario (F01 a F06) | 6 | 6 |
| Las vistas: el control común, los métodos, confirmar, volver y aplicar (V01 a V19) | 19 | 18 |
| La lista (T01 a T04) | 4 | 3 |
| La ventana de la anulación (A01 a A10) | 10 | 9 |
| La confirmación (C01 a C05) | 5 | 5 |
| Ver productos (P01) | 1 | 1 |

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| V12 volver muestra lo enviado y no lo validado | "Volver" muestra en la ventana lo que se envió, sin pasarlo por el formulario. | **Hueco.** D-396 dice que "Volver" muestra las notas validadas, pero ninguna prueba envía a "Volver" notas con espacios en los extremos: con el mutante se verían con los espacios. |
| T04 el detalle no ocupa la columna nueva | La fila que se despliega ocupa 6 columnas, aunque con el permiso la tabla tiene 7. | **Hueco de presentación.** Ningún caso dice que el detalle desplegado ocupe todo el ancho de la fila. |
| A03 Seleccionar no está elegido de entrada | Se quita el `selected` de "Seleccionar…". | **Equivalente.** Si ninguna opción está marcada, el navegador muestra la primera, que es "Seleccionar…": la ventana se ve igual. |

Al terminar, las tres copias quedaron iguales al proyecto.
