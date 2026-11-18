# IMPL-053: el stock no se modifica a mano

| | |
|---|---|
| **Fecha** | 19/10/2026 |
| **Módulo** | Gestión de inventario (modelo, formularios, plantillas, vistas y admin) |
| **Tipo de cambio** | Cambio de alcance pedido por el autor: pruebas modificadas y eliminadas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (19/10/2026): decisiones, pruebas, la ayuda de pruebas `cambiar_stock`, implementación y admin |
| **Decisiones** | D-179 a D-181 (en [PRUEBAS_inventario_modelos.md](../pruebas/PRUEBAS_inventario_modelos.md)); D-47 queda sin efecto |
| **Pruebas** | Modificados: CP-61, CP-64, CP-67, CP-76, CP-77, CP-96, CP-98, CP-103 a CP-105, CP-112, CP-126, CP-127, CP-202, CP-203, CP-206, CP-207, CP-209, CP-212 y CP-213. Eliminados: CP-66, CP-78 y CP-210 |
| **Documentación** | CU-02, CU-05, CU-91; CO-04, CO-08 y sus DSS y DSD; RF-03; RNF-07 |

---

## 1. Qué se resolvió

El autor decidió que el stock de los productos (empaquetados y fraccionados) ya no se modifique a mano: solo lo cambian los procesos del sistema (fraccionamiento, ventas, pedidos, lotes vencidos). El campo de stock desaparece de las pantallas de modificación, y lo que dependía de modificarlo a mano se rehace sobre los procesos.

## 2. Decisiones del autor

| Decisión | Contenido |
|---|---|
| D-179 | El stock sale de la modificación (modelo y pantallas) y, si una pantalla lo recibe, lo ignora. El stock inicial del alta se mantiene. El admin se comporta igual que el sistema: en el alta se cargan todos los datos y, al modificar, quedan de solo lectura los que la pantalla no permite cambiar. D-47 queda sin efecto. |
| D-180 | Las reacciones al cambio de stock se mantienen al guardar, para cualquier proceso: carga o descuento de lotes (D-77) y reposición automática (D-70). |
| D-181 | Se eliminan CP-66, CP-78 y CP-210; lo que cubrían ya lo prueban CP-49, CP-75 y CP-80. |

Los cambios que hay que hacer en el TF (CU-02, CU-05, CU-91, CO-04, CO-08 y sus DSS y DSD) están en la sección 8 del documento de pruebas del modelo y en la sección 6 del de pantallas.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | Casos modificados y eliminados, con su documentación. Aprobados por el autor, con la ayuda de pruebas `cambiar_stock(producto, cantidad)` (cambia el stock como lo hará un proceso del sistema). | [PRUEBAS_inventario_modelos.md](../pruebas/PRUEBAS_inventario_modelos.md), [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) |
| Fase roja | En el proyecto: **33 fallan** por la regla nueva. | [Pruebas_FRoja_Inventario_35.md](../pruebas/Pruebas_FRoja_Inventario_35.md) |
| Implementación | Verificada en una copia y aprobada; el autor amplió el admin a todos los datos que la pantalla no permite modificar. | — |
| Fase verde | **826 pasan, 0 fallan, 9 omitidas.** | [Pruebas_FVerde_Inventario_36.md](../pruebas/Pruebas_FVerde_Inventario_36.md) |
| Mutación | 8 mutaciones, 8 detectadas. | [Pruebas_Mutacion_Inventario_18.md](../pruebas/Pruebas_Mutacion_Inventario_18.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | `ProductoEmpaquetado.modificar(...)` sin `cant_stock`; `ProductoFraccionado.modificar(nombre)`; `save()` del empaquetado sin el parámetro `iniciar_reposicion` (existía solo para la modificación manual). |
| `apps/inventario/forms.py` | Los formularios de modificación del empaquetado y del fraccionado pierden el campo de stock (y el del fraccionado, su validación). |
| `apps/inventario/views/comunes.py` | El contexto del modal de modificación ya no incluye `stock_decimal`. |
| Plantillas `_modal_producto_empaquetado.html` y `_modal_producto_fraccionado.html` | Sin el campo de stock. |
| `apps/inventario/admin.py` | `get_readonly_fields` en los dos productos: al modificar, el empaquetado deja de solo lectura el código, si es fraccionable, la medición, el contenido del paquete, si es expirable y el stock; el fraccionado, el código y el paquete de origen. El stock del fraccionado es siempre de solo lectura (nace en 0). |
| Pruebas | `test_models.py` y `test_vistas_modificar_producto.py`. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas; sin migraciones (el campo sigue existiendo). |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **826 pasan, 0 fallan, 9 omitidas** (fase verde 36). |

## 6. Resultado obtenido y estado de los casos de prueba

Los casos modificados quedaron aprobados a partir de la fase verde 36, salvo CP-112, que sigue omitido hasta implementar la carga de lotes de descuentos.
