# IMPL-009 — Puntos de contacto de inventario con otros módulos

| | |
|---|---|
| **Fechas** | 09/10/2026 – 10/10/2026 |
| **Módulos** | Pedidos, proveedores, ventas (reservas) y descuentos |
| **Tipo de cambio** | Esqueletos de app y funciones de contacto, sin funcionalidad |
| **Aprobado por** | Autor del proyecto, módulo por módulo |
| **Decisiones** | D-39 (puntos de contacto y esqueletos), D-41 (reposición al fraccionar), D-51 (qué productos recibe cada función), D-53 (condiciones de la reposición) |
| **Contratos** | DEP-01 a DEP-05, DEP-07a y DEP-07b en [Dependencias_externas_inventario.md](../pruebas/Dependencias_externas_inventario.md) |
| **Reemplaza** | Los registros separados IMPL-009 (pedidos), IMPL-010 (proveedores) e IMPL-011 (reservas), unificados a pedido del autor |

---

## 1. Objetivo

Dejar declarados, en el módulo al que pertenecen, los puntos de contacto que inventario necesita de otros módulos todavía no implementados. Cada función tiene nombre, datos que recibe y lo que devuelve (su contrato), y por ahora solo lanza `NotImplementedError`.

Esto permite que las pruebas de inventario reemplacen esas funciones por simuladores en el lugar donde inventario las usa. `patch` necesita que la función exista. Además, el acuerdo entre los módulos queda fijado desde ahora.

Se hizo un módulo por vez, mostrando el código al autor y esperando su confirmación antes de crear cada uno.

---

## 2. Qué se hizo, por módulo

### 2.1 Pedidos (09/10/2026)

| Paso | Detalle |
|---|---|
| 1 | `python manage.py startapp pedidos apps/pedidos`. Los archivos que todavía no se usan (`admin.py`, `models.py`, `views.py`, `tests.py`, `migrations/`) quedaron tal como los genera Django, a pedido del autor. |
| 2 | En `apps/pedidos/apps.py`, `name = 'pedidos'` → `name = 'apps.pedidos'`, porque las apps del proyecto están dentro de `apps/`. Sin `verbose_name` (pedido del autor). |
| 3 | Nuevo `apps/pedidos/servicios.py` con `producto_en_pedido_pendiente(producto)` (DEP-01). |
| 4 | `"apps.pedidos"` agregado a `INSTALLED_APPS`. |

### 2.2 Proveedores (10/10/2026)

| Paso | Detalle |
|---|---|
| 1 | `python manage.py startapp proveedores apps/proveedores`; archivos sin usar como los genera Django. |
| 2 | En `apps/proveedores/apps.py`, `name = 'proveedores'` → `name = 'apps.proveedores'`. |
| 3 | Nuevo `apps/proveedores/servicios.py` con `producto_en_consulta_pendiente(producto)` (DEP-02) e `iniciar_reposicion_automatica(producto)` (DEP-05). |
| 4 | `"apps.proveedores"` agregado a `INSTALLED_APPS`. |

**Decisión nueva (D-53).** CU-35 tiene como precondición que no haya un pedido pendiente del mismo producto, y ese dato pertenece al módulo de pedidos. El autor confirmó que esa condición la revisa **proveedores** dentro de `iniciar_reposicion_automatica()`, igual que la de no repetir una consulta automática pendiente. Inventario solo avisa. Quedó escrita en el docstring de la función y en el documento de dependencias.

### 2.3 Ventas / reservas (10/10/2026)

- Nuevo `apps/ventas/servicios.py` con `producto_en_reserva_pendiente(producto)` (DEP-03).
- **No se activó** la app `ventas` (sigue comentada en `INSTALLED_APPS`) ni se modificó ningún otro archivo de la app (D-39).
- El comentario inicial del archivo advierte que, mientras la app esté desactivada, no debe importar sus modelos.

### 2.4 Descuentos (10/10/2026)

- Se agregaron al final de `apps/descuentos/servicios.py`, después de un comentario separador:
  - `quitar_de_descuentos(producto)` (DEP-04);
  - `solicitar_descuento_expiracion(producto)` (DEP-07a);
  - `solicitar_carga_de_lotes(producto)` (DEP-07b).
