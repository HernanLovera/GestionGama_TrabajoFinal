# IMPL-168: la edición manual del catálogo, el nombre obligatorio y la carga que actualiza solo el precio

| | |
|---|---|
| **Fecha** | 18/11/2026 |
| **Módulo** | Gestión de proveedores |
| **Tipo de cambio** | Cambio pedido por el autor: decisiones, pruebas, fase roja, implementación con migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (18/11/2026): las reglas (respuestas 451 a 472), los documentos, las pruebas, la implementación con los casos adaptados (respuesta 473), la migración con respaldo y el caso agregado por la mutación (474) |
| **Decisiones** | D-968 a D-970 ([PRUEBAS_proveedores_modelos.md](../pruebas/PRUEBAS_proveedores_modelos.md)); D-971 a D-974 ([PRUEBAS_proveedores_pantallas.md](../pruebas/PRUEBAS_proveedores_pantallas.md)); cambian D-791, D-827, D-875 y D-952 |
| **Pruebas** | CP-1769 a CP-1781 (`test_catalogo.py` sección 20 y `test_tablas.py`), CP-1782 a CP-1793 (`test_vistas_ver_catalogo.py`, secciones 41 a 46); adaptados CP-1485, CP-1432, CP-1495, CP-1518, CP-1538, CP-1570, CP-1574, CP-1713, CP-1721 y la preparación de los casos del gráfico |
| **Documentación** | CU-27, CU-36, RF-08, RF-20, modelo relacional (`ItemCatalogoPrecios`) |

---

## 1. Qué se resolvió

- **La edición manual.** En "Ver catálogo", abajo a la izquierda, el botón "Modificar catálogo manualmente" (solo con el permiso de modificar proveedores y un proveedor activo con catálogo). El modo edición permite cambiar el código del sistema (vacío, o el de un producto empaquetado activo, sin repetirlo), el nombre (obligatorio, hasta 300) y el precio de cada fila; el código del proveedor no cambia. Se envían solo las filas cambiadas; una confirmación muestra una línea por fila; su Cancelar vuelve con lo escrito. Se guarda todo junto, con el catálogo bloqueado; si el catálogo cambió mientras se editaba (o el envío está alterado), no se guarda nada y se vuelve con los datos actuales. Se anuncia "Modificación manual de catálogo". El archivo descargable sigue siendo el original.
- **El nombre obligatorio** en todo el catálogo: la lectura rechaza una fila sin nombre, y el modelo y la base no lo aceptan. La migración `proveedores/0007` pone "Sin nombre" a las filas vacías antes de la regla.
- **Un catálogo nuevo actualiza solo el precio** de las filas que ya estaban: el nombre guardado (también el cambiado a mano) se conserva, y la vinculación con el inventario usa ese nombre.
- **El límite de campos de un envío** (`DATA_UPLOAD_MAX_NUMBER_FIELDS`) lo subió el autor a 10.000 en `config/settings/base.py`.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/proveedores/catalogo.py` | "Fila N: falta el nombre.". |
| `apps/proveedores/models.py` | El nombre del item, obligatorio (con su regla en la base); la carga conserva el nombre; `CatalogoPrecios.revisar_cambios` y `modificar_filas`; `detalle_de_la_edicion`. |
| `apps/proveedores/migrations/0007_nombre_obligatorio_del_catalogo.py` | Nueva: "Sin nombre" a las filas vacías, las comprobaciones pendientes y la regla. |
| `apps/proveedores/forms.py` | `EdicionCatalogoForm`; sin el aviso del nombre vacío del gráfico (respuesta 473). |
| `apps/proveedores/views/proveedores.py` | `editar_catalogo`, `confirmar_catalogo`, `volver_catalogo` y `aplicar_catalogo`, con sus auxiliares; el botón en "Ver catálogo". |
| `apps/proveedores/urls.py` | Las cuatro direcciones. |
| `apps/proveedores/templates/proveedores/partials/_modal_editar_catalogo.html` | Nueva: el modo edición, con su script. |
| `apps/proveedores/templates/proveedores/partials/_modal_catalogo.html` | El botón. |
| `static/css/proveedores.css` | El botón y los campos del modo edición. |
| `apps/proveedores/tests/` | `test_catalogo.py`, `test_tablas.py`, `test_vistas_ver_catalogo.py` y `test_vistas_grafico.py`. |
| Documentos | D-968 a D-974, las secciones 20 (modelo) y 41 a 46 (pantallas), los casos adaptados y los cambios al TF (también en `Extras/Cambios_pendientes_documentacion3.md`, 1.7). |

## 3. Registros

- [Pruebas_FRoja_Proveedores_24.md](../pruebas/Pruebas_FRoja_Proveedores_24.md): 44 fallan y 590 pasan.
- [Pruebas_FVerde_Proveedores_18.md](../pruebas/Pruebas_FVerde_Proveedores_18.md): la suite completa, 3484 pasan, ninguna falla, 7 omitidas.
- [Pruebas_Mutacion_Proveedores_17.md](../pruebas/Pruebas_Mutacion_Proveedores_17.md): 25 de 25 detectados, con un paso agregado a CP-1790 (respuesta 474).

## 4. Problemas y cambios durante el trabajo

- **Pruebas anteriores no previstas.** Al implementar fallaron otras pruebas que suponían el nombre opcional o la carga que cambia el nombre: CP-1495, CP-1721, la preparación de los casos del gráfico y CP-1570 y CP-1574 (el aviso del nombre vacío, que ya no puede pasar). Se adaptaron con la aprobación del autor; el aviso se quitó del código (respuesta 473).
- **La migración** fallaba en las pruebas porque PostgreSQL no deja cambiar la tabla con comprobaciones pendientes; se agregó `SET CONSTRAINTS ALL IMMEDIATE` antes del cambio.

## 5. En el servidor

`migrate` aplica la `0007` (después de la `0006`, que vacía los datos del módulo). El autor tiene que agregar en el servidor el mismo `DATA_UPLOAD_MAX_NUMBER_FIELDS = 10000` si `base.py` no se sube con el código.

## 6. Pendiente

- Revisar en el navegador el modo edición (el script que envía solo las filas cambiadas).
- Para otro momento: el paso 9 (cierre y comparación, CU-34).
