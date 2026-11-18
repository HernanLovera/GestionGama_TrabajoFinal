# IMPL-142: Reactivar clientes y usuarios

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulos** | Clientes, usuarios y roles |
| **Tipo de cambio** | Casos de uso nuevos del TF del 13/11/2026 (CU-127 y CU-128), con TDD |
| **Aprobado por** | Autor del proyecto: hacer los dos en un mismo paso; el botón &quot;Reactivar&quot; dorado con un rayo y estilo propio (`btn-reactivar`); el permiso `clientes.reactivar_cliente` para los roles que dan de baja clientes; la contraseña del gerente en la reactivación de usuarios; que el usuario vuelva con los roles que todavía tiene; los textos; los nombres (`reactivar()`, las vistas, las direcciones, la acción del admin, la migración `0004_permiso_de_reactivar_clientes` con `agregar_permiso` y `quitar_permiso`, `cliente_a_reactivar`, `usuario_a_reactivar`, `test_reactivar_usuario.py` y las ayudas de las pruebas); dejar los enlaces de reserva viejos como están; la acción &quot;Reactivar los seleccionados&quot; en el admin; el respaldo y la migración de la base real |
| **Decisiones** | D-744, D-745 (modelo de clientes), D-746 a D-748 (pantallas de clientes), D-749 (modelo de usuarios), D-750, D-751 (pantallas de usuarios), D-752 (modelo de roles) |
| **Registros** | [Fase roja 16](../pruebas/Pruebas_FRoja_Clientes_16.md), [fase verde 14](../pruebas/Pruebas_FVerde_Clientes_14.md), [mutación 13](../pruebas/Pruebas_Mutacion_Clientes_13.md) |

---

## 1. Qué se resolvió

- **Reactivar un cliente (CU-127):** un cliente inactivo tiene el botón &quot;Reactivar&quot; (con el permiso nuevo). Pide la confirmación; al aceptar, vuelve a estar activo, recibe un correo, se anuncia &quot;Reactivación de cliente&quot; y se recarga la pantalla con el mensaje. Vuelve a recibir promociones y a poder reservar.
- **Reactivar un usuario (CU-128):** solo el gerente; un usuario inactivo tiene el botón &quot;Reactivar&quot;. La confirmación pide la contraseña del gerente, como la baja. Al aceptar, la cuenta vuelve a estar activa con los roles que todavía tiene (un rol dado de baja ya se le quitó), recibe un correo, se anuncia &quot;Reactivación de usuario&quot; y puede volver a iniciar sesión.
- **El permiso nuevo:** `clientes.reactivar_cliente`. En la base real lo recibieron los roles 1, 2, 4 y 5, los que tienen el permiso de dar de baja clientes.
- **El admin de clientes:** la acción &quot;Reactivar los seleccionados&quot;, sin correos.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/clientes/models.py` | `Cliente.reactivar()`. |
| `apps/clientes/admin.py` | La acción `reactivar`. |
| `apps/clientes/views/clientes.py` y `urls.py` | `cliente_a_reactivar`, `reactivar_cliente` y `aplicar_reactivar_cliente`, con sus direcciones. |
| `apps/clientes/templates/clientes/partials/_tabla_clientes.html` | El botón &quot;Reactivar&quot; en los inactivos. |
| `apps/usuarios/models.py` | `Usuario.reactivar()`. |
| `apps/usuarios/views/usuarios.py` y `urls.py` | `usuario_a_reactivar`, `reactivar_usuario` y `aplicar_reactivar_usuario`, con sus direcciones. |
| `apps/usuarios/templates/usuarios/partials/_tabla_usuarios.html` | El botón &quot;Reactivar&quot; en los inactivos. |
| `static/css/modales.css` | El estilo `.btn-reactivar` (dorado, con el ícono). |
| `apps/roles/migrations/0004_permiso_de_reactivar_clientes.py` (nuevo) | El permiso nuevo, para los roles que dan de baja clientes. **Aplicada a la base real.** |
| Pruebas | Las secciones nuevas de clientes, usuarios y roles, `test_reactivar_usuario.py` (nuevo) y los conteos de permisos (32 y 31). |
| Documentos | D-744 a D-752, los casos, los conteos de permisos en los documentos de roles y de usuarios, y tres filas nuevas en `Cambios_pendiente_documentacion2.md` (RF-20, la contraseña en CU-128 y la precondición de CU-127). |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| `pytest` completo, en el proyecto | **2780 pasan, 2 fallan (CP-1148 y CP-1149, el botón Pedidos, esperado), 6 omitidas.** |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |
| Mutación | 24 de 24 (ver la mutación 13 de clientes). |
| Verificación manual | A cargo del autor: el botón dorado con el rayo en los clientes y usuarios inactivos (recargando con Ctrl+F5); reactivar un cliente y un usuario, y que el usuario reactivado pueda iniciar sesión. |

## 4. Para tener en cuenta

- **Respaldo de la base antes de migrar:** `respaldos/gamagestion_antes_reactivacion_20261113.dump`.
- **Respaldo de los archivos originales:** `scratchpad/respaldo_reactivar_codigo` (código), `scratchpad/respaldo_reactivar_docs` y `respaldo_reactivar_docs2` (documentos) y `scratchpad/respaldo_cambios_pendientes_reactivar.md`.
- **Un cambio del autor en el medio:** `apps/inventario/models.py` tenía cambios en los comentarios hechos por el autor en el proyecto; se conservaron y se copiaron a las copias de prueba antes de mutar.
- **Enlaces de reserva viejos:** un enlace enviado antes de la baja vuelve a valer si el cliente se reactiva dentro de sus 24 horas (decisión del autor).
