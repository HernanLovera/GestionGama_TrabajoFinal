# IMPL-150: El nombre del item del catálogo, de hasta 100 caracteres

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores (modelo y lectura del catálogo) |
| **Tipo de cambio** | Ajuste de pruebas existentes, fase roja, implementación con migración (fase verde), verificación por mutación y una prueba agregada por la mutación |
| **Aprobado por** | Autor del proyecto (14/11/2026): el límite de 100 en el modelo y en la lectura, la migración (aplicada con respaldo), el cambio pendiente del modelo relacional y CP-1494 paso 2 |
| **Decisiones** | D-846 (cambia D-791 y D-827), en [PRUEBAS_proveedores_modelos.md](../pruebas/PRUEBAS_proveedores_modelos.md) |
| **Pruebas** | CP-1432, CP-1491 y CP-1494 |
| **Documentación** | Modelo relacional (`ItemCatalogoPrecios`, `Producto`); CU-27; RF-08 |
| **Registros** | [Fase roja 9](../pruebas/Pruebas_FRoja_Proveedores_9.md), [fase verde 6](../pruebas/Pruebas_FVerde_Proveedores_6.md), [mutación 5](../pruebas/Pruebas_Mutacion_Proveedores_5.md) |

---

## 1. Qué se resolvió

El nombre de un producto en el catálogo del proveedor admite hasta 100 caracteres, como el nombre de un producto del inventario (`Producto.nombre`, varchar2(100) en el modelo relacional) y de los items de venta y de reserva. Antes admitía 50, y un catálogo con un nombre más largo se rechazaba aunque el producto existiera así en el inventario.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/proveedores/models.py` | `ItemCatalogoPrecios.nombre_producto`: `max_length` de 50 a 100. |
| `apps/proveedores/migrations/0002_nombre_del_item_del_catalogo.py` (nuevo) | Amplía la columna. **Aplicada en la base de desarrollo** con permiso del autor, después del respaldo `respaldos/gamagestion_antes_nombre_item_catalogo_20261114.dump`. |
| `apps/proveedores/catalogo.py` | La lectura rechaza un nombre de más de 100: &quot;Fila N: el nombre no puede superar los 100 caracteres.&quot;. |
| Pruebas | CP-1432 (101 se rechaza, 100 se acepta), CP-1491 (la fila 5 con 101) y CP-1494 paso 2 (nuevo: se lee y se guarda un nombre de 100). |
| Documentos | `PRUEBAS_proveedores_modelos.md` (D-846, D-791, D-827, D-828, los casos y la fila del modelo relacional), los registros, este IMPL y, fuera del proyecto, `Cambios_pendientes_documentacion3.md` (sección 1.1). |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 9 (en el proyecto) | Fallan CP-1432 pasos 8 y 9 y CP-1491, por el límite de 50. |
| Fase verde 6: suite completa (en el proyecto) | **3105 pasan, 4 fallan (CP-1443, CP-1444, CP-1148 y CP-1149, esperado), 6 omitidas.** |
| Fase verde 6: proveedores, con CP-1494 paso 2 | 296 pasan, 2 fallan (CP-1443 y CP-1444, esperado). |
| Mutación 5 | 6 de 6 detectados (N04 y N06, con CP-1494 paso 2). |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |

## 4. Pendiente

- Al desplegar: aplicar `proveedores.0002` en el servidor (con las demás migraciones de proveedores; la guía de despliegue ya indica `migrate`).
- Paso 5 del plan: los catálogos que llegan por correo.