- El comentario aclara que lo anterior es código no alineado a la documentación, que se revisará al desarrollar el módulo.
- **Las funciones anteriores no se tocaron** (`mejor_descuento`, `descontar_de_lotes`, `limpiar_descuentos_de`), porque la parte vieja del módulo todavía las usa.
- `limpiar_descuentos_de` hace algo parecido a DEP-04, pero no se reutilizó (TDD: nada basado en código existente). Además **borra** el descuento por expiración, mientras que CU-93 pide una baja **lógica**.

---

## 3. Contratos declarados

| ID | Función | Archivo | Recibe | Devuelve | Documentación |
|---|---|---|---|---|---|
| DEP-01 | `producto_en_pedido_pendiente(producto)` | `apps/pedidos/servicios.py` | Un producto empaquetado | `True` / `False` | CU-03 paso 4; DSD CO-05; CO-06; D-51 |
| DEP-02 | `producto_en_consulta_pendiente(producto)` | `apps/proveedores/servicios.py` | Un producto empaquetado | `True` / `False` | CU-03 paso 4; DSD CO-05; CO-06; D-51 |
| DEP-03 | `producto_en_reserva_pendiente(producto)` | `apps/ventas/servicios.py` | Un producto (empaquetado o fraccionado) | `True` / `False` | CU-03 paso 4; CO-06; CU-113; D-51 |
| DEP-04 | `quitar_de_descuentos(producto)` | `apps/descuentos/servicios.py` | El producto que se da de baja | Nada | CU-03 postcondición; CU-06 paso 3; CU-93 |
| DEP-05 | `iniciar_reposicion_automatica(producto)` | `apps/proveedores/servicios.py` | El empaquetado que quedó bajo su umbral | Nada | RF-03; CU-25 alternativa 6; CU-35; D-41, D-53 |
| DEP-07a | `solicitar_descuento_expiracion(producto)` | `apps/descuentos/servicios.py` | El producto expirable recién dado de alta | El descuento creado, o `None` si el usuario canceló | CU-90; RNF-05 |
| DEP-07b | `solicitar_carga_de_lotes(producto)` | `apps/descuentos/servicios.py` | El producto expirable cuyo stock aumentó | Nada | CU-91; RNF-07 |

Cada función lanza `NotImplementedError` con su identificador, por ejemplo `"Módulo de pedidos no implementado (DEP-01)."`.

---

## 4. Lo que no se hizo (a propósito)

- **No se modificó inventario.** Los `import` de estas funciones en `apps/inventario/models.py` se agregan al implementar `dar_baja()`, `descontar_stock()`, `crear()`, `modificar()` y `aumentar_stock()`.
- **No se agregaron pruebas de contrato** en los otros módulos (decisión del autor). El contrato lo verifican las pruebas de inventario con simuladores (CP-88 a CP-105) y las de integración omitidas (CP-106 a CP-112).

---

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| Django carga `apps.pedidos` y `apps.proveedores` | Sí |
| `ventas` sigue desactivada y su `servicios.py` se puede importar sin cargar sus modelos | Sí |
| Las funciones anteriores de descuentos siguen disponibles | Sí |
| Las siete funciones de contacto lanzan `NotImplementedError` con su identificador | Sí |
| `makemigrations --check` | Sin cambios (las apps nuevas no tienen modelos) |
| `ruff check` sobre los cuatro `servicios.py` | Sin observaciones |
| `pytest --create-db` (después de cada módulo) | 29 pasan, 44 fallan, 178 con error de preparación, 7 omitidas: idéntico a la [fase roja 3](../pruebas/Pruebas_FRoja_Inventario_4.md), como se esperaba, porque inventario todavía no usa las funciones. |

---

## 6. Problemas encontrados

| # | Problema | Resolución |
|---|---|---|
| 1 | `startapp` genera `name = '<app>'`, que no corresponde a la ubicación de las apps dentro de `apps/`. | Se cambió a `'apps.<app>'` en pedidos y proveedores. |
| 2 | `apps/descuentos/servicios.py` no terminaba con salto de línea. | Se agregó antes del bloque nuevo. |
| 3 | `git status` muestra cambios sin commitear en `apps/ventas` y `config/` previos a esta tarea (modelos, vistas, plantillas, `config/celery.py`, etc.). | Informado al autor. De esta tarea solo son: `apps/ventas/servicios.py` y las líneas de `pedidos` y `proveedores` en `INSTALLED_APPS`. |

---

## 7. Próximo paso

Implementar las operaciones del dominio de inventario, empezando por `FormulaCalculo.vigente()` y `dar_baja()`. Antes hay que resolver las consultas pendientes: el renombre de `obtener()` a `vigente()` y el error general de `dar_baja()`.
