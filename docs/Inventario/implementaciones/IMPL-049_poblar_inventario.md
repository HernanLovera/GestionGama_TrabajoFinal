# IMPL-049: adaptación de poblar_inventario y repoblado de la base (paso 10)

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (comando de desarrollo `poblar_inventario`) |
| **Tipo de cambio** | Adaptación de una herramienta de desarrollo, sin pruebas propias (no está en la documentación del TF), y repoblado de la base de desarrollo |
| **Aprobado por** | Autor del proyecto (18/10/2026): adaptación, subcategorías, productos no expirables, y autorización explícita de tres pasos sobre la base real (respaldo, copiar el comando, repoblar con todo el catálogo) |

---

## 1. Qué se resolvió

`poblar_inventario` usaba nombres y operaciones que ya no existen (`codigo`, `cantidad_stock`, `crear_desde_paquete`) y generaba códigos con guiones, que el modelo hoy rechaza. Se adaptó a lo implementado y, con autorización del autor, se vació el inventario de la base de desarrollo y se volvió a poblar.

## 2. Decisiones del autor

| Tema | Decisión |
|---|---|
| Subcategorías | Se agregan (hasta tres niveles), para poder probar el filtro en cascada en el navegador. |
| Productos que vencen | Por ahora ninguno es expirable: el alta de un expirable pide su descuento por expiración (DEP-07a) y cambiar su stock pide la carga de lotes (DEP-07b, DEP-07d), que todavía no están implementados. Se corregirá al implementar descuentos. |
| Base real | Vaciar el inventario y volver a poblarlo con todo el catálogo, después de un respaldo. |

## 3. Qué se cambió (`apps/inventario/management/commands/poblar_inventario.py`)

| Cambio | Motivo |
|---|---|
| Altas con `ProductoEmpaquetado.crear()` (con `cod_fraccionable` para los fraccionables). | La misma operación que la pantalla: crea el fraccionado y aplica las reglas del modelo. Se quitó `crear_desde_paquete`. |
| Códigos `HRM0001` y `HRM0001F` (antes `HRM-0001` y `HRM-0001-F`). | Los códigos solo admiten letras mayúsculas y números (D-104). |
| Tipo de medición con `Producto.TipoMedicion` ("Unidades", "Peso"). | Los valores del modelo. |
| Rutas de categorías: Herramientas > Manuales > Destornilladores, Herramientas > Medicion, Fijaciones > Tornillos / Clavos / Tuercas y arandelas, Pinturas > Latex y esmaltes / Accesorios; el resto en la raíz. | Subcategorías (decisión del autor). |
| Ningún producto expirable, con un comentario sobre cuáles volver a marcar. | Decisión del autor. |
| Paquetes por peso también de 12,5 kg. | Para ver la coma decimal en pantalla. |
| Stock bajo solo por debajo del umbral; igual al umbral, ideal. | La regla de los estados (D-11). |
| `--limpiar` borra las categorías de la más profunda a la raíz; comentarios sin referencias a CU. | Cada subcategoría protege a su padre. |

## 4. Verificación y repoblado

| Paso | Resultado |
|---|---|
| Recorrido en una copia, sobre una base de prueba (no queda como prueba del proyecto) | 2 casos pasan: todo el catálogo (93 empaquetados, 28 fraccionados, 14 categorías en tres niveles, los tres estados de stock) cumple las reglas; repetir no duplica y `--limpiar` vacía y recarga. |
| `ruff`, `manage.py check` y la suite completa con el comando nuevo | Sin observaciones; 696 pasan, 0 fallan, 15 omitidas. |
| Respaldo de la base real (antes de modificarla) | `GamaGestion\respaldos\gamagestion_antes_poblar_20261018.dump` (`pg_dump` en formato propio, 29 tablas con datos). |
| `manage.py poblar_inventario --limpiar --cantidad 100` sobre la base real | Se borraron los 4 empaquetados, 3 fraccionados y sus clasificaciones, y se cargaron 93 empaquetados y 28 fraccionados, 14 categorías, 7 marcas, 29 modelos y 73 tamaños (sin stock: 14; stock bajo: 20; stock ideal: 59). La fórmula vigente (IVA 25 %, ganancia 105 %) no se tocó: los precios se calcularon con ella. |

Observación: el mensaje de `--limpiar` informó "8 empaquetados, 6 fraccionados" porque `delete()` de Django cuenta también la fila de la tabla padre (`Producto`) de cada uno; se borraron 4 y 3.

## 5. Próximo paso

El inventario queda adaptado. Pendientes registrados: la revisión a mano del modal de fraccionar en el navegador, y adaptar el módulo de descuentos (y entonces volver a marcar los productos expirables).
