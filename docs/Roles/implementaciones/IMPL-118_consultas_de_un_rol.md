# IMPL-118: consultar los permisos y los usuarios de un rol

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de roles |
| **Tipo de cambio** | Paso 6 del plan del módulo (CU-73 y CU-74 juntos, a pedido del autor): decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto: las dos consultas en un mismo paso, las ventanas como la consulta de un descuento por plazo, los botones con el texto "Ver permisos" y "Ver usuarios" (sin ícono ni cantidad), mostrar todos los usuarios con su estado (sin tachar), las decisiones y los casos, las funciones `rol_a_consultar` y `agrupar_por_modulo`, las vistas y sus direcciones, las dos plantillas nuevas y la implementación |
| **Decisiones** | D-637 a D-642 (en [PRUEBAS_roles_pantallas.md](../pruebas/PRUEBAS_roles_pantallas.md)) |
| **Pruebas** | CP-1226 a CP-1232, nuevos |
| **Documentación** | CU-73, CU-74, CO-81, CO-82, RF-20, RF-21 |

---

## 1. Qué se resolvió

- **"Ver permisos"** abre una ventana con el nombre y la descripción del rol y sus permisos, agrupados por módulo y en orden alfabético, como en la ventana del alta, sin casillas.
- **"Ver usuarios"** abre una ventana con el nombre y la descripción del rol y los usuarios que lo tienen (activos, pendientes y dados de baja), ordenados por apellido y nombre, con su DNI con puntos y su estado con los colores de la pantalla de usuarios. Sin usuarios: "Ningún usuario tiene este rol."
- Las dos ventanas son como la consulta de un descuento por plazo: el encabezado con el botón para cerrar y la tabla sin paginación, que se desplaza. Son solo de consulta y no se anuncian.
- Los botones de la lista dicen "Ver permisos" y "Ver usuarios", sin el ícono del ojo y sin la cantidad.
- Un rol dado de baja o que no existe: "El rol no existe."; quien no es el gerente: "No tiene acceso a los roles."

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-637 | Alcance del paso 6 y los botones. |
| D-638 | Las ventanas, como la consulta de un descuento por plazo. |
| D-639 | La ventana de los permisos. |
| D-640 | La ventana de los usuarios. |
| D-641 | Los roles que no se consultan y el acceso. |
| D-642 | Nombres y cómo se prueba. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 7 fallan, ninguna pasa. | [Pruebas_FRoja_Roles_5.md](../pruebas/Pruebas_FRoja_Roles_5.md) |
| Fase verde 6 | **2618 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Roles_6.md](../pruebas/Pruebas_FVerde_Roles_6.md) |
| Mutación 8 | **24 de 24.** | [Pruebas_Mutacion_Roles_8.md](../pruebas/Pruebas_Mutacion_Roles_8.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/roles/views/roles.py` | `agrupar_por_modulo` (separada de `ventana_del_rol`, que ahora la usa), `rol_a_consultar`, `ver_permisos` y `ver_usuarios`. |
| `apps/roles/urls.py` | Las dos direcciones de las consultas. |
| `roles/partials/_tabla_roles.html` | Los botones "Ver permisos" y "Ver usuarios", de texto, piden su ventana. |
| `roles/partials/_modal_permisos_rol.html` (nueva) | La ventana de los permisos. |
| `roles/partials/_modal_usuarios_rol.html` (nueva) | La ventana de los usuarios. |

Sin cambios en la base de datos ni en las hojas de estilo: las ventanas usan las clases de la consulta de descuentos, de la ventana del alta y de la pantalla de usuarios.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: el aspecto de los botones y de las dos ventanas (también con muchos permisos o usuarios); los colores de los estados. |

## 6. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/clientes/respaldo_roles6`.
- **Con este paso se completa el plan del módulo de roles** (pasos 1 a 6, con CU-74). Sigue terminar el módulo de usuarios (sus pasos 6 a 10).
