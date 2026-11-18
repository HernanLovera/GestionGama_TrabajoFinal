# IMPL-148: El alta, la modificación y la baja de proveedores (paso 3)

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores (ventanas); roles (tres permisos nuevos) |
| **Tipo de cambio** | Pruebas nuevas, fases rojas (en el proyecto y en una copia), implementación (fase verde), ajuste de lo esperado en otras pruebas y verificación por mutación |
| **Aprobado por** | Autor del proyecto (14/11/2026): las decisiones D-809 a D-824, las pruebas y los ajustes de CP-1445, CP-1446, CP-1032, CP-1033, CP-1061, CP-1067 y CP-1126, la implementación (con el formulario de la contraseña propio, las funciones auxiliares de la vista y los textos de &quot;no tiene acceso&quot;), la migración de los permisos (aplicada con respaldo) y dejar sin prueba el mutante A23 |
| **Decisiones** | D-809 a D-824 (en [PRUEBAS_proveedores_pantallas.md](../pruebas/PRUEBAS_proveedores_pantallas.md)) |
| **Pruebas** | CP-1457 a CP-1483; CP-1484 (en [PRUEBAS_roles_modelos.md](../../Roles/pruebas/PRUEBAS_roles_modelos.md)) |
| **Documentación** | CU-28 a CU-30; CO-32 a CO-36 y sus DSS y DSD; RF-09, RF-20, RF-21; RNF-10 |
| **Registros** | [Fase roja 5](../pruebas/Pruebas_FRoja_Proveedores_5.md), [fase roja 6](../pruebas/Pruebas_FRoja_Proveedores_6.md), [fase verde 4](../pruebas/Pruebas_FVerde_Proveedores_4.md), [mutación 3](../pruebas/Pruebas_Mutacion_Proveedores_3.md) |

---

## 1. Qué se resolvió

- **El alta** (CU-28): &quot;Agregar proveedor&quot; abre la ventana con Nombre, Correo electrónico, Dirección (opcional) y Teléfono (opcional); Aceptar valida y pide la confirmación (¿Está seguro de que quiere dar de alta al proveedor … (correo)?); Aceptar en la confirmación registra, anuncia &quot;Alta de proveedor&quot; y recarga con el mensaje.
- **La modificación** (CU-29): la misma ventana, sin el correo, con los datos actuales.
- **La baja** (CU-30): controla primero los pedidos y las consultas pendientes (si hay, los informa sin pedir la confirmación); la confirmación avisa lo que el proveedor deja de hacer y pide la contraseña del usuario; Aceptar vuelve a controlar los pendientes y da de baja de forma lógica.
- **Los permisos** `proveedores.alta_proveedor`, `modificar_proveedor` y `baja_proveedor`, solo para el Gerente: cada botón aparece con su permiso y solo en los proveedores activos; cada pedido controla el permiso en el servidor.
- Ninguna operación le envía correos al proveedor.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/proveedores/forms.py` | `ProveedorAltaForm`, `ProveedorModificacionForm` (campos explícitos; las reglas y los mensajes del modelo) y `ConfirmacionContrasenaForm` (propio del módulo, como el de usuarios). |
| `apps/proveedores/views/proveedores.py` | Las diez vistas (mostrar, confirmar, volver y aplicar del alta y de la modificación; confirmación y aplicar de la baja) y las funciones `aviso`, `recargar`, `nombre_y_correo` y `proveedor_a_operar`, como en clientes. |
| `apps/proveedores/urls.py` | Las diez direcciones. |
| `apps/proveedores/templates/proveedores/partials/_modal_proveedor.html` (nuevo) | La ventana del alta y de la modificación (la de clientes, con sus textos). |
| `apps/proveedores/templates/proveedores/proveedores.html` y `partials/_tabla_proveedores.html` | &quot;Agregar proveedor&quot;, modificar y dar de baja, según el permiso y el estado; los mensajes arriba de la lista. |
| `apps/roles/migrations/0006_permisos_de_proveedores.py` (nuevo) | Los tres permisos, para el Gerente. **Aplicada en la base de desarrollo** con permiso del autor, después del respaldo `respaldos/gamagestion_antes_permisos_abm_proveedores_20261114.dump`. |
| Pruebas | `apps/proveedores/tests/test_vistas_abm.py` (nuevo); ajustes en `test_vistas_proveedores.py`, `apps/roles/tests/test_models.py`, `test_admin.py` y `apps/usuarios/tests/test_servicios.py`; CP-1484. |
| Documentos | `PRUEBAS_proveedores_pantallas.md`, los registros del paso, este IMPL, `PRUEBAS_roles_modelos.md`, `PRUEBAS_roles_pantallas.md`, `PRUEBAS_usuarios_modelos.md` y `Cambios_pendiente_documentacion2.md` (sección 1.7). |

## 3. Problemas y errores

- **Las pruebas que fijan los permisos y los botones** se previeron desde el principio (lección del paso 2): CP-1445 y CP-1446 dejaron de verificar los botones que ahora dependen del permiso, y las de roles y usuarios pasaron a 36 permisos.
- **El fin de línea en la copia de la mutación.** El script de la mutación restaura los archivos de la copia con el fin de línea de Windows; el contenido es el mismo. El proyecto no se toca.
- **A23** (un rechazo del modelo al aceptar el alta) no se puede provocar desde la pantalla sin simular una pieza propia: queda sin prueba de pantalla (D-824).

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 5 (en el proyecto) | 42 fallan por lo que falta (las direcciones, los permisos, los botones). |
| Fase roja 6 (en una copia, con las vistas vacías) | 35 de 35 fallan por su regla. |
| Fase verde 4: proveedores, roles y servicios de usuarios (en el proyecto) | 388 pasan, 2 fallan (CP-1443 y CP-1444, esperado). |
| Fase verde 4: suite completa (en una copia con el mismo código) | **3039 pasan, 4 fallan (CP-1443, CP-1444, CP-1148 y CP-1149, esperado), 6 omitidas.** |
| Mutación 3 | 38 de 39 detectados; A23 sin prueba por decisión del autor. Los 28 casos con un mutante propio. |
| `check`, `migrate --check` y pre-commit | Sin problemas. |
| Pautas de seguridad | Las vistas usan solo `cleaned_data`; el permiso se controla en el servidor en los diez pedidos; el proveedor se busca por id y se controla su estado en cada paso; los formularios tienen sus campos explícitos (el correo y la baja no se pueden alterar, CP-1483); la contraseña la controla un formulario, comparándola cifrada. |

## 5. Pendiente

- Al desplegar: aplicar las migraciones `proveedores.0001`, `roles.0005` y `roles.0006` en el servidor.
- Verificación manual del autor: las ventanas en el navegador (el alta, la modificación, la baja con la contraseña).
- Paso 4: el catálogo de precios (CU-27): el campo del archivo en el alta y la modificación, su lectura y su procesamiento.
