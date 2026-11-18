# Pruebas — Fase verde 34 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 7, fraccionamiento. Diseño nuevo del formulario |
| **Pruebas** | Todas las del proyecto; detalle de CP-253 |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 16) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_33.md](Pruebas_FRoja_Inventario_33.md) |
| **Cambio previo a esta ejecución** | El diseño nuevo del formulario, aprobado por el autor (IMPL-046): `_modal_fraccionar.html` con el recuadro del paquete, el campo "Paquetes a fraccionar" y la cuenta que se actualiza mientras se escribe (JavaScript), y sus estilos en `modales.css`. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **686** |
| Pasaron (`.`) | **672** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **14** |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) |

## 2. Resultado de CP-253

| CP | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|
| CP-253 | `test_formulario_con_los_datos_del_paquete[unidades-textos0]` | `.` | PASÓ |
| CP-253 | `test_formulario_con_los_datos_del_paquete[peso-textos1]` | `.` | PASÓ |
| CP-253 | `test_formulario_con_los_datos_del_paquete[peso_con_decimales-textos2]` | `.` | PASÓ |
| CP-253 | `test_formulario_con_los_datos_del_paquete[un_paquete-textos3]` | `.` | PASÓ |

**Interpretación.** Los cuatro casos de CP-253, que fallaban contra la plantilla anterior (fase roja 33), pasan con el diseño nuevo. El resto no cambió. La actualización de la cuenta mientras se escribe ocurre en el navegador y la revisa el autor a mano (D-138).
