# IMPL-136: La casilla de cada módulo en la ventana del rol

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de roles |
| **Tipo de cambio** | Agregado pedido por el autor, con TDD |
| **Aprobado por** | Autor del proyecto: la casilla sin `name`, su estado calculado por la pantalla al abrirse, el nombre del módulo como etiqueta, los nombres nuevos, D-709 y CP-1313, la regla CSS del color del nombre y la aplicación al proyecto |
| **Decisiones** | D-709 |
| **Pruebas** | CP-1313 |
| **Registros** | [Fase roja](../pruebas/Pruebas_FRoja_Roles_6.md), [fase verde](../pruebas/Pruebas_FVerde_Roles_7.md), [mutación](../pruebas/Pruebas_Mutacion_Roles_9.md) |

---

## 1. Qué se resolvió

En la ventana del alta y de la modificación de un rol, la fila de título de cada módulo tiene a la derecha una casilla:

- marcarla marca todos los permisos del módulo, y desmarcarla los desmarca;
- al marcar a mano todos los permisos de un módulo, su casilla se marca, y al desmarcar uno, se desmarca;
- al abrirse la ventana (también al volver de la confirmación o con un error), la casilla aparece marcada si todos los permisos de su módulo lo están;
- un clic en el nombre del módulo también la marca o la desmarca.

La casilla no se envía: el servidor sigue recibiendo solo los permisos, así que la vista, el formulario y el modelo no cambian.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/roles/templates/roles/partials/_modal_rol.html` | La fila de cada módulo, con el nombre como etiqueta y la casilla (`casilla-modulo`, `modulo-…`, `data-modulo`, `marcarModulo`); cada permiso con `data-modulo` y `actualizarModulo`; el `<script>` con las dos funciones y la marca inicial; el comentario del principio. |
| `static/css/usuarios.css` | `.tabla-permisos .fila-modulo label { color: inherit; }`: el nombre del módulo conserva el color del título. |
| `apps/roles/tests/test_alta_rol.py` y `test_modificar_rol.py` | CP-1313, pasos 1 y 2. |
| `docs/Roles/pruebas/PRUEBAS_roles_pantallas.md` | D-709, CP-1313, sus trazabilidades y el cambio en CU-70 y CU-71. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| `pytest` completo, en el proyecto | **2733 pasan, 2 fallan (CP-1148 y CP-1149, el botón Pedidos, esperado), 6 omitidas.** |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |
| Mutación | 14 de 14 detectados. |
| Verificación manual | A cargo del autor: recargar con Ctrl+F5 y, en el alta y en la modificación de un rol, probar las cuatro reglas de la casilla, el clic en el nombre y que al abrir la modificación (o volver de la confirmación) los módulos completos aparezcan marcados. |

## 4. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/respaldo_modulo_roles`.
