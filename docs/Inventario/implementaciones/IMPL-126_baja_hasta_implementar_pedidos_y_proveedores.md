# IMPL-126: La baja funciona hasta implementar pedidos y proveedores

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de inventario (puntos de contacto con pedidos y proveedores) |
| **Tipo de cambio** | Cambio provisorio de dos puntos de contacto, sin pruebas nuevas ni modificadas (decisión del autor: es provisorio) |
| **Aprobado por** | Autor del proyecto: que DEP-01 y DEP-02 devuelvan `False` hasta implementar los módulos, dejar DEP-05 como está (su falla no bloquea), D-679 y la implementación |
| **Decisiones** | D-679, que modifica D-39 para DEP-01 y DEP-02 y la nota de D-141 (en [PRUEBAS_inventario_modelos.md](../pruebas/PRUEBAS_inventario_modelos.md), con referencias en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) y [Dependencias_externas_inventario.md](../pruebas/Dependencias_externas_inventario.md)) |
| **Pruebas** | Ninguna nueva ni modificada |
| **Documentación** | Ninguna del TF |

---

## 1. Qué se resolvió

- **La baja de un producto funcionaba solo en las pruebas.** Antes de dar de baja un producto, inventario pregunta a pedidos si está en un pedido pendiente (DEP-01) y a proveedores si está en una consulta de disponibilidad pendiente (DEP-02). Los dos módulos no están implementados y sus funciones lanzaban `NotImplementedError` (D-39); como nadie atrapaba ese error, en el sistema real la baja terminaba en un error 500. En las pruebas no se notaba, porque esas funciones se reemplazan con simuladores (D-40).
- **Ahora las dos funciones devuelven `False`, provisoriamente.** Mientras los módulos no existan no puede haber pedidos ni consultas registrados, así que la respuesta es cierta, y la baja funciona en el sistema real. Cuando se implemente cada módulo, su función responderá con los datos reales.
- **La reposición automática (DEP-05) queda como está:** lanza el error, pero se atrapa, queda en el registro y la operación sigue, así que no bloquea nada.

## 2. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/pedidos/servicios.py` | `producto_en_pedido_pendiente` devuelve `False`; el comentario del módulo y el de la función explican que es provisorio. |
| `apps/proveedores/servicios.py` | `producto_en_consulta_pendiente` devuelve `False`, con el mismo comentario; `iniciar_reposicion_automatica` no cambia. |

Sin cambios en la base de datos, en las pantallas ni en las pruebas.

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest`, primero en una copia y después en el proyecto | **2684 pasan, 2 fallan (CP-1148 y CP-1149 de usuarios, el botón Pedidos, esperado), 6 omitidas**: el mismo resultado que antes del cambio. CP-106, CP-107 y CP-281 siguen omitidas hasta implementar los módulos (D-52). |
| Mutación | No corresponde: no hay pruebas nuevas. |
| Verificación manual | A cargo del autor: dar de baja un producto (con y sin fraccionado, con y sin descuento) en el sistema real; debe pedir la confirmación y darlo de baja, sin error. |

## 4. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/respaldo_inventario_d679` (los dos `servicios.py` y los tres documentos).
- **Al implementar pedidos o proveedores** hay que reemplazar el `return False` por la consulta real y habilitar CP-106 o CP-107 y CP-281.
