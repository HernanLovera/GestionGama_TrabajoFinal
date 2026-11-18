# Pruebas — Fase roja 12 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: los botones de la búsqueda no cambian la dirección (D-858) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_proveedores.py` (CP-1535) |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_6.md](Pruebas_Mutacion_Proveedores_6.md) |
| **Cambios en el proyecto** | Solo la prueba, aprobada por el autor (14/11/2026). |

---

## 1. Contexto

El autor encontró, al probar el alta en el navegador, que después de confirmar la pantalla mostraba la ventana del alta como página suelta, sin estilos, en la dirección /proveedores/agregar/ (el proveedor se registraba igual). La causa: el botón &quot;Agregar proveedor&quot; está dentro del formulario de la búsqueda, que tiene `hx-push-url="true"`, y lo hereda.

## 2. Ejecución

En el proyecto: `pytest apps/proveedores/tests/test_vistas_proveedores.py -k TestLaDireccion`.

## 3. Resultado

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1535 | `TestLaDireccionDeLaPantalla::test_los_botones_de_la_busqueda_no_cambian_la_direccion` | FALLÓ | `AssertionError`: el botón con `hx-get="/proveedores/agregar/"` no tiene `hx-push-url="false"` |

Falla por la regla que falta, no por un error de la prueba.

**Próximo paso:** el arreglo en la plantilla y la fase verde.
