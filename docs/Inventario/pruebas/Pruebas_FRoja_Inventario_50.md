# Pruebas — Fase roja 50 (TDD) — El botón del precio en masa no cambia la dirección

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | Inventario: el botón &quot;Modificar precio en masa&quot; (D-1295). |
| **Pruebas** | CP-2262 (`apps/inventario/tests/test_vistas_precio_en_masa.py::TestElBotonYLaVentana::test_el_boton_no_cambia_la_direccion`) |
| **Ejecución anterior** | [Pruebas_Mutacion_Inventario_33.md](Pruebas_Mutacion_Inventario_33.md) |
| **Cambios en el proyecto** | El defecto lo encontró el autor al probar el sistema: después de confirmar, la recarga mostraba la ventana sola, sin formato. Los documentos y la prueba fueron aprobados por el autor (respuesta 1223, 24/11/2026): D-1295 y CP-2262 en [PRUEBAS_inventario_precio_en_masa.md](PRUEBAS_inventario_precio_en_masa.md). Sin cambios en el código del sistema. |

---

## 1. Ejecución

En el proyecto, creando la base de prueba, solo las pruebas de inventario, porque es el único módulo que cambia: `pytest apps/inventario --create-db`.

## 2. Resumen

- **1 falla y 969 pasan.**
- Falla CP-2262. El botón &quot;Modificar precio en masa&quot; está dentro del formulario de los filtros, que tiene `hx-push-url="true"`, y no tiene `hx-push-url="false"`. Lo hereda, y abrir la ventana cambia la dirección del navegador.
