# IMPL-117: la baja de un rol

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de roles |
| **Tipo de cambio** | Paso 5 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto: listar a los usuarios activos y dados de baja con su DNI, los textos de la confirmación, marcar a los que quedarán sin roles (pedido del autor), las decisiones y los casos, la función `rol_a_dar_de_baja`, las vistas y sus direcciones, la lista opcional en la ventana de confirmación común, la implementación y el registro de B02 como no cubierto |
| **Decisiones** | D-630 a D-636 (en [PRUEBAS_roles_pantallas.md](../pruebas/PRUEBAS_roles_pantallas.md)) |
| **Pruebas** | CP-1218 a CP-1225, nuevos |
| **Documentación** | CU-72, CO-79, CO-80, RF-21 |

---

## 1. Qué se resolvió

- **El botón "Dar de baja rol"** abre la confirmación: "¿Está seguro de que quiere dar de baja el rol "Cajero"?", con "Se les quitará este rol a los siguientes usuarios:" y la lista de los usuarios que lo tienen (activos y dados de baja), ordenados por apellido y nombre, con su DNI con puntos: "Juan Pérez (30.123.456)". A los que tienen solo ese rol se les agrega " — quedará sin roles". Sin usuarios: "Ningún usuario tiene este rol." La lista se desplaza si es larga.
- **Aceptar** da de baja el rol con `dar_baja` (que se lo quita a quienes lo tengan en ese momento), recarga la pantalla con "Rol "Cajero" dado de baja con éxito." y anuncia "Baja de rol". Si el rol ya está dado de baja, lo informa la ventana de aviso; una falla inesperada: "No se pudo dar de baja el rol." **Cancelar** cierra la ventana.
- **Los roles que no se dan de baja** (Gerente, Empleado, uno dado de baja, uno que no existe) y **solo el gerente**: la ventana de aviso, en los dos pasos.
- Un usuario que se queda sin roles pierde el acceso en el momento y, al pedir el inicio de sesión, va a la pantalla sin pantallas.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-630 | Alcance del paso 5. |
| D-631 | La confirmación, con los usuarios que tienen el rol. |
| D-632 | Aceptar da de baja, recarga y anuncia; la falla inesperada; el usuario sin roles. |
| D-633 | Cancelar cierra la ventana. |
| D-634 | Los roles que no se dan de baja. |
| D-635 | Solo el gerente. |
| D-636 | Nombres y cómo se prueba. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 11 fallan, ninguna pasa. | [Pruebas_FRoja_Roles_4.md](../pruebas/Pruebas_FRoja_Roles_4.md) |
| Fase verde 5 | **2611 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Roles_5.md](../pruebas/Pruebas_FVerde_Roles_5.md) |
| Mutación 7 | **27 de 28; B02 no cubierto por decisión del autor.** | [Pruebas_Mutacion_Roles_7.md](../pruebas/Pruebas_Mutacion_Roles_7.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/roles/views/roles.py` | `rol_a_dar_de_baja`, `baja_rol` y `aplicar_baja_rol`. |
| `apps/roles/urls.py` | Las dos direcciones de la baja. |
| `roles/partials/_tabla_roles.html` | "Dar de baja rol" pide la confirmación. |
| `inventario/partials/_modal_confirmar.html` | La lista opcional (`lista`), debajo del detalle. Las demás confirmaciones no la usan y no cambian. |
| `static/css/modales.css` | El estilo de la lista (`.modal-lista`), con altura máxima y desplazamiento. |

Sin cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: el aspecto de la confirmación y de la lista (también larga); la marca de quienes quedan sin roles; el mensaje y la lista después de la baja. |

## 6. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/clientes/respaldo_roles5`.
- **B02 queda sin prueba**, como V15 del paso 4, hasta que se decida hacer la de dos conexiones al mismo tiempo.
- **Cambios para el TF:** CU-72 paso 2 (el DNI y la marca de quienes quedan sin roles), en la sección 5 del documento de pruebas y en `Cambios_pendientes_documentacion.md`.
