# IMPL-147: La pantalla de proveedores (paso 2)

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores (pantalla); roles (un permiso nuevo); menú lateral |
| **Tipo de cambio** | Pruebas nuevas, fases rojas (en el proyecto y en una copia), implementación (fase verde), ajuste de lo esperado en pruebas de roles y usuarios, y verificación por mutación |
| **Aprobado por** | Autor del proyecto (14/11/2026): las decisiones D-798 a D-808, las pruebas, la implementación con las tres pestañas, la migración del permiso (aplicada con respaldo), el ajuste de lo esperado en las pruebas de roles y usuarios y el caso CP-1456 |
| **Decisiones** | D-798 a D-808 (en [PRUEBAS_proveedores_pantallas.md](../pruebas/PRUEBAS_proveedores_pantallas.md)) |
| **Pruebas** | CP-1439 a CP-1455; CP-1456 (en [PRUEBAS_roles_modelos.md](../../Roles/pruebas/PRUEBAS_roles_modelos.md)); lo esperado de CP-1032, CP-1033, CP-1061, CP-1067, CP-1123, CP-1124, CP-1193, CP-1313 y CP-1126 |
| **Documentación** | CU-31; RF-09, RF-20, RF-21; la imagen de la pantalla aportada por el autor |
| **Registros** | [Fase roja 3](../pruebas/Pruebas_FRoja_Proveedores_3.md), [fase roja 4](../pruebas/Pruebas_FRoja_Proveedores_4.md), [fase verde 3](../pruebas/Pruebas_FVerde_Proveedores_3.md), [mutación 2](../pruebas/Pruebas_Mutacion_Proveedores_2.md) |

---

## 1. Qué se resolvió

- **La pantalla de proveedores** (`proveedores/`), como la imagen del autor: el título con el total, las tres pestañas (&quot;Proveedores&quot; activa; &quot;Consultas de disponibilidad&quot; y &quot;Gráfico precios&quot; se ven, pero no llevan a ningún lado hasta los pasos 7 y 12), la búsqueda por nombre a medida que se escribe con los botones &quot;Agregar proveedor&quot; y &quot;Consulta de disponibilidad&quot; a la derecha, y la tabla con todos los proveedores (activos y dados de baja) ordenados por nombre: Nombre, Correo, Catálogo (&quot;Ver catálogo&quot;), Pedido pendiente (&quot;Ver pedidos pendientes&quot;), Estado (Activo o Inactivo) y Acciones (modificar y dar de baja). La flecha de cada fila despliega la dirección y el teléfono, tal como se guardaron (&quot;—&quot; si faltan). 15 por página. Los botones todavía no hacen nada (D-803).
- **El permiso `proveedores.ver_proveedores`**, para Gerente y Empleado, con una migración de datos de roles.
- **El botón &quot;Proveedores&quot; del menú**, en la sección Operación (después de Pedidos), según el permiso y marcado como activo en su pantalla.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `config/urls.py` | La dirección `proveedores/`. |
| `apps/proveedores/urls.py` (nuevo) | `proveedores:proveedores`. |
| `apps/proveedores/views.py` (borrado) y `apps/proveedores/views/` (nuevo) | La vista `proveedores` en `views/proveedores.py` y el `__init__.py` con `from .proveedores import *`, como los demás módulos. |
| `apps/proveedores/forms.py` (nuevo) | `FiltroProveedoresForm`. |
| `apps/proveedores/templates/proveedores/` (nuevo) | `proveedores.html`, `partials/_tabla_proveedores.html` y `partials/_respuesta_filtrado.html`. |
| `static/css/proveedores.css` (nuevo) | Los botones a la derecha de la búsqueda, la fila que se despliega y las etiquetas de estado (copiadas de usuarios y clientes, aprobado). |
| `templates/partials/sidebar.html` | El botón Proveedores, de Administración a Operación, según el permiso. |
| `apps/roles/migrations/0005_permiso_de_ver_proveedores.py` (nuevo) | El permiso, para Gerente y Empleado. **Aplicada en la base de desarrollo** con permiso del autor, después del respaldo `respaldos/gamagestion_antes_permiso_proveedores_20261114.dump`. |
| `apps/proveedores/tests/test_vistas_proveedores.py` (nuevo) | CP-1439 a CP-1455. |
| `apps/roles/tests/` y `apps/usuarios/tests/test_servicios.py` | Lo esperado por el permiso nuevo (33 permisos, el Empleado 32, cinco módulos) y CP-1456 (la migración). |
| Documentos | `PRUEBAS_proveedores_pantallas.md` (nuevo), los registros del paso, este IMPL, `PRUEBAS_roles_modelos.md`, `PRUEBAS_roles_pantallas.md` y `PRUEBAS_usuarios_modelos.md`; los cambios al TF en la sección 5 del documento de pantallas y en `Cambios_pendiente_documentacion2.md` (sección 1.7). |

## 3. Problemas y errores

- **Las pruebas de roles y usuarios que fijan los permisos del sistema.** Al agregar el permiso, diez pruebas de roles y de usuarios (CP-1032, CP-1033, CP-1061, CP-1067, CP-1123, CP-1124, CP-1193, CP-1313 y CP-1126) quedaron con lo esperado desactualizado: el sistema hacía lo correcto. No se previó al armar las pruebas del paso; se vio al correr la suite completa en la copia. Con aprobación del autor se actualizó lo esperado y se agregó CP-1456, como CP-1361 para el permiso de reactivar clientes.
- **Las pestañas de los pasos 7 y 12.** Primero se propuso mostrar solo la pestaña de la pantalla actual; el autor pidió que se vean las tres, aunque dos todavía no lleven a ningún lado. CP-1443 y CP-1444 fallan hasta esos pasos, como se acordó (D-799).

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 3 (en el proyecto) | 27 de 27 fallan: `NoReverseMatch`, sin la dirección. |
| Fase roja 4 (en una copia, con la vista vacía) | 25 fallan por su regla; 2 pasan (casos de &quot;no ocurre&quot;, cubiertos en la mutación). |
| Fase verde 3: proveedores, roles y servicios de usuarios (en el proyecto) | 352 pasan, 2 fallan (CP-1443 y CP-1444, esperado). |
| Fase verde 3: suite completa (en el proyecto) | **3003 pasan, 4 fallan (CP-1443, CP-1444, CP-1148 y CP-1149, esperado), 6 omitidas.** |
| Mutación 2 | 36 de 36 detectados. |
| `check`, `migrate --check` y pre-commit | Sin problemas. |

## 5. Pendiente

- **La descripción del rol Empleado** (&quot;Gestión de productos, descuentos, ventas, reservas y clientes.&quot;) no menciona los proveedores: el autor la cambiará con una migración más adelante.
- Al desplegar: aplicar las migraciones `proveedores.0001` y `roles.0005` en el servidor.
- Paso 3: el alta, la modificación y la baja de proveedores (CU-28 a CU-30), con los botones que hoy no hacen nada.
