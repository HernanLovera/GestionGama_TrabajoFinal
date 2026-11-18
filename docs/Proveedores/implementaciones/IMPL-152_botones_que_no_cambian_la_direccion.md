# IMPL-152: Los botones de la búsqueda no cambian la dirección

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores (pantalla); gestión de descuentos (solo una prueba) |
| **Tipo de cambio** | Corrección de un error encontrado por el autor: prueba nueva, fase roja, arreglo (fase verde), prueba de descuentos y verificación por mutación |
| **Aprobado por** | Autor del proyecto (14/11/2026): la opción a (el atributo en el botón, como en descuentos), la prueba general de CP-1535 y la prueba de descuentos (CP-1536) |
| **Decisiones** | D-858 (en [PRUEBAS_proveedores_pantallas.md](../pruebas/PRUEBAS_proveedores_pantallas.md)) y D-859 (en [PRUEBAS_descuentos_pantallas.md](../../Descuentos/pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Pruebas** | CP-1535 y CP-1536 |
| **Registros** | [Fase roja 12](../pruebas/Pruebas_FRoja_Proveedores_12.md), [fase verde 8](../pruebas/Pruebas_FVerde_Proveedores_8.md), [mutación 7](../pruebas/Pruebas_Mutacion_Proveedores_7.md) |

---

## 1. El problema

Al confirmar el alta de un proveedor, la pantalla mostraba la ventana del alta como página suelta, sin estilos, en la dirección /proveedores/agregar/; el proveedor se registraba igual. El botón &quot;Agregar proveedor&quot; está dentro del formulario de la búsqueda, que lleva la búsqueda a la dirección (`hx-push-url="true"`); HTMX hace que lo de adentro lo herede, así que abrir la ventana cambiaba la dirección, y la recarga después de confirmar abría esa dirección. Descuentos tiene la misma situación, ya resuelta con `hx-push-url="false"` en sus botones, pero sin prueba.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/proveedores/templates/proveedores/proveedores.html` | `hx-push-url="false"` en &quot;Agregar proveedor&quot;, y en el comentario de la búsqueda, por qué lo llevan los botones del formulario. |
| `apps/proveedores/tests/test_vistas_proveedores.py` | CP-1535: todo elemento que hace un pedido dentro del formulario de la búsqueda lleva `hx-push-url="false"` (cuida también los botones futuros, como &quot;Consulta de disponibilidad&quot; en el paso 7). |
| `apps/descuentos/tests/test_vistas_descuentos.py` | CP-1536: la misma regla en el formulario de los filtros, en las dos pestañas. |
| Documentos | `PRUEBAS_proveedores_pantallas.md` (D-858, CP-1535), `PRUEBAS_descuentos_pantallas.md` (D-859, CP-1536), los registros y este IMPL. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 12 (en el proyecto) | CP-1535 falla: el botón no tiene el atributo. |
| Fase verde 8: suite completa (en el proyecto) | **3131 pasan, 4 fallan (CP-1443, CP-1444, CP-1148 y CP-1149, esperado), 6 omitidas.** |
| Mutación 7 | 4 de 4 detectados. |
| pre-commit | Sin problemas. |

## 4. Pendiente

- El autor: volver a probar el alta en el navegador.
- Paso 7: el botón &quot;Consulta de disponibilidad&quot; llevará `hx-push-url="false"` (CP-1535 lo exige).
