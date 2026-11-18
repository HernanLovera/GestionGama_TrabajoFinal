# Pruebas — Mutación 17 — Ventas

| | |
|---|---|
| **Fecha** | 01/11/2026 |
| **Módulo** | Gestión de ventas: corrección del registro con formularios (D-390 a D-395) |
| **Código mutado** | `apps/ventas/forms.py`, `apps/ventas/views/registro.py`, `_modal_registrar_venta.html` y `_modal_confirmar_venta.html` |
| **Pruebas** | `apps/ventas/tests/test_vistas_registro.py` y `apps/ventas/tests/test_vistas_cobro.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_17.md](Pruebas_FVerde_Ventas_17.md) |
| **Método** | El mismo catálogo de la [mutación 16](Pruebas_Mutacion_Ventas_16.md), en tres copias con su propia base de pruebas y sus propias bases de Redis. F13 cambió de sentido con D-395: ahora el mutante conserva los espacios (antes los quitaba). |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **36** |
| Detectados | **36** |
| Sobreviven | **0** |

## 2. Los mutantes que sobrevivían en la mutación 16

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| F02 la cantidad no acepta la coma | Detectado | CP-693 (paso 2, con coma) |
| F13 el comentario conserva los espacios | Detectado | CP-702 |
| R03 lo cargado sin armar no se controla | Detectado | CP-774 |

Los otros 33 se detectan con las mismas pruebas que en la mutación 16.

Al terminar, las tres copias quedaron iguales al proyecto.
