# IMPL-115: el alta de un rol

| | |
|---|---|
| **Fecha** | 10 y 11/11/2026 |
| **Módulo** | Gestión de roles |
| **Tipo de cambio** | Paso 3 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto: la imagen de la ventana, mostrar solo la descripción de los permisos, agruparlos por módulo con el prefijo de su nombre y en orden alfabético, las decisiones y los casos, la ventana de confirmación común (con "Aceptar"), el mensaje de la falla, la plantilla nueva, las funciones `aviso` y `formulario_del_alta`, la implementación, la corrección de los `__init__.py` de las vistas, los pasos agregados por la mutación y los mutantes equivalentes |
| **Decisiones** | D-614 a D-621 (en [PRUEBAS_roles_pantallas.md](../pruebas/PRUEBAS_roles_pantallas.md)) |
| **Pruebas** | CP-1193 a CP-1203, nuevos |
| **Documentación** | CU-70, CO-74 a CO-76, RF-20, RF-21 |

---

## 1. Qué se resolvió

- **El botón "Agregar rol"** abre la ventana "Crear rol", según la imagen del autor: el nombre, la descripción y la tabla de los permisos, con la descripción de cada uno y su casilla.
- **Los permisos agrupados por módulo**: el módulo es la parte del nombre técnico antes del punto; cada módulo tiene su fila de título, y los módulos y los permisos van en orden alfabético. La tabla se desplaza dentro de la ventana.
- **Aceptar controla los datos** con las reglas y los mensajes del rol, y conserva lo cargado; sin errores, pide la confirmación. **Aceptar en la confirmación** vuelve a controlar, registra el rol, recarga la pantalla con "Rol "Cajero" registrado con éxito." y anuncia "Alta de rol". Una falla inesperada se informa con "No se pudo registrar el rol."
- **Solo el gerente**: a los demás, "No tiene acceso a los roles."
- **Los `__init__.py` de las vistas** de usuarios y de roles siguen ahora el patrón del proyecto (`from .archivo import *`), como los de los demás módulos.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-614 | Alcance del paso 3. |
| D-615 | La ventana, según la imagen del autor. |
| D-616 | Los permisos agrupados por módulo, en orden alfabético. |
| D-617 | Aceptar controla los datos y pide la confirmación. |
| D-618 | Aceptar en la confirmación registra, recarga y anuncia; la falla inesperada. |
| D-619 | Cancelar cierra la ventana. |
| D-620 | Solo el gerente. |
| D-621 | Nombres y cómo se prueba. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 11 fallan, ninguna pasa. | [Pruebas_FRoja_Roles_2.md](../pruebas/Pruebas_FRoja_Roles_2.md) |
| Fase verde 3 | **2584 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Roles_3.md](../pruebas/Pruebas_FVerde_Roles_3.md) |
| Mutación 3 | 21 de 25. | [Pruebas_Mutacion_Roles_3.md](../pruebas/Pruebas_Mutacion_Roles_3.md) |
| Mutación 4 | **23 de 25, y 2 equivalentes.** | [Pruebas_Mutacion_Roles_4.md](../pruebas/Pruebas_Mutacion_Roles_4.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/roles/forms.py` | `RolAltaForm` (`nombre_rol`, `descripcion`, `permisos`), con los mensajes del rol. |
| `apps/roles/views/roles.py` | `aviso`, `formulario_del_alta`, `agregar_rol`, `confirmar_agregar_rol`, `volver_agregar_rol` y `aplicar_agregar_rol`. |
| `apps/roles/urls.py` | Las cuatro direcciones del alta. |
| `apps/roles/views/__init__.py` y `apps/usuarios/views/__init__.py` | El patrón del proyecto. |
| `roles/partials/_modal_rol.html` (nueva) | La ventana del alta. La confirmación usa la ventana común (`inventario/partials/_modal_confirmar.html`). |
| `roles/roles.html` | "Agregar rol" abre la ventana; los mensajes arriba de la lista. |
| `static/css/usuarios.css` | Los estilos de la ventana. |

Sin cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: el aspecto de la ventana; la tabla que se desplaza; los errores; la confirmación y su Cancelar; el rol nuevo en la lista con el mensaje. |

## 6. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/clientes/respaldo_roles3`.
- **Cada módulo nuevo** debe nombrar sus permisos con la forma "módulo.acción": de eso sale el grupo de la ventana.
- **Cambios para el TF:** CU-70 (CU-45 por CU-46; la ventana y la confirmación), en la sección 5 del documento de pruebas y en `Cambios_pendientes_documentacion.md`.
